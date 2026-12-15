"""Review candidate modifiers before entering verified inputs in the calculator."""


def review_grants(edition, grants):
    """Return applicable entries and unresolved questions. Never infer stacking."""
    if str(edition) not in {"2014", "2024"}:
        raise ValueError("Confirm the rules edition.")
    seen = set()
    applicable, questions = [], {}
    for grant in grants:
        key = grant["id"]
        if not key or key in seen:
            raise ValueError("Give each grant a unique identity and count it once.")
        seen.add(key)
        if grant.get("third_party") and grant.get("permission") is not True:
            questions[key] = "Ask permission before consulting this rulebook."
        elif str(grant.get("edition")) != str(edition):
            questions[key] = "Verify compatibility with the campaign edition."
        elif (not grant.get("source") or grant.get("evidence") not in
              {"original", "approved text", "DM ruling"}):
            questions[key] = "Check approved rules and publisher sources or request a ruling."
        elif grant.get("confirmed") is not True:
            questions[key] = "Confirm the selection."
        elif grant.get("included") is True:
            continue
        elif grant.get("included") is not False or not grant.get("stacking_basis"):
            questions[key] = "Check existing totals and the rule or ruling for combining these effects."
        elif type(grant.get("active")) is not bool:
            questions[key] = "Confirm when this effect applies."
        elif grant["active"] is True:
            applicable.append(grant)
    return applicable, questions
