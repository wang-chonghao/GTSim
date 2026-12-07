"""Derived useful-work MFU, independent of resource busy counters."""
from math import prod


def gemm_mfu(summary, profile):
    useful_flops = 2 * prod(summary['shape'])
    peak_flops_s = (float(profile['tile_peak.cube.float16.float32'].split()[0])
                    * int(profile['cu_count']) * float(profile['core_frequency_mhz']) * 1e6)
    rows = []
    for record in sorted(summary['records'], key=lambda r: r['l2_kib']):
        seconds = record['microseconds'] * 1e-6
        if seconds <= 0 or peak_flops_s <= 0:
            raise ValueError('MFU requires positive kernel duration and peak')
        rows.append(dict(l2_kib=record['l2_kib'], microseconds=record['microseconds'],
                         achieved_tflops=useful_flops / seconds / 1e12,
                         mfu=useful_flops / (seconds * peak_flops_s)))
    return dict(useful_flops=useful_flops, peak_tflops=peak_flops_s/1e12,
                formula='2*M*N*K / (kernel_seconds * full_device_FP16_cube_peak_FLOPs_per_second)',
                time_scope='complete simulated kernel including final writeback', records=rows)
