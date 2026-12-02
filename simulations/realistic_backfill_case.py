# simulations/realistic_backfill_case.py

import csv

from engine.aggregate import aggregate_daily
from engine.diff import compute_diff
from engine.decision import decide


EVENTS_FILE = "data/events.csv"


def load_events(path):
    events = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            events.append(
                {
                    "order_id": row["order_id"],
                    "event_time": row["event_time"],
                    "amount": int(row["amount"]),
                }
            )
    return events


def run_simulation():
    print("=== Realistic Backfill Simulation (Event-Level) ===\n")

    # Step 1: Load raw events
    all_events = load_events(EVENTS_FILE)

    # First publish only sees the first 3 events
    initial_events = all_events[:3]
    late_event = all_events[3:]

    # Step 2: First publish (production truth)
    published_daily_revenue = aggregate_daily(initial_events)

    print("Initial published history:")
    for k, v in published_daily_revenue.items():
        print(f"  {k}: {v}")
    print()

    # Step 3: Late data arrives AFTER publish
    print("Late-arriving events detected:")
    for e in late_event:
        print(
            f"  order_id={e['order_id']} "
            f"time={e['event_time']} "
            f"amount={e['amount']}"
        )
    print()

    # Step 4: Sandbox recomputation with all events
    recomputed_daily_revenue = aggregate_daily(
        initial_events + late_event
    )

    print("Sandbox recomputed results:")
    for k, v in recomputed_daily_revenue.items():
        print(f"  {k}: {v}")
    print()

    # Step 5: Historical diff
    diffs = compute_diff(
        published=published_daily_revenue,
        recomputed=recomputed_daily_revenue,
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

    # Step 6: Optional explicit override
    override = {
        "enabled": True,
        "reason": "Finance approved correction for late settlement events",
        "approved_by": "data_owner@company.com"
    }

    # Step 7: Decision
    decision = decide(diffs, override=override)

    print("Decision:")
    print(f"  {decision['decision']}")
    print(f"  Reason: {decision['reason']}")
    print()

    if decision["decision"] == "BLOCK":
        print("❌ Pipeline blocked to protect historical correctness.")
    else:
        print("✅ Pipeline allowed to proceed with explicit override.")


if __name__ == "__main__":
    run_simulation()

