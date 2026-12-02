# engine/aggregate.py

from collections import defaultdict
from datetime import datetime


def aggregate_daily(events):
    """
    Aggregate raw events into daily revenue.

    events: list of dicts
      [
        {
          "event_time": "2024-01-01T10:15:00",
          "amount": 400
        },
        ...
      ]

    returns:
      {
        "2024-01-01": 1000,
        "2024-01-02": 500
      }
    """

    daily_revenue = defaultdict(int)

    for event in events:
        event_time = datetime.fromisoformat(event["event_time"])
        date_key = event_time.date().isoformat()
        daily_revenue[date_key] += event["amount"]

    return dict(daily_revenue)
