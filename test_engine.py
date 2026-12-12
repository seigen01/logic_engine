from models import SKUState
from engine import calculate_replenishment


def test_standard_replenishment_green_status():
    """Verify normal replenishment when backroom space is plentiful (< 75%)."""
    sku = SKUState(
        sku="DRY-STUF-06",
        name="Herb Stuffing Mix (6 oz)",
        sales_floor_qty=12,
        backroom_qty=24,
        backroom_max_capacity=96,
        in_transit_qty=12,
        avg_daily_sales=15.0,
        lead_time_days=2,
        unit_cost=1.98,
        safety_stock=12,
        case_pack_size=12,
    )
    # Target: (15 * 2) + 12 = 42 | Position: 12 + 24 + 12 = 48 -> 0 needed
    decision = calculate_replenishment(sku)

    assert decision.target_stock == 42
    assert decision.inventory_position == 48
    assert decision.proposed_cases == 0
    assert decision.approved_cases == 0
    assert decision.approved_units == 0
    assert decision.blocked_cases == 0
    assert decision.money_saved == 0.0
    assert decision.bin_status == "GREEN"


def test_case_pack_rounding_up():
    """Verify raw unit deficits round up to the next full case pack."""
    sku = SKUState(
        sku="CAN-CORN-15",
        name="Canned Whole Kernel Corn (15 oz)",
        sales_floor_qty=10,
        backroom_qty=12,
        backroom_max_capacity=120,
        in_transit_qty=0,
        avg_daily_sales=10.0,
        lead_time_days=2,
        unit_cost=0.88,
        safety_stock=12,
        case_pack_size=12,
    )
    # Target: (10 * 2) + 12 = 32 | Position: 22 | Raw needed: 10 -> 1 case (12 units)
    decision = calculate_replenishment(sku)

    assert decision.target_stock == 32
    assert decision.inventory_position == 22
    assert decision.proposed_cases == 1
    assert decision.approved_cases == 1
    assert decision.approved_units == 12
    assert decision.blocked_cases == 0
    assert decision.money_saved == 0.0
    assert decision.bin_status == "GREEN"


def test_partial_bin_capacity_cap_and_yellow_status():
    """Verify orders are capped when backroom space fits some, but not all, proposed cases."""
    sku = SKUState(
        sku="CAN-YAMS-29",
        name="Canned Candied Yams (29 oz)",
        sales_floor_qty=8,
        backroom_qty=60,
        backroom_max_capacity=72,
        in_transit_qty=0,
        avg_daily_sales=12.0,
        lead_time_days=3,
        unit_cost=2.45,
        safety_stock=12,
        case_pack_size=12,
    )
    # Target: (12 * 3) + 12 = 48 | Position: 68 -> 0 needed, backroom 60/72 = 83.3% (YELLOW)
    decision = calculate_replenishment(sku)

    assert decision.bin_status == "YELLOW"
    assert decision.approved_cases == 0
    assert decision.money_saved == 0.0

    # Now drop backroom stock to 54/72 (75.0%) with high floor demand so 3 cases are proposed, 1 fits
    constrained_sku = SKUState(
        sku="CAN-YAMS-29",
        name="Canned Candied Yams (29 oz)",
        sales_floor_qty=2,
        backroom_qty=54,
        backroom_max_capacity=72,
        in_transit_qty=0,
        avg_daily_sales=20.0,
        lead_time_days=3,
        unit_cost=2.45,
        safety_stock=20,
        case_pack_size=12,
    )
    # Target: 80 | Position: 56 | Raw needed: 24 (2 cases) | Space left: 18 units (1 case)
    constrained_decision = calculate_replenishment(constrained_sku)

    assert constrained_decision.proposed_cases == 2
    assert constrained_decision.approved_cases == 1
    assert constrained_decision.approved_units == 12
    assert constrained_decision.blocked_cases == 1
    assert constrained_decision.money_saved == 29.40  # 1 blocked case * 12 units * $2.45
    assert constrained_decision.bin_status == "YELLOW"


def test_red_maxed_blocks_all_cases_and_calculates_savings():
    """Verify maxed-out backroom bins block 100% of proposed cases and record exact savings."""
    sku = SKUState(
        sku="FRZ-TRKY-16",
        name="Frozen Whole Turkey (16 lb)",
        sales_floor_qty=6,
        backroom_qty=38,
        backroom_max_capacity=40,
        in_transit_qty=0,
        avg_daily_sales=10.0,
        lead_time_days=2,
        unit_cost=18.50,
        safety_stock=8,
        case_pack_size=4,
    )
    # Target: (10 * 2) + 8 = 28 | Position: 44 -> 0 proposed, 38/40 = 95% -> RED_MAXED
    decision = calculate_replenishment(sku)
    assert decision.bin_status == "RED_MAXED"

    # High demand with maxed bin: 28 needed (7 cases), 0 fit in 2 units of space
    overflow_sku = SKUState(
        sku="FRZ-TRKY-16",
        name="Frozen Whole Turkey (16 lb)",
        sales_floor_qty=0,
        backroom_qty=38,
        backroom_max_capacity=40,
        in_transit_qty=0,
        avg_daily_sales=20.0,
        lead_time_days=3,
        unit_cost=18.50,
        safety_stock=6,
        case_pack_size=4,
    )
    # Target: 66 | Position: 38 | Raw needed: 28 (7 cases) | Available space: 2 units (0 cases)
    overflow_decision = calculate_replenishment(overflow_sku)

    assert overflow_decision.proposed_cases == 7
    assert overflow_decision.approved_cases == 0
    assert overflow_decision.approved_units == 0
    assert overflow_decision.blocked_cases == 7
    assert overflow_decision.money_saved == 518.00  # 7 cases * 4 units * $18.50
    assert overflow_decision.bin_status == "RED_MAXED"