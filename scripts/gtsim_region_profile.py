"""Profile lookup and service-path contracts for Tile backends."""
import hashlib
import os
from math import isfinite
from pathlib import Path

from gtsim_region_calibration import Calibration
from gtsim_region_schema import integer, number, require

MODEL = "region-fluid-first-chunk-v1"
BASIC_MODEL = "tile-microarchitecture-basic-v1"


class Profile:
    """Read the existing PPU cost table, including its named wildcard assumptions."""

    def __init__(self, path, model="basic", calibration=None):
        require(model in ("basic", "legacy", "calibrated"), "unknown tile parameter model")
        require(calibration is None or model == "calibrated", "calibration requires --model calibrated")
        self.calibration = (calibration or Calibration()) if model == "calibrated" else None
        self.basic = model != "legacy"
        self.model = "tile-calibrated-v1" if self.calibration else BASIC_MODEL if self.basic else MODEL
        self.path = Path(path)
        raw = self.path.read_bytes()
        self.sha256 = hashlib.sha256(raw).hexdigest()
        self.values = {}
        for line in raw.decode().splitlines():
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            key, value = line.split("=", 1)
            key, value = key.strip(), value.strip()
            require(key not in self.values, f"duplicate profile key {key}")
            self.values[key] = value
        require(self.values.get("arch") == "ppu15", "region v1 requires a PPU 1.5 profile")
        if self.basic:
            require(self.values.get("tile_latency_mode") == "incremental",
                    "basic tile model requires declared incremental path latencies")
            require(self.values.get("shared_port_mode") == "shared", "tile model requires shared TSM ports")
            require(self.values.get("block_placement") == "dynamic", "tile model requires dynamic CTA placement")
            return
        require(
            self.values.get("memory_concurrency_policy", "finite") in ("finite", "relaxed"),
            "unknown memory concurrency policy",
        )
        require(
            self.count("matrix_instances_per_cu") == 1,
            "region v1 uses the aggregate, single CU matrix resource",
        )
        require(self.values.get("shared_port_mode") == "shared", "region v1 requires shared TSM ports")
        require(self.values.get("block_placement") == "dynamic", "region v1 requires dynamic CTA placement")
        require(
            self.latency("startup_delay_cycles") == 0 and self.latency("block_schedule_latency_cycles") == 0,
            "region v1 does not model nonzero kernel/CTA dispatch delays",
        )

    def rate(self, key):
        value = float(self.values[key])
        require(isfinite(value) and value > 0, f"invalid profile rate {key}")
        return value

    def count(self, key, minimum=1):
        return integer(int(self.values[key]), key, minimum)

    def latency(self, key):
        return number(float(self.values[key]), key)

    def dependency(self, key, service, tail):
        """Translate measured chain intervals, independently of scheduler wakeups.

        The calibration describes one nominal group. Only its result tail is
        translated; aggregate service and independent-task throughput stay intact.
        Older/unmeasured entries retain their explicitly provisional tails.
        """
        if self.basic:
            return 0
        spec = self.values.get("dependency." + key)
        if spec is None:
            return tail
        units, interval, _ = spec.split()
        return max(0, number(float(interval), key) - number(float(units), key, 1) * service)

    def memory_limits(self):
        prefixes = dict(LLC="cache", L2="local_cache", KVD="kvd")
        if self.basic:
            return {level: dict(inflight=None, queue=None, effective=None) for level in prefixes}
        return {
            level: dict(
                inflight=self.count(prefix + "_inflight_requests"),
                queue=self.count(prefix + "_queue_depth"),
                effective=min(self.count(prefix + "_inflight_requests"), self.count(prefix + "_queue_depth")),
            )
            for level, prefix in prefixes.items()
        }

    def effective_parameters(self):
        from gtsim_region_parameters import describe
        return describe(self)

    def vector(self, op, dtype, output, pack=0):
        if op == "cast_bf16":
            op = "cast"
        for src in (dtype, "*"):
            for dst in (output, "*"):
                for packing in dict.fromkeys((pack, 0)):
                    key = f"cost.{op}.{src}.{dst}.{packing}"
                    if key not in self.values:
                        continue
                    fu, rate, grain, lowered, tail, unit, flops, source = self.values[key].split()
                    require(fu in ("SIMD", "SFU", "SHFL"), f"unsupported FU {fu}")
                    return (
                        fu,
                        integer(int(rate), key, 1),
                        integer(int(grain), key, 1),
                        0 if self.basic else number(float(tail), key),
                        unit,
                        integer(int(flops), key),
                        key,
                        source,
                        integer(int(lowered), key, 1),
                    )
        if op == "rcp" and dtype == output == "float32":
            fu, rate, grain, tail, unit, flops, key, _, lowered = self.vector("exp2", dtype, output)
            return fu, rate, grain, tail, unit, flops, "cost.rcp.float32.*.0", "provisional_exp2_rate", lowered
        raise ValueError(f"no profile cost for {op} {dtype} -> {output}")

    def port(self, port):
        if port == "MATRIX_TSM_READ":
            rate = (self.rate("matrix_tsm_read_bytes_per_cycle")
                    if "matrix_tsm_read_bytes_per_cycle" in self.values
                    else self.rate("shared_bytes_per_cycle"))
            if self.calibration:
                return self.calibration.tsm_rates(port, rate), self.latency("shared_latency_cycles")
            return [("cu:TSM", rate)], self.latency("shared_latency_cycles")
        if port == "TSM" and self.calibration:
            return self.calibration.tsm_rates(port, self.rate("shared_bytes_per_cycle")), self.latency("shared_latency_cycles")
        # A zero-capacity CE cache is physically bypassed. CE_RETURN remains
        # the independent NoC endpoint constraint, not a cache SRAM port.
        if port in ("L2", "L2_WRITE") and self.count("local_cache_bytes", 0) == 0:
            return [], 0
        # Every tuple is a simultaneous constraint, not an extra serial charge.
        # In particular L2_WRITE consumes both the aggregate L2 and write ceiling.
        table = {
            "HBM": (
                [("device:HBM", self.rate("dram_bandwidth_gbps") * 1000 / self.rate("core_frequency_mhz"))],
                "dram_latency_cycles",
            ),
            "LLC": (
                [("device:LLC", self.rate("device_cache_bytes_per_cycle"))],
                "device_cache_latency_cycles",
            ),
            "CE_RETURN": (
                [("ce:RETURN", self.rate("local_cache_fabric_read_bytes_per_cycle"))],
                "fabric_latency_cycles",
            ),
            "L2": ([("ce:L2", self.rate("local_cache_bytes_per_cycle"))], "local_cache_latency_cycles"),
            "L2_WRITE": (
                [
                    ("ce:L2", self.rate("local_cache_bytes_per_cycle")),
                    ("ce:L2_WRITE", self.rate("local_cache_write_bytes_per_cycle")),
                ],
                "local_cache_latency_cycles",
            ),
            "KVD": ([("cu:KVD", self.rate("kvd_bytes_per_cycle"))], "kvd_latency_cycles"),
            "TSM": ([("cu:TSM", self.rate("shared_bytes_per_cycle"))], "shared_latency_cycles"),
        }
        require(port in table, f"unsupported explicit service port {port}")
        if port == "KVD":
            require(self.count("cus_per_kvd") == 1, "region v1 requires one KVD per CU")
            require(
                self.rate("kvd_write_bytes_per_cycle") == self.rate("kvd_bytes_per_cycle"),
                "region v1 requires symmetric KVD port rates",
            )
        if port == "LLC":
            require(
                self.rate("device_cache_write_bytes_per_cycle") == self.rate("device_cache_bytes_per_cycle"),
                "region v1 requires symmetric LLC port rates",
            )
        rates, latency = table[port]
        return rates, self.latency(latency)


def default_profile():
    here = Path(__file__).resolve().parent
    roots = (
        [Path(os.environ["GTSIM_CONFIG_DIR"])]
        if os.environ.get("GTSIM_CONFIG_DIR")
        else [here.parent / "configs", here.parent / "share" / "gtsim" / "configs"]
    )
    for root in roots:
        candidate = root / "ppu15" / "device.cfg"
        if candidate.is_file():
            return candidate
    raise ValueError("cannot locate configs/ppu15/device.cfg; pass --profile")
