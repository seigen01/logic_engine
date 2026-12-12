# logic_engine — Retail Inventory Replenishment Engine

A lightweight, dependency-free Python decision engine that calculates store replenishment orders while enforcing physical backroom bin-capacity limits to prevent freight overflow and damaged stock.

## Operational Problem Solved
Standard reorder formulas (`target_stock - inventory_position`) generate purchase orders based on sales velocity alone. When a backroom freezer or storage bin is already near capacity, incoming freight sits unworked in aisles or leads to shrink. `logic_engine` introduces physical storage guardrails directly into the replenishment calculation:

* **Lead-Time & Safety Stock Coverage:** Projects expected demand across supplier delivery windows plus a buffer cushion.
* **Case-Pack Rounding:** Rounds net unit shortages up to whole supplier case multiples.
* **Backroom Bin-Capacity Guard:** Caps approved cases to the remaining physical space in the backroom bin (`available_space // case_pack_size`).
* **Overflow Cost Tracking (`money_saved`):** Quantifies the exact dollar value of excess freight blocked before purchase.
* **Bin Health Status:** Flags SKU storage utilization into `GREEN` (< 75%), `YELLOW` (75%–94%), and `RED_MAXED` (>= 95% or blocked order) tiers.

## Decision Pipeline

```text
[SKUState Input]
       │
       ▼
1. Target Stock        = ceil(avg_daily_sales * lead_time_days) + safety_stock
       │
       ▼
2. Inventory Position  = sales_floor_qty + backroom_qty + in_transit_qty
       │
       ▼
3. Proposed Cases      = ceil(max(0, Target Stock - Inventory Position) / case_pack_size)
       │
       ▼
4. Bin-Capacity Guard  = min(Proposed Cases, (backroom_max_capacity - backroom_qty) // case_pack_size)
       │
       ├──► Approved Cases & Units
       ├──► Blocked Cases & Dollar Cost Prevented (money_saved)
       └──► Bin Status Tier (GREEN / YELLOW / RED_MAXED)
```

## Project Structure

```text
logic_engine/
├── doc/
│   ├── Demo_ex1.png   # Baseline well-stocked floor CLI output
│   ├── Demo_ex2.png   # Active replenishment & overflow protection CLI output
│   └── test_1.png     # Passing pytest unit test suite output
├── models.py          # SKUState input and ReplenishmentDecision output dataclasses
├── engine.py          # Core replenishment math and backroom overflow guard
├── sample_data.py     # Grocery and frozen test SKUs across GREEN, YELLOW, and RED_MAXED states
├── main.py            # CLI table runner displaying order decisions and cost prevented
├── test_engine.py     # Pytest unit suite covering edge cases and capacity lockouts
└── README.md          # Project documentation
```

## Quickstart

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install pytest for the test suite
pip install pytest

# 3. Run the CLI demo
python3 main.py

# 4. Run unit tests
pytest -v
```

## Verification & Demo Output

### Baseline Run (Well-Stocked Floor)
![Baseline CLI Output](doc/Demo_ex1.png)

### Active Replenishment & Overflow Protection (`$251.40` Saved)
![Active Replenishment CLI Output](doc/Demo_ex2.png)

### Unit Test Suite (`pytest -v`)
![Pytest Output](doc/test_1.png)