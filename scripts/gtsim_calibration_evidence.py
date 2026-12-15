"""Offline analysis only. Never edit a hardware profile from event or ACU data."""
import argparse
import csv
import json
from math import isfinite
from pathlib import Path
from statistics import median


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def bm_read_envelope(results):
    """Fit a low-concurrency slope and a measured read ceiling, hold out other grids."""
    def rows(name):
        with (results / name).open(encoding='utf-8-sig', newline='') as src:
            return list(csv.DictReader(src))

    points = {}
    for r in rows('card4_optimized_20260930/core_ramp_summary.csv'):
        if r['mode'] != 'read':
            continue
        b = int(r['blocks'])
        v = float(r['requested_user_GBps_median'])
        check(b > 0 and b not in points and 0 < v < float('inf') and
              (r['threads'],r['device_cus'],r['blocks_per_cu']) == ('512','39','4'),
              'unexpected BM geometry')
        points[b] = v
    fit = {4,16,32,48,64}
    check(fit | {156} <= points.keys() and len(points) > len(fit)+1, 'missing fit/validation data')
    slope = median(points[b]/b for b in fit)
    peak = points[156]
    errors = {b:100*abs(min(b*slope,peak)/v-1) for b,v in points.items() if b not in fit | {156}}
    ratios = [float(r['dram_read_bytes'])/float(r['dram_read_sectors'])
              for r in rows('ai_bench_cache_card7_20260930/profile_summary.csv')]
    check(ratios and all(x == ratios[0] == 16 for x in ratios), 'ambiguous ACU accounting unit')
    return dict(scope='BM 512-thread streaming read, requested GB/s; no store or cache-line inference',
                fit_blocks=sorted(fit | {156}), acu_points=len(ratios), held_out_ape_pct=errors,
                median_ape_pct=median(errors.values()), max_ape_pct=max(errors.values()),
                sensitivity_only=dict(dram_read_sector_bytes=16,dram_read_gbps_per_cta=slope,
                                      dram_read_saturation_gbps=peak))


def timing(records, kernel_us=None):
    """Each hot sample in deepseek_v41.py has already been divided by repeat."""
    fields = ('case','timing','target','clock_note','device','seed','pass_configs','warmup',
              'static_bindings','source','torch','tilelang')
    identity = None
    samples = {}
    for r in records:
        check(r['status']=='passed' and r['timing'] in ('graph','event')
              and r['validation']['status']=='passed', 'invalid benchmark run')
        binary = r['binary'].get('sha256')
        check(binary and len(binary)==64, 'missing binary hash')
        key = (binary, r.get('sha256'), *(r[f] for f in fields))
        check(identity is None or identity==key, 'incompatible measurements')
        identity = key
        n = r['hot_launches_per_sample']
        check(type(n) is int and n>=1 and len(r['hot_us'])>=3, 'invalid hot repeat/sample count')
        for us in r['hot_us']:
            check(isfinite(us) and us>0, 'invalid hot time')
            samples.setdefault(n,[]).append(us*n)
    check(len(samples)>=3,'need at least three different repeat counts')
    windows = sorted((n, median(v)) for n,v in samples.items())
    slope = median((b-a)/(m-n) for i,(n,a) in enumerate(windows) for m,b in windows[i+1:])
    offset = median(y-slope*n for n,y in windows)
    err = max(abs(y-(offset+slope*n))/y for n,y in windows)
    result = dict(timing=records[0]['timing'], windows_us=windows, fixed_window_us=offset,
                  per_launch_including_kernel_us=slope, max_relative_residual=err,
                  cold_used=False, candidate=None)
    if kernel_us is not None:
        check(isfinite(kernel_us) and kernel_us>0, 'invalid matched kernel duration')
        result['gap_us']=slope-kernel_us
        # A nonnegative linear fit is necessary but cannot establish equivalence.
        if offset>=0 and slope>=kernel_us and err<=0.05:
            result['candidate'] = dict(event_gap_us=slope-kernel_us,event_window_us=offset)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('bm').add_argument('results',type=Path)
    events = sub.add_parser('timing')
    events.add_argument('files',type=Path,nargs='+',help='result.json files or repeat-scan directories')
    events.add_argument('--kernel-us',type=float,help='matched ACU total device time per launch')
    args = parser.parse_args()
    try:
        out = (bm_read_envelope(args.results) if args.command=='bm' else
               timing([json.loads(f.read_bytes()) for p in args.files
                       for f in (sorted(p.glob('repeat-*/result.json')) if p.is_dir() else [p])],
                      args.kernel_us))
        print(json.dumps(out,indent=2,allow_nan=False))
    except (KeyError,OSError,TypeError,ValueError,ZeroDivisionError) as exc:
        parser.error(str(exc))
