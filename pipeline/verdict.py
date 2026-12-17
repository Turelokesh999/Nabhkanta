"""The verdict rule of plan.md, section 2, and nothing else."""
NAMES = {"records": "Records", "physics": "Physics", "land": "Land", "activity": "Activity", "height": "Height"}


def _and(checks):
    names = [NAMES[c] for c in checks]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def decide(results):
    """Check results by id -> (verdict, reason in one sentence, ids of the checks that decided)."""
    against = [c for c in NAMES if results[c] == "inconsistent"]
    for_it = [c for c in ("land", "height") if results[c] == "consistent"]

    deciding = [c for c in against if c in ("records", "physics", "height") or {"land", "activity"} <= set(against)]
    if deciding:
        return "inconsistent", f"The figures do not fit together: see {_and(deciding)}.", deciding
    if against:  # land or activity on its own
        return "cannot_tell", f"{_and(against)} does not support the claim, but that check alone is not enough to decide.", []
    if for_it:
        return "consistent", f"No check disagrees, and {_and(for_it)} {'supports' if len(for_it) == 1 else 'support'} the claim.", for_it

    unclear = [c for c in ("records", "physics") if results[c] == "cannot_tell"]
    verb = "has" if len(unclear) == 1 else "have"
    start = f"{_and(unclear)} {verb} missing or unclear figures, and" if unclear else "Nothing here disagrees, but"
    if results["land"] == results["height"] == "not_run":
        return "cannot_tell", f"{start} no satellite check could confirm the claim.", []
    return "cannot_tell", f"{start} the satellite checks are not clear enough to confirm the claim.", []
