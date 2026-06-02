from pydantic import BaseModel


class Office(BaseModel):
    name: str
    shortName: str
    contact: str
    confidentiality: str


class Report(BaseModel):
    kicker: str
    titleLine1: str
    titleLine2: str
    subtitle: str
    slideCount: int


class GlanceItem(BaseModel):
    label: str
    value: str
    note: str
    size: str


class TotalWealth(BaseModel):
    value: str
    narrative: str
    ytdPct: str
    fiveYearAnnualizedPct: str


class GrowthPoint(BaseModel):
    label: str
    value: float
    valueLabel: str
    highlight: bool = False


class GrowthAxis(BaseModel):
    min: float
    max: float


class Growth(BaseModel):
    title: str
    yAxis: GrowthAxis
    series: list[GrowthPoint]
    caption: str


class AllocationClass(BaseModel):
    name: str
    pct: int
    color: str


class Allocation(BaseModel):
    title: str
    centerNumber: str
    centerLabel: str
    classes: list[AllocationClass]


class AllocationVsTargetRow(BaseModel):
    name: str
    current: int
    target: int


class AllocationVsTarget(BaseModel):
    title: str
    barScaleMax: int
    rows: list[AllocationVsTargetRow]


class LiquidityTier(BaseModel):
    label: str
    pct: int
    color: str
    horizon: str
    description: str


class Liquidity(BaseModel):
    title: str
    tiers: list[LiquidityTier]


class PerformanceCell(BaseModel):
    label: str
    value: str
    note: str


class Performance(BaseModel):
    title: str
    planned: PerformanceCell
    actual: PerformanceCell
    objective: str


class RiskItem(BaseModel):
    rank: str
    name: str
    description: str
    level: str
    severity: int


class Risks(BaseModel):
    title: str
    items: list[RiskItem]


class UpdateItem(BaseModel):
    n: str
    heading: str
    detail: str


class Updates(BaseModel):
    title: str
    items: list[UpdateItem]


class DecisionItem(BaseModel):
    when: str
    what: str
    sub: str


class Decisions(BaseModel):
    title: str
    items: list[DecisionItem]


class Closing(BaseModel):
    kicker: str
    headlineLine1: str
    headlineLine2: str
    line: str


class DeckData(BaseModel):
    office: Office
    report: Report
    glance: list[GlanceItem]
    totalWealth: TotalWealth
    growth: Growth
    allocation: Allocation
    allocationVsTarget: AllocationVsTarget
    liquidity: Liquidity
    performance: Performance
    risks: Risks
    updates: Updates
    decisions: Decisions
    closing: Closing
