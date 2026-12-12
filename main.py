from sample_data import get_sample_skus
from engine import calculate_replenishment


def run_demo() -> None:
    print(
        f"{'SKU':<13} | {'ITEM NAME':<32} | {'POS/TGT':<9} | "
        f"{'PROP':<4} | {'APPR':<4} | {'BLKD':<4} | {'SAVED':<9} | {'BIN STATUS'}"
    )
    print("-" * 105)

    total_saved = 0.0
    for item in get_sample_skus():
        decision = calculate_replenishment(item)
        total_saved += decision.money_saved
        pos_tgt = f"{decision.inventory_position}/{decision.target_stock}"
        print(
            f"{decision.sku:<13} | {decision.name:<32} | {pos_tgt:<9} | "
            f"{decision.proposed_cases:<4} | {decision.approved_cases:<4} | "
            f"{decision.blocked_cases:<4} | ${decision.money_saved:<8.2f} | "
            f"{decision.bin_status}"
        )

    print("-" * 105)
    print(f"Total Over-Order Cost Prevented: ${total_saved:.2f}")


if __name__ == "__main__":
    run_demo()