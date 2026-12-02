# Re-thinking Incremental Backfills in Analytical Systems 
## Overview

This project explores a common but under-discussed failure mode in analytical data systems:
silent historical corruption caused by incremental backfills and late-arriving data.

Most data pipelines are designed to answer the question:

“Is the pipeline running successfully?”

This project instead focuses on a more critical question:

“Is published history being silently rewritten?”

## The Core Problem

Incremental models are widely used to optimize analytical pipelines.
However, when combined with late-arriving data or backfills, they introduce a fundamental risk:

Previously published historical metrics can change without explicit intent or visibility.

This creates a dangerous situation where:
- Dashboards change retrospectively
- Metrics disagree over time
- Trust erodes, without a clear failure signal

The pipeline reports success, while correctness degrades.

## Traditional Incremental Approach (X)

A simplified but representative incremental pattern:
```sql
SELECT
  DATE(event_time) AS date,
  SUM(amount) AS total_revenue
FROM order_events
WHERE event_time >= (SELECT max(date) FROM daily_revenue)
GROUP BY 1
```

### Assumptions Behind This Pattern
- New data only affects “new” dates
- Late-arriving data is rare or negligible
- Recomputing overlapping windows is safe

### Why This Breaks
When late data arrives for an already published date:

- The incremental query recomputes that date
- The result overwrites the previously published value
- No explicit signal indicates that history changed
- The system remains green, but historical truth has shifted.

## Reframing the Problem
This project treats published historical data as immutable by default.

Key insight:

Changing history is not a technical decision — it is an explicit operational decision.

Therefore, systems should:
- Detect historical changes
- Block silent rewrites
- Force conscious overrides

## The Alternative Approach (Y)
Instead of allowing incremental logic to write directly to production tables, this project introduces a sandbox-first backfill workflow.

```txt
High-Level Flow
Raw Events
   ↓
Sandbox Re-computation
   ↓
Historical Diff
   ↓
Decision (Allow / Block)
```

No historical data is modified without passing through this flow.

## Publish-Once Rule
Once a metric for a given date is published, it is treated as immutable.

Example invariant:
```yml
invariant:
  name: daily_revenue_immutable
  rule: published_daily_revenue_must_not_change
```

This invariant is enforced before any write to production tables.

## Historical Diff as a First-Class Signal
Instead of relying on tests or alerts, the system computes an explicit diff between:
- Previously published values
- Newly recomputed values

Example outcome:
```yml
date: 2024-01-01
published: 1000
recomputed: 1200
diff: +200
```

This diff is not an error by itself.
It is a decision point.

## Decision Logic

A minimal but intentional rule:
```py
if diff != 0 and date_is_published:
    block()
```

The pipeline fails loudly and intentionally when history is about to change.

## Why Blocking Is the Correct Default
Silent historical changes are more dangerous than visible failures.

Blocking forces teams to answer:
- Is the previous data wrong?
- Is the new data incomplete?
- Do we want to revise history?

Only after an explicit override can history be updated, with full awareness and auditability.

## What This Project Is (and Is Not)
### This project is:
- A focused exploration of historical correctness
- A demonstration of invariant-driven data engineering
- A critique of naive incremental backfills

### This project is not:
- A complete production framework
- A performance optimization exercise
- A tool showcase

## Repository Structure
```txt
incremental-backfill-rethink/
├── data/
│   └── events.csv
├── models/
│   ├── incremental.sql
│   └── sandbox_full.sql
├── invariants/
│   └── historical.yml
├── engine/
│   ├── diff.py
│   └── decision.py
├── simulations/
│   └── late_data_case.py
└── README.md
```

Each component exists to make historical correctness explicit, not implicit.

## Key Takeaway
Incremental backfills should not be allowed to silently rewrite published history.

This project demonstrates how a small number of explicit rules can significantly increase trust and correctness in analytical systems.

## Status
This repository intentionally prioritizes conceptual clarity over scale.
The patterns shown here are designed to be adapted, not copied verbatim.

## How to Run
This project is intentionally lightweight and does not require any third-party
dependencies beyond Python.

Create and activate a virtual environment (example using conda):

```bash
conda create -n backfill-prototype python=3.10
conda activate backfill-prototype
```

Run the realistic backfill simulation from the repository root:
```bash
python -m simulations.realistic_backfill_case
```

Expected behavior:
- Late-arriving data triggers a historical diff
- The pipeline blocks by default

An explicit override allows intentional historical correction

Alternatively, if you have make installed:
```bash
make run
```

## Override & Historical Corrections
This project treats published historical data as immutable by default.

When late-arriving data causes previously published metrics to change,
the pipeline fails intentionally to prevent silent historical corruption.

However, real-world systems sometimes require historical corrections.
To support this safely, the pipeline allows explicit overrides.

An override must include:
- An explicit enable flag
- A human-readable reason
- An approver identity

Example override:
```python
override = {
    "enabled": True,
    "reason": "Finance approved correction for late settlement events",
    "approved_by": "data_owner@company.com"
}
```

Without an explicit override, historical changes are blocked.
With a valid override, changes are allowed transparently and intentionally.

## Design Trade-offs
This project makes several intentional design decisions:

- Historical immutability by default
Silent historical rewrites are more dangerous than visible failures.

- Blocking over silent success
A failed pipeline is preferable to quietly publishing incorrect history.

- Separation of concerns
Aggregation, diff detection, and decision logic are intentionally decoupled.

- Correctness over performance
This prototype prioritizes historical correctness rather than scale or speed.

These trade-offs highlight a commonly overlooked failure mode
in analytical data systems: silent corruption caused by incremental backfills.