# simulations/late_data_case.py

from engine.diff import compute_diff
from engine.decision import decide


def run_simulation():
    print("=== Late-Arriving Data Simulation ===\n")

    # Step 1: Published historical data (production truth)
    published_daily_revenue = {
        "2024-01-01": 1000,
        "2024-01-02": 500
    }

    print("Published history:")
    for k, v in published_daily_revenue.items():
        print(f"  {k}: {v}")
    print()

    # Step 2: Sandbox recomputation after late data arrives
    # Late event adds +200 to 2024-01-01
    recomputed_daily_revenue = {
        "2024-01-01": 1200,  # changed!
        "2024-01-02": 500
    }

    print("Recomputed (sandbox) results:")
    for k, v in recomputed_daily_revenue.items():
        print(f"  {k}: {v}")
    print()

    # Step 3: Compute historical diff
    diffs = compute_diff(
        published=published_daily_revenue,
        recomputed=recomputed_daily_revenue
    )

    print("Historical diff detected:")
    if not diffs:
        print("  No differences found.")
    else:
        for date, info in diffs.items():
            print(
                f"  {date}: "
                f"published={info['published']}, "
                f"recomputed={info['recomputed']}, "
                f"diff={info['diff']}"
            )
    print()

    # Step 4: Decision
    decision = decide(diffs)

    print("Decision:")
    print(f"  {decision['decision']}")
    print(f"  Reason: {decision['reason']}")
    print()

    if decision["decision"] == "BLOCK":
        print("❌ Pipeline blocked to protect historical correctness.")
    else:
        print("✅ Pipeline allowed to proceed.")


if __name__ == "__main__":
    run_simulation()
