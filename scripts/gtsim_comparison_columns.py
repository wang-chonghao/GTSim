"""Publish optimization comparisons from each device's latest result batch."""

import json
import math


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def positive_time(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise ValueError("Invalid prediction: " + name)
    return value


def latest_results(data, tuning15, tuning17, a6):
    """Pair published winners with the baselines from the same result batch."""
    names = {c["name"] for c in data["cases"] if c["backend"] == "tilelang"}
    winners = {c["name"]: c for c in tuning17["rows"]}
    if (len(winners) != len(tuning17["rows"]) or names != set(winners)
            or names != set(tuning15["cases"]) or (a6 is not None and names != set(a6))):
        raise ValueError("Latest prediction sources do not match the TileLang cases")
    fields = ("name", "family", "shapes", "options", "group", "source_symbol", "backend",
              "shape_origin", "input_origin", "hardware")
    rows = []
    for original in data["cases"]:
        row = {key: original[key] for key in fields if key in original}
        row.update(ppu15_us=None, ppu17_us=None, a6_optimized_us=None,
                   ppu15_baseline_us=None, ppu17_baseline_us=None,
                   error15_hot_pct=None, error15_cold_pct=None)
        if row["backend"] == "tilelang":
            name = row["name"]
            p15, p17 = tuning15["cases"][name], winners[name]
            if not p17.get("recheck_equal") or p17["family"] != row["family"] or p17["shapes"] != row["shapes"]:
                raise ValueError("Unverified or mismatched PPU 1.7 winner: " + name)
            row.update(ppu15_us=positive_time(p15["after"], name),
                       ppu17_us=positive_time(p17["best_us"], name),
                       ppu15_baseline_us=positive_time(p15["before"], name),
                       ppu17_baseline_us=positive_time(p17["baseline_us"], name),
                       optimization15_mode=p15["mode"],
                       optimization17_mode=p17["origin"] + " / " + p17["mode"],
                       optimization17_evidence=p17["evidence"])
            if a6 is not None:
                row["a6_optimized_us"] = positive_time(a6[name], name)
            hardware = row.get("hardware") or {}
            if hardware.get("status") == "passed":
                for state in ("hot", "cold"):
                    measured = hardware.get(state + "_median_us")
                    if measured is not None:
                        row["error15_" + state + "_pct"] = 100 * (row["ppu15_us"] / positive_time(measured, name) - 1)
        rows.append(row)
    return dict(
        schema="gtsim.latest-predictions.v1", cases=rows,
        hardware_metadata=data.get("hardware_metadata"),
        prediction_sources={
            "ppu15": {"file": "DeepSeek-V4.1-PPU15-dsl-optimization.json",
                      "source_commit": tuning15["source_commit"], "scope": tuning15["scope"]},
            "ppu17": {"file": "DeepSeek-V4.1-PPU17-tile-optimization.json",
                      "source_report": tuning17["metadata"]["source_report"],
                      "profile_sha256": tuning17["metadata"]["profile_sha256"]},
            "a6": {"file": "DeepSeek-V4.1-A6-optimized.json"} if a6 is not None else None,
        },
    )


SCRIPT = r'''
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=v=>v==null?'—':v.toFixed(4);
const pct=v=>v==null?'—':v.toFixed(2)+'%';
const shape=c=>Object.entries(c.shapes||{}).map(([k,v])=>k+'='+JSON.stringify(v)).join(', ');
let sortKey=null,sortDir=1;
function sortValue(c,k){if(k==='hot')return c.hardware?.hot_median_us;if(k==='cold')return c.hardware?.cold_median_us;return c[k];}
function matches(c){return (!$('group').value||c.group===$('group').value)&&(!$('backend').value||c.backend===$('backend').value)&&(!$('search').value||(c.name+' '+shape(c)+' '+c.family).toLowerCase().includes($('search').value.toLowerCase()));}
function hardwareValue(c,key){return c.hardware?.status==='passed'?fmt(c.hardware[key]):'—';}
function cell(value,cls='num'){return '<td class="'+cls+'">'+value+'</td>';}
function render(){
 document.querySelectorAll('.sort-btn').forEach(b=>b.textContent=b.dataset.sort===sortKey?(sortDir===1?'↑':'↓'):'↕');
 const cs=DATA.cases.filter(matches);
 if(sortKey)cs.sort((a,b)=>{const x=sortValue(a,sortKey),y=sortValue(b,sortKey);if(x==null&&y==null)return a.name.localeCompare(b.name);if(x==null)return 1;if(y==null)return -1;return (x-y)*sortDir||a.name.localeCompare(b.name);});
 $('count').textContent=cs.length;
 $('body').innerHTML=cs.map(c=>'<tr>'+
 cell('<span class="case-name">'+esc(c.name)+'</span><div class="table-shape">'+esc(shape(c))+'</div><div class="small muted">'+esc(c.source_symbol)+' · '+esc(c.family)+'</div>','')+
 cell(c.backend==='tilelang'?'TileLang':'PyTorch','')+
 cell(hardwareValue(c,'hot_median_us'))+cell(hardwareValue(c,'cold_median_us'))+
 cell(fmt(c.ppu15_baseline_us),'num value')+
 cell(fmt(c.ppu15_us)+'<div class="small muted">'+esc(c.optimization15_mode)+'</div>','num value')+
 cell(pct(c.error15_hot_pct))+cell(pct(c.error15_cold_pct))+
 cell(fmt(c.ppu17_baseline_us),'num value')+
 cell(fmt(c.ppu17_us)+'<div class="small muted">'+esc(c.optimization17_mode)+'</div>','num value')+
 cell(fmt(c.a6_optimized_us),'num value')+
 cell('<span class="badge '+(c.hardware?.status==='failed'?'warn':'')+'">'+(c.hardware?.status==='failed'?'失败':c.hardware?.status==='passed'?'通过':'待提供')+'</span>','')+'</tr>').join('');
}
for(const group of [...new Set(DATA.cases.map(c=>c.group).filter(Boolean))].sort())$('group').add(new Option(group,group));
document.querySelectorAll('.sort-btn').forEach(b=>b.onclick=()=>{const k=b.dataset.sort;if(k===sortKey)sortDir*=-1;else{sortKey=k;sortDir=1;}render();});
$('group').onchange=render;$('backend').onchange=render;$('search').oninput=render;render();
'''


def render_latest(page, data):
    """Reuse the report stylesheet, rendering only the current result schema."""
    prefix = page[:page.index("<body>")]
    if ".sort-btn{" not in prefix:
        prefix = prefix.replace("</style>", ".sort-btn{border:0;background:transparent;color:#14736e}</style>")
    columns = [("1.5 热态 / µs", "hot"), ("1.5 冷态 / µs", "cold"),
               ("1.5 优化前 / µs", "ppu15_baseline_us"),
               ("1.5 优化后最优 / µs", "ppu15_us"), ("1.5 优化后热态误差", "error15_hot_pct"),
               ("1.5 优化后冷态误差", "error15_cold_pct"),
               ("1.7 优化前 / µs", "ppu17_baseline_us"), ("1.7 优化后最优 / µs", "ppu17_us"),
               ("A6 优化后最优 / µs", "a6_optimized_us")]
    headers = ''.join(f'<th class="num">{title}<button class="sort-btn" data-sort="{key}" title="升序/降序">↕</button></th>' for title, key in columns)
    body = '''<body><main><div class="eyebrow">DEEPSEEK V4.1 / LATEST PREDICTIONS</div>
<h1>DeepSeek V4.1 · 最新算子耗时</h1>
<p class="intro">PPU 1.5、PPU 1.7 展示各自最新一轮的“优化前 / 优化后最优”预测，方案标在最优数值下方。A6 展示已提供的优化后结果。PPU 1.5 保留热态、冷态实测，误差按优化后最优预测计算。</p>
<div class="card"><div class="toolbar"><select id="group"><option value="">全部分类</option></select><select id="backend"><option value="">全部后端</option><option value="tilelang">TileLang</option><option value="pytorch_model">PyTorch</option></select><input id="search" placeholder="筛选用例 / Shape"><span>显示 <b id="count">0</b> 个用例</span></div>
<div class="tablewrap"><table><thead><tr><th>用例 / Shape</th><th>后端</th>''' + headers + '''<th>1.5 实测状态</th></tr></thead><tbody id="body"></tbody></table></div></div>
<p class="intro small">时间单位为 µs。误差 = (1.5 优化后最优预测 / 对应实测 − 1) × 100%。未仿真或实测失败的项目显示“—”。PPU 1.7 暂无实机测量。<br>
1.5 优化前后均取自现有 DSL 寻优记录；1.7 优化前采用 ISSUE 16 修正后的基线，优化后采用该轮独立复跑确认的最优结果。两者来自各自的验证批次，1.5 未纳入 ISSUE 16 的重新验证。A6 未提供优化前数据。<br>
来源：<a href="DeepSeek-V4.1-PPU15-dsl-optimization.json">PPU 1.5</a> · <a href="DeepSeek-V4.1-PPU17-tile-optimization.json">PPU 1.7</a> · <a href="DeepSeek-V4.1-A6-optimized.json">A6</a> · <a href="DeepSeek-V4.1-PPU15-hardware.json">1.5 实测</a>。</p>
</main><script>
'''
    packed = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return prefix + body + "const DATA=" + packed + ";\n" + SCRIPT + "\n</script></body></html>\n"


def update_comparisons(result):
    path = result / "DeepSeek-V4.1-PPU15-tile-time-comparison.json"
    a6 = result / "DeepSeek-V4.1-A6-optimized.json"
    data = latest_results(read(path), read(result / "DeepSeek-V4.1-PPU15-dsl-optimization.json"),
                          read(result / "DeepSeek-V4.1-PPU17-tile-optimization.json"),
                          read(a6) if a6.exists() else None)
    for device in ("15", "17"):
        page = result / f"DeepSeek-V4.1-PPU{device}-tile-time-comparison.html"
        selected = dict(data, cases=[c for c in data["cases"] if device == "15" or c["backend"] == "tilelang"])
        page.write_text(render_latest(page.read_text(encoding="utf-8"), selected), encoding="utf-8", newline="\n")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
