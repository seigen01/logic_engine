from dataclasses import dataclass

@dataclass
class SKUState:
    sku: str
    name: str
    sales_floor_qty: int
    backroom_qty: int
    backroom_max_capacity: int
    in_transit_qty: int
    avg_daily_sales: float
    lead_time_days: int
    unit_cost: float
    safety_stock: int
    case_pack_size: int

@dataclass
class ReplenishmentDecision:
    sku: str
    name: str
    inventory_position: int
    target_stock: int
    proposed_cases: int
    approved_cases: int
    approved_units: int
    blocked_cases: int
    bin_status: str
    money_saved: float
