# engine/diff.py

def compute_diff(published, recomputed):
    """
    published and recomputed are dicts like:
    {
      "2024-01-01": 1000,
      "2024-01-02": 500
    }
    """

    diffs = {}

    for date, new_value in recomputed.items():
        old_value = published.get(date)

        if old_value is None:
            continue  # new date, no history yet

        if old_value != new_value:
            diffs[date] = {
                "published": old_value,
                "recomputed": new_value,
                "diff": new_value - old_value
            }

    return diffs
