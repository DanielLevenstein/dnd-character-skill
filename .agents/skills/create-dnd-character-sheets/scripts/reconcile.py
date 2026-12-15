"""Validate a transcribed change list before applying confirmed field replacements."""
from copy import deepcopy


def reconcile(current, authorities, changes, *, confirmed=False):
    """Return an audit and a copy. Never infer a level, increment or unknown mechanic."""
    if not all(authorities.get(role) for role in ("content", "format", "history")):
        raise ValueError("Identify content, format and history sources separately.")
    proposed = deepcopy(current)
    audit = []
    seen = set()
    for change in changes:
        key = change["field"]
        if key in seen or not all(change.get(k) for k in ("source", "location", "destination")):
            raise ValueError(f"Duplicate or unattributed change to {key}")
        seen.add(key)
        if change["old"] != current.get(key):
            raise ValueError(f"Reconcile the current value of {key} again.")
        status = change["status"]
        if status not in ("keep", "replace", "remove", "pending"):
            raise ValueError(f"Unresolved status for {key}")
        if status == "pending" and not change.get("question"):
            raise ValueError(f"Ask about {key} at its recorded location.")
        if status == "remove":
            proposed.pop(key, None)
        elif status == "replace":
            proposed[key] = change["new"]
        audit.append({**change, "proposed": proposed.get(key)})
    progression = {"level", "hp", "current_hp"}
    if "level" in seen and (not progression <= seen or any(
            row["status"] == "pending" for row in audit if row["field"] in progression)):
        raise ValueError("Confirm level, maximum HP and current HP together.")
    return audit, proposed if confirmed is True else None
