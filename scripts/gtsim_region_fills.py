"""Interval-based read fills and in-flight merging without per-line expansion."""

from collections import defaultdict
from dataclasses import dataclass, field


def aligned(ranges, size):
    """Union of allocation-relative sectors. Adjacent lines stay one span."""
    result = []
    for lo, hi in ranges:
        begin = lo // size * size
        end = (hi + size - 1) // size * size
        if result and begin <= result[-1][1]:
            result[-1] = (result[-1][0], max(end, result[-1][1]))
        else:
            result.append((begin, end))
    return result


def subtract(ranges, occupied):
    """Sorted disjoint spans in ranges that have no producer yet."""
    i = 0
    for start, end in ranges:
        while i < len(occupied) and occupied[i][1] <= start:
            i += 1
        while i < len(occupied) and occupied[i][0] < end:
            left, right = occupied[i]
            if start < left:
                yield start, left
            start = max(start, right)
            if right >= end:
                break
            i += 1
        if start < end:
            yield start, end


@dataclass(eq=False)
class PendingFill:
    ranges: tuple
    consumers: list = field(default_factory=list)


class MissTracker:
    """Coalesce only outstanding misses to the same cache instance and allocation."""

    def __init__(self, hierarchy):
        self.h = hierarchy
        self.pending = defaultdict(list)

    def fetch(self, request, level, rest, missing, complete):
        from gtsim_region_memory import ByteRanges, byte_count, overlaps

        h = self.h
        policy = h.profile.calibration
        alloc = request.allocation
        unit = policy.line(level)
        # A partial dirty write or byte LRU eviction can leave part of a line
        # resident. Never refetch those dirty bytes from a stale lower level.
        expanded = ByteRanges(aligned(missing, unit))
        if byte_count(expanded) != byte_count(missing):
            expanded = ByteRanges(h.cache(level, request.cta.cu).probe(alloc, expanded))
        key = (h.key(level, request.cta.cu), alloc)
        producers = self.pending[key]
        new = expanded
        dependencies = []
        if policy.merge_misses:
            for earlier in producers:
                if overlaps(new, earlier.ranges):
                    dependencies.append(earlier)
                    new = ByteRanges(subtract(new, earlier.ranges))
                    if not new:
                        break
        h.stats[level + ':merged_fill_bytes'] += byte_count(expanded) - byte_count(new)
        h.stats[level + ':fill_bytes'] += byte_count(new)
        def touched(spans):
            return sum((b-a)//unit for a,b in aligned(spans, unit))

        h.stats[level + ':requested_lines'] += touched(expanded)
        h.stats[level + ':issued_lines'] += touched(new)
        waiting = len(dependencies) + bool(new)
        assert waiting

        def arrived():
            nonlocal waiting
            waiting -= 1
            if not waiting:
                complete()

        for earlier in dependencies:
            earlier.consumers.append(arrived)
        if not new:
            return
        fill = PendingFill(new, [arrived])
        producers.append(fill)

        def publish():
            producers.remove(fill)
            if not producers:
                del self.pending[key]
            for consumer in fill.consumers:
                consumer()

        def fetched():
            h.fill_cache(request, level, new, False, publish)

        h.read(request, rest, new, fetched)
