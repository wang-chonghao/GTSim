"""Optional Tile policies. No change to CTA admission or to the hardware peak table."""
from dataclasses import dataclass, asdict, replace
import json
from math import isfinite
from pathlib import Path
from typing import Optional


@dataclass(frozen=True)
class Calibration:
    # Experimental, independently switchable. A byte selects exact range fills.
    kvd_fill_bytes: int = 64
    l2_fill_bytes: int = 64
    llc_fill_bytes: int = 64
    merge_misses: bool = True
    # ACU read accounting unit, separate from the hardware fill quantum.
    dram_read_sector_bytes: int = 16
    round_dram_reads: bool = False
    # Optional streaming read envelope, decimal GB/s. Zero disables each limit.
    dram_read_gbps_per_cta: float = 0
    dram_read_saturation_gbps: float = 0
    # Optional effective KVD-to-consumer read tail. This replaces only the
    # ordinary read leg. Bypass paths, stores and lower-level increments
    # keep their own profile latencies. None preserves the default.
    kvd_read_tail_cycles: Optional[float] = None
    # External timing boundaries. Never inserted in the simulated event queue.
    event_gap_us: float = 0
    event_window_us: float = 0
    event_launches: int = 1
    # Normalized aggregate service demand, not a measured port width.
    tsm_shared_fraction: float = 0.775
    dependency_latency: bool = True
    # Unmeasured fallback chain intervals by FU (cycles).
    mask_issue_cycles: float = 1
    simd_cycles: float = 4
    sfu_cycles: float = 4
    shuffle_cycles: float = 6

    def __post_init__(self):
        for key, value in asdict(self).items():
            if key == 'kvd_read_tail_cycles' and value is None:
                continue
            if key.endswith('_bytes'):
                ok = type(value) is int and value > 0 and not value & (value - 1)
            elif key == 'event_launches':
                ok = type(value) is int and value > 0
            elif key in ('merge_misses', 'dependency_latency', 'round_dram_reads'):
                ok = type(value) is bool
            else:
                ok = type(value) in (int, float) and isfinite(value) and value >= 0
                if key == 'tsm_shared_fraction':
                    ok = ok and value <= 1
            if not ok:
                raise ValueError(f'invalid calibration setting {key}: {value}')

    @classmethod
    def load(cls, path):
        if path is None:
            return cls()
        def unique(pairs):
            if len(dict(pairs)) != len(pairs):
                raise ValueError('duplicate calibration key')
            return dict(pairs)

        values = json.loads(Path(path).read_text(encoding='utf8'), object_pairs_hook=unique)
        if not isinstance(values, dict) or set(values) - cls.__dataclass_fields__.keys():
            raise ValueError('unknown calibration keys or invalid calibration file')
        return cls(**values)

    def line(self, level):
        return getattr(self, level.lower() + '_fill_bytes')

    def read_limits(self, cta, size, mhz):
        # All outstanding reads from this CTA share one injection budget.
        # The device HBM constraint still arbitrates reads AND writes.
        for resource, cap in ((f'cta{cta}:READ_INJECTION', self.dram_read_gbps_per_cta),
                              ('device:READ_SATURATION', self.dram_read_saturation_gbps)):
            if cap:
                yield resource, size * mhz / (1000 * cap)

    def comparison(self, report, mhz):
        t = report['microseconds']
        overhead = self.event_gap_us + self.event_window_us / self.event_launches
        return dict(before_drain_us=report['compute_cycles'] / mhz,
                    drain_us=report['drain_cycles'] / mhz,
                    kernel_with_drain_us=t,
                    external_us_per_launch=overhead,
                    event_us_per_launch_if_serial=t + overhead if overhead else None,
                    launches_per_window=self.event_launches)

    def tsm_rates(self, port, rate):
        resource = 'cu:TSM_MATRIX' if port == 'MATRIX_TSM_READ' else 'cu:TSM_GENERAL'
        rates = [(resource, rate)]
        if self.tsm_shared_fraction:
            rates.append(('cu:TSM', rate / self.tsm_shared_fraction))
        return rates

    def vector_delay(self, profile, key, fu, rate, service):
        if not self.dependency_latency:
            return 0, 'disabled'
        spec = profile.values.get('dependency.' + key)
        if spec:
            units, cycles, origin = spec.split()
            if not (isfinite(float(cycles)) and float(cycles) >= 0 and int(units) > 0):
                raise ValueError('invalid dependency calibration ' + key)
            # A measured chain is for the specified number of lanes. Don't
            # assume that a full throughput group is a physical instruction.
            return max(0, float(cycles) - min(service, max(1, int(units) / rate))), origin
        latency = {'SIMD': self.simd_cycles, 'SFU': self.sfu_cycles,
                   'SHFL': self.shuffle_cycles}[fu]
        return max(0, latency - min(1, service)), 'provisional_' + fu

    def report(self):
        return dict(settings=asdict(self), fill_policy='aligned read miss, byte LRU, exact writes',
                    dram_policy='optional per-CTA injection and device-wide read constraints; ACU sectors estimated',
                    tsm_policy='separate matrix and general budgets with normalized common constraint',
                    source='provisional sensitivity settings; measured dependency entries override FU proxies')


def pointwise_delays(operations, raw, policy):
    """Shorten only proven lane-local, equal-width, same-FU edges.

    The next operation still waits for FU release. After W cycles of service
    its first group needs at most L-W more cycles. The last operation retains
    the full output tail. Reductions and broadcasts keep completion edges.
    """
    if not policy or not policy.dependency_latency or raw.get('dependency_scope') != 'elementwise':
        return operations
    specs = {x['id']: x for x in raw['operations']}
    children = {op.name: [] for op in operations}
    for op in operations:
        for parent in op.depends:
            children[parent].append(op)
    def eligible(op):
        x = specs[op.name]
        return (x['kind'] == 'vector' and not x['op'].startswith('shuffle') and
                not x.get('rounding_groups') and x.get('replicas', 1) == 1)
    result = []
    for op in operations:
        consumers = children[op.name]
        if consumers and eligible(op) and all(
            eligible(o) and o.service.keys() == op.service.keys() and
            o.work['useful_elements'] == op.work['useful_elements'] and
            o.service == op.service for o in consumers
        ):
            service = max(op.service.values())
            op = replace(op, tail=max(0, op.tail - max(0, service - 1)))
        result.append(op)
    return tuple(result)
