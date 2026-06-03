"""Build DeckData from pipeline results, overlaying on a base DeckData.

Takes the three pipeline results (wealth_history, assets, notion_report) and
maps them onto the DeckData model. Fields not covered by any pipeline
(office, report, closing, performance) are carried over from the base.
"""

from collections import defaultdict
from typing import cast

from midyear.report.models import (
    Allocation,
    AllocationClass,
    AllocationVsTarget,
    AllocationVsTargetRow,
    DecisionItem,
    Decisions,
    DeckData,
    GlanceItem,
    Growth,
    GrowthAxis,
    GrowthPoint,
    Liquidity,
    LiquidityTier,
    RiskItem,
    Risks,
    TotalWealth,
    UpdateItem,
    Updates,
)
from midyear.report.pipeline import AssetsResult, NotionReportResult, WealthHistoryResult

# Display metadata keyed by asset_type — order defines the donut/legend order.
_ASSET_TYPE_META: dict[str, tuple[str, str]] = {
    "public_equities": ("Public Equities", "#2c3e63"),
    "private_equity_ventures": ("Private Equity & Venture", "#47598a"),
    "real_estate": ("Real Estate", "#6c7fa6"),
    "fixed_income_credit": ("Fixed Income & Credit", "#9aa8c4"),
    "cash_equivalents": ("Cash & Equivalents", "#c4ccda"),
    "legacy": ("Legacy", "#b08d57"),
    "hedge_absolute_return": ("Hedge / Absolute Return", "#d8c39a"),
    "other": ("Other", "#e0d8c0"),
}

_LIQUIDITY_META: dict[str, tuple[str, str, str, str]] = {
    "liquid": (
        "Liquid",
        "#2c3e63",
        "Within days",
        "Cash and public-market holdings that can be drawn on quickly for spending or opportunities.",
    ),
    "semi_liquid": (
        "Semi-liquid",
        "#6c7fa6",
        "Quarterly · annually",
        "Hedge and credit positions accessible through periodic redemption windows.",
    ),
    "illiquid": (
        "Illiquid",
        "#b08d57",
        "Multi-year horizon",
        "Private equity, real estate and direct holdings held for long-term growth.",
    ),
}

# Asset types that have target_*_pct fields in the wealth history, in display order.
_ALLOC_TARGET_TYPES: list[tuple[str, str, str]] = [
    ("public_equities", "Public Equities", "target_public_equities_pct"),
    ("private_equity_ventures", "Private Equity & Venture", "target_private_equity_pct"),
    ("real_estate", "Real Estate", "target_real_estate_pct"),
    ("fixed_income_credit", "Fixed Income & Credit", "target_fixed_income_pct"),
    ("cash_equivalents", "Cash & Equivalents", "target_cash_pct"),
    ("legacy", "Legacy", "target_legacy_pct"),
]


def _fmt_m(value: float) -> str:
    """Format a value in millions, e.g. 184.2 → '$184.2M'."""
    if value == int(value):
        return f"${value:.0f}M"
    return f"${value:.1f}M"


def _fmt_pct(value: float) -> str:
    """Format a percentage with sign, e.g. 4.1 → '+4.1%'."""
    return f"{value:+.1f}%"


def _build_growth(wealth: WealthHistoryResult, current_total_m: float) -> Growth:
    complete = [r for r in wealth.rows if r.total_wealth_m is not None]
    incomplete = [r for r in wealth.rows if r.total_wealth_m is None]

    series: list[GrowthPoint] = [
        GrowthPoint(
            label=str(r.year),
            value=cast(float, r.total_wealth_m),
            valueLabel=_fmt_m(cast(float, r.total_wealth_m)),
        )
        for r in complete
    ]

    # Add current (mid-year) point from the assets total.
    if incomplete:
        current_year = incomplete[-1].year
        label = f"H1 '{str(current_year)[2:]}"
    elif complete:
        current_year = complete[-1].year + 1
        label = f"H1 '{str(current_year)[2:]}"
    else:
        label = "Now"
    series.append(GrowthPoint(label=label, value=current_total_m, valueLabel=_fmt_m(current_total_m), highlight=True))

    values = [pt.value for pt in series]
    spread = max(values) - min(values)
    margin = max(spread * 0.15, 5.0)
    y_axis = GrowthAxis(min=round(min(values) - margin), max=round(max(values) + margin))

    return Growth(
        title="Steady growth across five years",
        yAxis=y_axis,
        series=series,
        caption="The portfolio has grown steadily; short-term dips have been followed by full recovery.",
    )


def _build_total_wealth(wealth: WealthHistoryResult, current_total_m: float) -> TotalWealth:
    complete = [r for r in wealth.rows if r.total_wealth_m is not None]

    ytd_pct = 0.0
    if complete:
        prev = complete[-1].total_wealth_m
        ytd_pct = (current_total_m / prev - 1) * 100  # type: ignore[operator]

    five_yr_pct = 0.0
    current_year = max((r.year for r in wealth.rows), default=0)
    five_yr_row = next((r for r in complete if r.year == current_year - 5), None)
    if five_yr_row and five_yr_row.total_wealth_m:
        five_yr_pct = ((current_total_m / five_yr_row.total_wealth_m) ** (1 / 5) - 1) * 100

    ytd_str = f"{ytd_pct:+.1f}%"
    five_yr_str = f"{five_yr_pct:+.1f}%"
    narrative = (
        f"Up <b>{ytd_str}</b> so far this year and roughly <b>{five_yr_str}</b> a year over"
        " the past five — comfortably ahead of inflation, after spending and tax."
    )
    return TotalWealth(
        value=_fmt_m(current_total_m),
        narrative=narrative,
        ytdPct=ytd_str,
        fiveYearAnnualizedPct=five_yr_str,
    )


def _build_allocation(assets: AssetsResult) -> Allocation:
    totals: dict[str, float] = defaultdict(float)
    for a in assets.assets:
        totals[a.asset_type] += a.current_value_m
    grand_total = sum(totals.values()) or 1.0

    classes: list[AllocationClass] = []
    for asset_type, (name, color) in _ASSET_TYPE_META.items():
        if asset_type not in totals:
            continue
        pct = round(totals[asset_type] / grand_total * 100)
        classes.append(AllocationClass(name=name, pct=pct, color=color))

    return Allocation(
        title="A diversified, multi-asset portfolio",
        centerNumber=str(len(classes)),
        centerLabel="Asset Classes",
        classes=classes,
    )


def _build_allocation_vs_target(assets: AssetsResult, wealth: WealthHistoryResult) -> AllocationVsTarget:
    totals: dict[str, float] = defaultdict(float)
    for a in assets.assets:
        totals[a.asset_type] += a.current_value_m
    grand_total = sum(totals.values()) or 1.0

    most_recent = max(wealth.rows, key=lambda r: r.year) if wealth.rows else None

    rows: list[AllocationVsTargetRow] = []
    for asset_type, display_name, target_field in _ALLOC_TARGET_TYPES:
        current_pct = round(totals.get(asset_type, 0.0) / grand_total * 100)
        target_pct = getattr(most_recent, target_field, 0) if most_recent else 0
        rows.append(AllocationVsTargetRow(name=display_name, current=current_pct, target=target_pct))

    bar_scale_max = max((max(r.current, r.target) for r in rows), default=40)
    # Round up to nearest 10 for a clean scale.
    bar_scale_max = ((bar_scale_max + 9) // 10) * 10

    return AllocationVsTarget(
        title="Close to plan, with room to rebalance",
        barScaleMax=bar_scale_max,
        rows=rows,
    )


def _build_liquidity(assets: AssetsResult) -> Liquidity:
    totals: dict[str, float] = defaultdict(float)
    for a in assets.assets:
        totals[a.liquidity_bucket] += a.current_value_m
    grand_total = sum(totals.values()) or 1.0

    tiers: list[LiquidityTier] = []
    for bucket, (label, color, horizon, description) in _LIQUIDITY_META.items():
        if bucket not in totals:
            continue
        pct = round(totals[bucket] / grand_total * 100)
        tiers.append(LiquidityTier(label=label, pct=pct, color=color, horizon=horizon, description=description))

    majority_label = (tiers[0].label if tiers else "").lower()
    return Liquidity(
        title=f"Nearly {majority_label} half is available within days"
        if majority_label == "liquid"
        else "Portfolio liquidity breakdown",
        tiers=tiers,
    )


def _build_risks(notion: NotionReportResult) -> Risks:
    items = [
        RiskItem(
            rank=f"{i + 1:02d}",
            name=w.name,
            description=w.description,
            level=w.level,
            severity=w.severity,
        )
        for i, w in enumerate(notion.watching)
    ]
    n = len(items)
    title = f"{'Four' if n == 4 else str(n)} thing{'s' if n != 1 else ''} we are watching"
    return Risks(title=title, items=items)


def _build_updates(notion: NotionReportResult) -> Updates:
    items = [UpdateItem(n=f"{i + 1:02d}", heading=u.heading, detail=u.detail) for i, u in enumerate(notion.updates)]
    n = len(items)
    title = f"{'Three' if n == 3 else str(n)} update{'s' if n != 1 else ''} since the last review"
    return Updates(title=title, items=items)


def _build_decisions(notion: NotionReportResult) -> Decisions:
    items = [DecisionItem(when=d.when, what=d.what, sub=d.sub) for d in notion.decisions]
    return Decisions(title="What needs a decision this year", items=items)


def _build_glance(
    total_wealth: TotalWealth,
    liquidity: Liquidity,
    risks: Risks,
    base: DeckData,
) -> list[GlanceItem]:
    liquid_tier = next((t for t in liquidity.tiers if t.label == "Liquid"), None)
    liquid_pct = f"{liquid_tier.pct}%" if liquid_tier else "—"

    top_watch = risks.items[0] if risks.items else None
    watch_value = top_watch.name if top_watch else base.glance[3].value
    watch_note = top_watch.description if top_watch else base.glance[3].note

    return [
        GlanceItem(
            label="Total Wealth",
            value=total_wealth.value,
            note=f"{total_wealth.ytdPct} so far this year",
            size="lg",
        ),
        GlanceItem(label="Trajectory", value=base.glance[1].value, note=base.glance[1].note, size="lg"),
        GlanceItem(label="Readily Liquid", value=liquid_pct, note="Available within days", size="lg"),
        GlanceItem(label="Top Watch Item", value=watch_value, note=watch_note, size="sm"),
    ]


def build_deck_data(
    base: DeckData,
    wealth: WealthHistoryResult,
    assets: AssetsResult,
    notion: NotionReportResult,
) -> DeckData:
    """Overlay pipeline results onto a base DeckData.

    Fields not covered by any pipeline (office, report, closing, performance)
    are carried over from ``base`` unchanged.
    """
    current_total_m = sum(a.current_value_m for a in assets.assets)

    total_wealth = _build_total_wealth(wealth, current_total_m)
    growth = _build_growth(wealth, current_total_m)
    allocation = _build_allocation(assets)
    allocation_vs_target = _build_allocation_vs_target(assets, wealth)
    liquidity = _build_liquidity(assets)
    risks = _build_risks(notion)
    updates = _build_updates(notion)
    decisions = _build_decisions(notion)
    glance = _build_glance(total_wealth, liquidity, risks, base)

    return DeckData(
        office=base.office,
        report=base.report,
        glance=glance,
        totalWealth=total_wealth,
        growth=growth,
        allocation=allocation,
        allocationVsTarget=allocation_vs_target,
        liquidity=liquidity,
        performance=base.performance,
        risks=risks,
        updates=updates,
        decisions=decisions,
        closing=base.closing,
    )
