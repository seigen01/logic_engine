import math
from models import SKUState, ReplenishmentDecision


def calculate_replenishment(item: SKUState) -> ReplenishmentDecision:
    # 1. Calculate target stock to cover lead-time demand + safety buffer
    lead_time_demand = math.ceil(item.avg_daily_sales * item.lead_time_days)
    target_stock = lead_time_demand + item.safety_stock

    # 2. Evaluate total inventory position (floor + backroom + in-transit)
    inventory_position = (
        item.sales_floor_qty + item.backroom_qty + item.in_transit_qty
    )
    raw_units_needed = max(0, target_stock - inventory_position)

    # 3. Round up to full case packs
    proposed_cases = math.ceil(raw_units_needed / item.case_pack_size)
    proposed_units = proposed_cases * item.case_pack_size

    # 4. Enforce backroom bin-capacity guard
    available_backroom_space = max(
        0, item.backroom_max_capacity - item.backroom_qty
    )
    max_cases_that_fit = available_backroom_space // item.case_pack_size

    approved_cases = min(proposed_cases, max_cases_that_fit)
    approved_units = approved_cases * item.case_pack_size
    blocked_cases = proposed_cases - approved_cases

    # 5. Calculate dollar savings from blocked over-orders
    blocked_units = blocked_cases * item.case_pack_size
    money_saved = round(blocked_units * item.unit_cost, 2)

    # 6. Assign visual backroom status cue
    utilization = (
        item.backroom_qty / item.backroom_max_capacity
        if item.backroom_max_capacity > 0
        else 1.0
    )
    if utilization >= 0.95 or (proposed_units > 0 and approved_units == 0):
        bin_status = "RED_MAXED"
    elif utilization >= 0.75:
        bin_status = "YELLOW"
    else:
        bin_status = "GREEN"

    return ReplenishmentDecision(
        sku=item.sku,
        name=item.name,
        inventory_position=inventory_position,
        target_stock=target_stock,
        proposed_cases=proposed_cases,
        approved_cases=approved_cases,
        approved_units=approved_units,
        blocked_cases=blocked_cases,
        bin_status=bin_status,
        money_saved=money_saved,
    )