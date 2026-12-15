"""Optional process-independent cache of validated family DSL and specialization decisions."""

import gzip
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path


class RegionDiskCache:
    def __init__(self, root, document, profile):
        digest = hashlib.sha256()
        # A change to any local compiler helper invalidates compiled leaves.
        for path in sorted(Path(__file__).resolve().parent.glob("*.py")):
            digest.update(path.name.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
        values = dict(profile.values)
        if profile.calibration:
            values["calibration"] = profile.calibration.report()
        # Family documents embed the selected copy evidence in the cache key.
        # Positive L2 capacities use the same lowering. Zero enables bypass,
        # which can also affect the cost analysis performed by the frontend.
        values["local_cache_bytes"] = profile.count("local_cache_bytes", 0) > 0
        for item in (document, values, profile.model, sys.implementation.cache_tag):
            digest.update(json.dumps(item, separators=(",", ":")).encode() + b"\0")
        self.root = Path(root) / digest.hexdigest()
        self.root.mkdir(parents=True, exist_ok=True)

    def path(self, bounds):
        return self.root / ("_".join(f"{lo}-{hi}" for lo, hi in bounds) + ".json.gz")

    def read(self, bounds):
        try:
            with gzip.open(self.path(bounds), "rt", encoding="utf-8") as stream:
                return json.load(stream)
        except FileNotFoundError:
            return None

    def write(self, bounds, payload):
        path = self.path(bounds)
        with tempfile.NamedTemporaryFile(dir=self.root, delete=False) as tmp:
            temp_path = Path(tmp.name)
        try:
            with gzip.open(temp_path, "wb", compresslevel=1) as stream:
                stream.write(json.dumps(payload, separators=(",", ":")).encode())
            os.replace(temp_path, path)
        finally:
            temp_path.unlink(missing_ok=True)
