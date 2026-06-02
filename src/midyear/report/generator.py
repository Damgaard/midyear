"""HTML deck generator — converts DeckData into a self-contained presentation."""

import html
import json
from pathlib import Path
from typing import Any

from midyear.report.models import AllocationClass, DeckData, GrowthPoint


def _e(text: str) -> str:
    """HTML-escape plain text."""
    return html.escape(text)


def _bold(text: str) -> str:
    """Convert <b>…</b> markers to navy-emphasis spans."""
    return text.replace("<b>", '<strong class="nv">').replace("</b>", "</strong>")


def _growth_svg(series: list[GrowthPoint], y_min: float, y_max: float) -> str:
    n = len(series)
    pts: list[tuple[float, float, GrowthPoint]] = []
    for i, pt in enumerate(series):
        x = i / (n - 1) * 1100
        y = 40 + (1 - (pt.value - y_min) / (y_max - y_min)) * 260
        pts.append((x, y, pt))

    # Area path
    line_d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y, _) in enumerate(pts))
    area_d = f"{line_d} L1100,300 L0,300 Z"

    circles = "\n        ".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{9 if pt.highlight else 6}" />' for x, y, pt in pts
    )

    def label_anchor(i: int, total: int) -> str:
        if i == 0:
            return "start"
        if i == total - 1:
            return "end"
        return "middle"

    value_labels = "\n        ".join(
        f'<text x="{x:.1f}" y="{y - 22:.1f}" text-anchor="{label_anchor(i, n)}"'
        f"{' fill="#2c3e63"' if pt.highlight else ''}>{_e(pt.valueLabel)}</text>"
        for i, (x, y, pt) in enumerate(pts)
    )

    year_labels = "\n        ".join(
        f'<text x="{x:.1f}" y="344" text-anchor="{label_anchor(i, n)}"'
        f"{' fill="#2c3e63"' if pt.highlight else ''}>{_e(pt.label)}</text>"
        for i, (x, _, pt) in enumerate(pts)
    )

    return f"""<svg viewBox="0 0 1100 400" style="width: 100%; height: auto;" preserveAspectRatio="xMidYMid meet" font-family="'IBM Plex Mono', monospace">
        <line x1="0" y1="300" x2="1100" y2="300" stroke="rgba(32,36,43,0.18)" stroke-width="1.5" />
        <path d="{area_d}" fill="rgba(44,62,99,0.10)" />
        <path d="{line_d}" fill="none" stroke="#2c3e63" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round" />
        <g fill="#2c3e63">
        {circles}
        </g>
        <g fill="#20242b" font-size="24" font-weight="500">
        {value_labels}
        </g>
        <g fill="#6f6f68" font-size="26" letter-spacing="1">
        {year_labels}
        </g>
      </svg>"""


def _donut_gradient(classes: list[AllocationClass]) -> str:
    stops = []
    cumulative = 0.0
    for cls in classes:
        start_deg = cumulative * 3.6
        cumulative += cls.pct
        end_deg = cumulative * 3.6
        stops.append(f"{cls.color} {start_deg:.1f}deg {end_deg:.1f}deg")
    return "conic-gradient(" + ", ".join(stops) + ")"


def _delta_str(delta: int) -> str:
    if delta > 0:
        return f"+{delta}"
    if delta < 0:
        return f"−{abs(delta)}"
    return "0"


def _dots(severity: int, total: int = 3) -> str:
    return "".join(f'<span class="dot{"  on" if i < severity else ""}"></span>' for i in range(total))


def _slide_cover(data: DeckData) -> str:
    r = data.report
    o = data.office
    return f"""  <!-- 1 · COVER -->
  <section data-label="Cover" class="slide cover">
    <div class="topbar"><span>{_e(o.name)}</span><span>{_e(o.confidentiality)}</span></div>
    <p class="eyebrow anim">{_e(r.kicker)}</p>
    <h1 class="anim d1">{_e(r.titleLine1)}<br/>{_e(r.titleLine2)}</h1>
    <p class="sub anim d2">{_e(r.subtitle)}</p>
    <div class="botbar"><span>{_e(o.shortName)}</span><span>01 / {r.slideCount}</span></div>
  </section>"""


def _slide_glance(data: DeckData) -> str:
    cells = ""
    for item in data.glance:
        big_class = "big sm" if item.size == "sm" else "big"
        cells += f"""      <div class="cell anim d1"><div class="lbl">{_e(item.label)}</div><div class="{big_class}">{_e(item.value)}</div><div class="note">{_e(item.note)}</div></div>\n"""
    return f"""  <!-- 2 · AT A GLANCE -->
  <section data-label="At a Glance" class="slide">
    <p class="eyebrow anim">At a Glance</p>
    <h2 class="title anim d1">Where the family stands today</h2>
    <div class="statrow">
{cells}    </div>
    <div class="foot"><span>{_e(data.office.name)}</span><span>02 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_total_wealth(data: DeckData) -> str:
    tw = data.totalWealth
    # Split value into number and unit suffix (e.g. "$184.2M" → "$184.2" + "M")
    value = tw.value
    suffix = ""
    if value and value[-1].isalpha():
        suffix = value[-1]
        value = value[:-1]
    return f"""  <!-- 3 · TOTAL FAMILY WEALTH -->
  <section data-label="Total Family Wealth" class="slide hero">
    <p class="eyebrow anim">Total Family Wealth</p>
    <p class="num anim d1">{_e(value)}<small>{_e(suffix)}</small></p>
    <hr class="rule-gold anim d2" style="margin: 44px 0 36px;" />
    <p class="lead anim d2" style="margin: 0;">{_bold(tw.narrative)}</p>
    <div class="foot"><span>{_e(data.office.name)}</span><span>03 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_growth(data: DeckData) -> str:
    g = data.growth
    svg = _growth_svg(g.series, g.yAxis.min, g.yAxis.max)
    return f"""  <!-- 4 · GROWTH OVER TIME -->
  <section data-label="Growth Over Time" class="slide">
    <p class="eyebrow anim">Growth Over Time</p>
    <h2 class="title anim d1">{_e(g.title)}</h2>
    <div class="anim d2" style="flex: 1; display: flex; align-items: center; margin-top: 20px;">
      {svg}
    </div>
    <p class="lead anim d3" style="margin-top: 4px;">{_e(g.caption)}</p>
    <div class="foot"><span>{_e(data.office.name)}</span><span>04 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_allocation(data: DeckData) -> str:
    alloc = data.allocation
    gradient = _donut_gradient(alloc.classes)
    legend_rows = "".join(
        f'        <div class="row"><span class="sw" style="background:{cls.color};"></span>'
        f'<span class="nm">{_e(cls.name)}</span><span class="pct">{cls.pct}%</span></div>\n'
        for cls in alloc.classes
    )
    return f"""  <!-- 5 · HOW THE WEALTH IS INVESTED -->
  <section data-label="How the Wealth Is Invested" class="slide">
    <p class="eyebrow anim">How the Wealth Is Invested</p>
    <h2 class="title anim d1">{_e(alloc.title)}</h2>
    <div class="body-2">
      <div class="donut-wrap anim d2">
        <div class="donut" style="background: {gradient};"></div>
        <div class="donut-hole"><div class="dh-num">{_e(alloc.centerNumber)}</div><div class="dh-lbl">{_e(alloc.centerLabel)}</div></div>
      </div>
      <div class="legend anim d2" style="flex: 1;">
{legend_rows}      </div>
    </div>
    <div class="foot"><span>{_e(data.office.name)}</span><span>05 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_allocation_vs_target(data: DeckData) -> str:
    avt = data.allocationVsTarget
    scale = avt.barScaleMax
    rows = ""
    for row in avt.rows:
        fill = row.current / scale * 100
        tick = row.target / scale * 100
        delta = _delta_str(row.current - row.target)
        rows += (
            f'      <div class="brow"><span class="bname">{_e(row.name)}</span>'
            f'<span class="track"><span class="fill" style="width:{fill:.1f}%;"></span>'
            f'<span class="tick" style="left:{tick:.1f}%;"></span></span>'
            f'<span class="bval">{row.current}%</span><span class="bdelta">{delta}</span></div>\n'
        )
    return f"""  <!-- 6 · ALLOCATION VS TARGETS -->
  <section data-label="Allocation vs. Targets" class="slide">
    <p class="eyebrow anim">Allocation vs. Long-Term Targets</p>
    <h2 class="title anim d1">{_e(avt.title)}</h2>
    <div class="barskey anim d1">
      <span class="k"><span class="kbar"></span>Current</span>
      <span class="k"><span class="ktick"></span>Long-term target</span>
    </div>
    <div class="bars anim d2">
{rows}    </div>
    <div class="foot"><span>{_e(data.office.name)}</span><span>06 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_liquidity(data: DeckData) -> str:
    liq = data.liquidity
    bar_segs = "".join(
        f'      <div class="seg" style="width:{t.pct}%; background:{t.color};">'
        f'<span class="p">{t.pct}%</span><span class="t">{_e(t.label)}</span></div>\n'
        for t in liq.tiers
    )
    cols = "".join(
        f'      <div class="c anim d2"><div class="ch">{_e(t.label)}</div>'
        f'<div class="cd">{_e(t.description)}</div>'
        f'<div class="ct">{_e(t.horizon)}</div></div>\n'
        for t in liq.tiers
    )
    return f"""  <!-- 7 · LIQUIDITY -->
  <section data-label="Liquidity &amp; Access" class="slide">
    <p class="eyebrow anim">Liquidity &amp; Access</p>
    <h2 class="title anim d1">{_e(liq.title)}</h2>
    <div class="liqbar anim d2">
{bar_segs}    </div>
    <div class="liqcols">
{cols}    </div>
    <div class="foot"><span>{_e(data.office.name)}</span><span>07 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_performance(data: DeckData) -> str:
    p = data.performance
    return f"""  <!-- 8 · PERFORMANCE VS EXPECTATIONS -->
  <section data-label="Performance vs. Expectations" class="slide">
    <p class="eyebrow anim">Performance vs. Expectations</p>
    <h2 class="title anim d1">{_e(p.title)}</h2>
    <div class="perf anim d2">
      <div class="pcell"><div class="plbl">{_e(p.planned.label)}</div><div class="pnum plan">{_e(p.planned.value)}</div><div class="pnote">{_e(p.planned.note)}</div></div>
      <div class="pcell"><div class="plbl">{_e(p.actual.label)}</div><div class="pnum act">{_e(p.actual.value)}</div><div class="pnote">{_e(p.actual.note)}</div></div>
    </div>
    <p class="objective anim d3">{_bold(p.objective)}</p>
    <div class="foot"><span>{_e(data.office.name)}</span><span>08 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_risks(data: DeckData) -> str:
    risks = data.risks
    rows = ""
    for item in risks.items:
        dots_html = _dots(item.severity)
        rows += f"""      <div class="risk">
        <span class="rn">{_e(item.rank)}</span>
        <span><span class="rname">{_e(item.name)}</span><div class="rdesc">{_e(item.description)}</div></span>
        <span class="rlevel">{_e(item.level)}<span class="dots">{dots_html}</span></span>
      </div>\n"""
    return f"""  <!-- 9 · BIGGEST RISKS -->
  <section data-label="The Biggest Risks" class="slide">
    <p class="eyebrow anim">The Biggest Risks</p>
    <h2 class="title anim d1">{_e(risks.title)}</h2>
    <div class="risks anim d2">
{rows}    </div>
    <div class="foot"><span>{_e(data.office.name)}</span><span>09 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_updates(data: DeckData) -> str:
    upd = data.updates
    cards = "".join(
        f'      <div class="c anim d2"><div class="cn">{_e(item.n)}</div>'
        f'<div class="ch">{_e(item.heading)}</div>'
        f'<div class="cd">{_e(item.detail)}</div></div>\n'
        for item in upd.items
    )
    return f"""  <!-- 10 · WORTH KNOWING -->
  <section data-label="Worth Knowing This Period" class="slide">
    <p class="eyebrow anim">Worth Knowing This Period</p>
    <h2 class="title anim d1">{_e(upd.title)}</h2>
    <div class="threeup">
{cards}    </div>
    <div class="foot"><span>{_e(data.office.name)}</span><span>10 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_decisions(data: DeckData) -> str:
    dec = data.decisions
    rows = "".join(
        f'      <div class="decision">\n'
        f'        <span class="when">{_e(item.when)}</span>\n'
        f'        <span><span class="what">{_e(item.what)}</span>'
        f'<div class="sub">{_e(item.sub)}</div></span>\n'
        f"      </div>\n"
        for item in dec.items
    )
    return f"""  <!-- 11 · DECISIONS AHEAD -->
  <section data-label="Decisions Ahead" class="slide">
    <p class="eyebrow anim">Decisions Ahead</p>
    <h2 class="title anim d1">{_e(dec.title)}</h2>
    <div class="decisions anim d2">
{rows}    </div>
    <div class="foot"><span>{_e(data.office.name)}</span><span>11 / {data.report.slideCount}</span></div>
  </section>"""


def _slide_closing(data: DeckData) -> str:
    c = data.closing
    o = data.office
    r = data.report
    return f"""  <!-- 12 · STEWARDSHIP (closing) -->
  <section data-label="Stewardship" class="slide closing">
    <p class="eyebrow anim">{_e(c.kicker)}</p>
    <h2 class="anim d1">{_e(c.headlineLine1)}<br/>{_e(c.headlineLine2)}</h2>
    <p class="line anim d2">{_e(c.line)}</p>
    <div class="contact"><span>{_e(o.shortName)} · {_e(o.contact)}</span><span>{_e(o.confidentiality)} · {r.slideCount} / {r.slideCount}</span></div>
  </section>"""


_CSS = """  deck-stage:not(:defined) { visibility: hidden; }
  html, body { margin: 0; padding: 0; background: #15202f; }

  :root {
    --bg: #f6f2ea;
    --ink: #20242b;
    --navy: #2c3e63;
    --navy-soft: #47598a;
    --gold: #b08d57;
    --muted: #6f6f68;
    --rule: rgba(32, 36, 43, 0.18);

    --type-eyebrow: 26px;
    --type-title: 80px;
    --type-subtitle: 44px;
    --type-body: 34px;
    --type-small: 27px;
    --type-micro: 24px;

    --pad-x: 130px;
    --pad-top: 104px;
    --pad-bottom: 90px;
    --gap-title: 22px;
  }

  .slide {
    background: var(--bg);
    color: var(--ink);
    font-family: 'Public Sans', sans-serif;
    font-weight: 400;
    padding: var(--pad-top) var(--pad-x) var(--pad-bottom);
    display: flex;
    flex-direction: column;
  }
  .slide * { box-sizing: border-box; }

  .eyebrow {
    font-family: 'IBM Plex Mono', monospace;
    font-size: var(--type-eyebrow);
    letter-spacing: 0.32em;
    text-transform: uppercase;
    color: var(--gold);
    font-weight: 500;
    margin: 0;
  }
  .title {
    font-family: 'Cormorant Garamond', serif;
    font-weight: 500;
    font-size: var(--type-title);
    line-height: 1.04;
    letter-spacing: -0.01em;
    margin: var(--gap-title) 0 0;
    max-width: 1500px;
    text-wrap: pretty;
  }
  .lead { font-size: var(--type-body); color: var(--muted); line-height: 1.5; max-width: 1180px; }
  .rule-gold { height: 2px; width: 90px; background: var(--gold); border: 0; }
  strong.nv { color: var(--navy); font-weight: 600; }

  .foot {
    position: absolute; bottom: 46px; left: var(--pad-x); right: var(--pad-x);
    display: flex; justify-content: space-between; align-items: center;
    font-family: 'IBM Plex Mono', monospace; font-size: var(--type-micro);
    letter-spacing: 0.2em; text-transform: uppercase; color: var(--muted);
  }
  .slide { position: relative; }

  .cover { align-items: center; justify-content: center; text-align: center; padding: 0 200px; }
  .cover .topbar, .cover .botbar {
    position: absolute; left: var(--pad-x); right: var(--pad-x);
    display: flex; justify-content: space-between;
    font-family: 'IBM Plex Mono', monospace; font-size: var(--type-micro);
    letter-spacing: 0.26em; text-transform: uppercase; color: var(--muted);
  }
  .cover .topbar { top: 60px; }
  .cover .botbar { bottom: 56px; }
  .cover h1 {
    font-family: 'Cormorant Garamond', serif; font-weight: 500;
    font-size: 152px; line-height: 0.96; margin: 34px 0 0; letter-spacing: -0.015em;
  }
  .cover .sub {
    font-family: 'Cormorant Garamond', serif; font-style: italic;
    font-size: 46px; color: var(--muted); margin-top: 40px; font-weight: 400;
    max-width: 1000px;
  }

  .statrow { display: grid; grid-template-columns: repeat(4, 1fr); margin-top: 90px; }
  .statrow .cell { padding: 0 54px; border-left: 1px solid var(--rule); }
  .statrow .cell:first-child { padding-left: 0; border-left: 0; }
  .statrow .lbl { font-family: 'IBM Plex Mono', monospace; font-size: var(--type-micro); letter-spacing: 0.16em; text-transform: uppercase; color: var(--muted); }
  .statrow .big { font-family: 'Cormorant Garamond', serif; font-size: 100px; line-height: 1; margin-top: 22px; font-weight: 500; }
  .statrow .big.sm { font-size: 64px; }
  .statrow .note { font-size: var(--type-small); color: var(--muted); margin-top: 16px; line-height: 1.4; }

  .hero { justify-content: center; }
  .hero .num { font-family: 'Cormorant Garamond', serif; font-size: 320px; line-height: 0.88; font-weight: 500; letter-spacing: -0.02em; margin: 24px 0 0; }
  .hero .num small { font-size: 0.45em; color: var(--navy); }

  .body-2 { display: flex; gap: 90px; flex: 1; align-items: center; margin-top: 44px; }

  .legend { display: flex; flex-direction: column; gap: 22px; }
  .legend .row { display: flex; align-items: center; gap: 24px; }
  .legend .sw { width: 22px; height: 22px; border-radius: 4px; flex: none; }
  .legend .nm { font-size: 30px; flex: 1; }
  .legend .pct { font-family: 'IBM Plex Mono', monospace; font-size: 30px; font-weight: 500; }

  .bars { display: flex; flex-direction: column; gap: 26px; flex: 1; justify-content: center; margin-top: 30px; }
  .bars .brow { display: grid; grid-template-columns: 360px 1fr 92px 84px; align-items: center; gap: 36px; }
  .bars .bname { font-size: var(--type-small); }
  .bars .track { position: relative; height: 22px; background: rgba(44,62,99,0.10); border-radius: 4px; }
  .bars .fill { position: absolute; top: 0; left: 0; height: 100%; background: var(--navy); border-radius: 4px; }
  .bars .tick { position: absolute; top: -7px; bottom: -7px; width: 2px; background: var(--gold); }
  .bars .bval { font-family: 'IBM Plex Mono', monospace; font-size: 28px; text-align: right; }
  .bars .bdelta { font-family: 'IBM Plex Mono', monospace; font-size: 24px; color: var(--muted); text-align: right; }
  .barskey { display: flex; gap: 44px; margin-top: 6px; font-family: 'IBM Plex Mono', monospace; font-size: var(--type-micro); color: var(--muted); letter-spacing: 0.04em; }
  .barskey .k { display: flex; align-items: center; gap: 12px; }
  .barskey .kbar { width: 26px; height: 12px; background: var(--navy); border-radius: 3px; }
  .barskey .ktick { width: 2px; height: 18px; background: var(--gold); }

  .liqbar { display: flex; height: 120px; border-radius: 8px; overflow: hidden; margin-top: 56px; }
  .liqbar .seg { display: flex; flex-direction: column; justify-content: center; padding: 0 36px; color: #fff; }
  .liqbar .seg .p { font-family: 'Cormorant Garamond', serif; font-size: 58px; line-height: 1; font-weight: 500; }
  .liqbar .seg .t { font-family: 'IBM Plex Mono', monospace; font-size: 24px; letter-spacing: 0.14em; text-transform: uppercase; margin-top: 8px; opacity: 0.9; }
  .liqcols { display: grid; grid-template-columns: repeat(3, 1fr); gap: 64px; margin-top: 56px; }
  .liqcols .c { }
  .liqcols .ch { font-family: 'Cormorant Garamond', serif; font-size: 40px; font-weight: 500; }
  .liqcols .cd { font-size: var(--type-small); color: var(--muted); margin-top: 14px; line-height: 1.5; }
  .liqcols .ct { font-family: 'IBM Plex Mono', monospace; font-size: 24px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--gold); margin-top: 16px; }

  .perf { display: grid; grid-template-columns: 1fr 1fr; gap: 0; margin-top: 56px; }
  .perf .pcell { padding: 0 70px; border-left: 1px solid var(--rule); }
  .perf .pcell:first-child { padding-left: 0; border-left: 0; }
  .perf .plbl { font-family: 'IBM Plex Mono', monospace; font-size: var(--type-micro); letter-spacing: 0.16em; text-transform: uppercase; color: var(--muted); }
  .perf .pnum { font-family: 'Cormorant Garamond', serif; font-size: 168px; line-height: 0.95; font-weight: 500; margin-top: 14px; }
  .perf .pnum.plan { color: var(--muted); }
  .perf .pnum.act { color: var(--navy); }
  .perf .pnote { font-size: var(--type-small); color: var(--muted); margin-top: 14px; line-height: 1.45; }
  .objective { margin-top: 64px; padding-top: 34px; border-top: 1px solid var(--rule); font-size: var(--type-body); color: var(--ink); max-width: 1300px; line-height: 1.5; }

  .risks { display: flex; flex-direction: column; flex: 1; justify-content: center; margin-top: 24px; }
  .risk { display: grid; grid-template-columns: 92px 1fr 230px; align-items: baseline; gap: 40px; padding: 30px 0; border-top: 1px solid var(--rule); }
  .risk:last-child { border-bottom: 1px solid var(--rule); }
  .risk .rn { font-family: 'Cormorant Garamond', serif; font-size: 56px; color: var(--gold); line-height: 1; font-weight: 500; }
  .risk .rname { font-family: 'Cormorant Garamond', serif; font-size: 46px; font-weight: 500; line-height: 1.05; }
  .risk .rdesc { font-size: var(--type-small); color: var(--muted); margin-top: 8px; line-height: 1.4; }
  .risk .rlevel { font-family: 'IBM Plex Mono', monospace; font-size: 24px; letter-spacing: 0.12em; text-transform: uppercase; text-align: right; color: var(--navy); }
  .risk .rlevel .dots { display: inline-flex; gap: 6px; margin-left: 14px; vertical-align: middle; }
  .risk .rlevel .dot { width: 11px; height: 11px; border-radius: 50%; background: var(--navy); opacity: 0.22; }
  .risk .rlevel .dot.on { opacity: 1; }

  .threeup { display: grid; grid-template-columns: repeat(3, 1fr); gap: 56px; flex: 1; align-items: stretch; margin-top: 56px; }
  .threeup .c { display: flex; flex-direction: column; border-top: 2px solid var(--navy); padding-top: 32px; }
  .threeup .cn { font-family: 'IBM Plex Mono', monospace; font-size: 24px; letter-spacing: 0.14em; color: var(--gold); }
  .threeup .ch { font-family: 'Cormorant Garamond', serif; font-size: 44px; font-weight: 500; line-height: 1.06; margin-top: 22px; }
  .threeup .cd { font-size: var(--type-small); color: var(--muted); margin-top: 20px; line-height: 1.5; }

  .decisions { display: flex; flex-direction: column; flex: 1; justify-content: center; margin-top: 20px; }
  .decision { display: grid; grid-template-columns: 230px 1fr; align-items: baseline; gap: 56px; padding: 36px 0; border-top: 1px solid var(--rule); }
  .decision:last-child { border-bottom: 1px solid var(--rule); }
  .decision .when { font-family: 'IBM Plex Mono', monospace; font-size: 26px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--gold); }
  .decision .what { font-family: 'Cormorant Garamond', serif; font-size: 48px; font-weight: 500; line-height: 1.08; }
  .decision .sub { font-size: var(--type-small); color: var(--muted); margin-top: 10px; line-height: 1.4; }

  .closing { background: var(--navy); color: #f3efe6; align-items: flex-start; justify-content: center; }
  .closing .eyebrow { color: #d8c39a; }
  .closing h2 { font-family: 'Cormorant Garamond', serif; font-weight: 500; font-size: 104px; line-height: 1.04; letter-spacing: -0.01em; margin: 22px 0 0; max-width: 1400px; text-wrap: pretty; }
  .closing .line { font-size: var(--type-body); color: #cdd2df; margin-top: 40px; max-width: 1100px; line-height: 1.5; }
  .closing .contact { position: absolute; bottom: 46px; left: var(--pad-x); right: var(--pad-x); display: flex; justify-content: space-between; font-family: 'IBM Plex Mono', monospace; font-size: var(--type-micro); letter-spacing: 0.18em; text-transform: uppercase; color: #aab2c6; border-top: 1px solid rgba(255,255,255,0.18); padding-top: 26px; }

  .donut-wrap { position: relative; width: 480px; height: 480px; flex: none; }
  .donut { width: 480px; height: 480px; border-radius: 50%; }
  .donut-hole { position: absolute; inset: 130px; border-radius: 50%; background: var(--bg); display: flex; flex-direction: column; align-items: center; justify-content: center; }
  .donut-hole .dh-num { font-family: 'Cormorant Garamond', serif; font-size: 84px; line-height: 1; color: var(--navy); font-weight: 500; }
  .donut-hole .dh-lbl { font-family: 'IBM Plex Mono', monospace; font-size: 24px; letter-spacing: 0.14em; color: var(--muted); text-transform: uppercase; margin-top: 8px; }"""


_THUMBNAIL = """<template id="__bundler_thumbnail">
  <svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
    <rect width="100" height="100" rx="14" fill="#2c3e63"/>
    <text x="50" y="54" text-anchor="middle" dominant-baseline="central" font-family="Georgia, 'Times New Roman', serif" font-size="48" fill="#d8c39a">H</text>
  </svg>
</template>"""


def build_html(data: DeckData) -> str:
    """Render the full deck HTML from structured data."""
    slides = "\n\n".join(
        [
            _slide_cover(data),
            _slide_glance(data),
            _slide_total_wealth(data),
            _slide_growth(data),
            _slide_allocation(data),
            _slide_allocation_vs_target(data),
            _slide_liquidity(data),
            _slide_performance(data),
            _slide_risks(data),
            _slide_updates(data),
            _slide_decisions(data),
            _slide_closing(data),
        ],
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{_e(data.office.name)} — Mid-Year Review</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Public+Sans:wght@300;400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet" />
<style>
{_CSS}
</style>
</head>
<body>
<deck-stage width="1920" height="1080">

{slides}

</deck-stage>
<script src="deck-stage.js"></script>

{_THUMBNAIL}
</body>
</html>
"""


def generate_report_from_dict(data_dict: dict[str, Any], output_path: Path) -> None:
    """Validate a data dict and write the generated HTML deck.

    Args:
        data_dict: Deck data as a plain dict (will be validated with Pydantic).
        output_path: Path where the output HTML file will be written.

    """
    data = DeckData.model_validate(data_dict)
    html_content = build_html(data)
    output_path.write_text(html_content, encoding="utf-8")


def generate_report(data_path: Path, output_path: Path) -> None:
    """Load deck-data.json and write the generated HTML deck.

    Args:
        data_path: Path to the deck-data.json file.
        output_path: Path where the output HTML file will be written.

    """
    raw = json.loads(data_path.read_text(encoding="utf-8"))
    generate_report_from_dict(raw, output_path)
