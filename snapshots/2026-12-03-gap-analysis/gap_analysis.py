"""Aggregate humanitarian service-gap calculations; decision support only."""

def analyze_gaps(rows):
    results = []
    for row in rows:
        category = str(row.get("category", "")).strip()
        if not category:
            raise ValueError("Each row needs a service category.")
        need = row.get("people_in_need")
        reached = row.get("people_reached")
        if isinstance(need, bool) or isinstance(reached, bool):
            raise ValueError("Counts must be whole numbers.")
        if not isinstance(need, int) or not isinstance(reached, int):
            raise ValueError("Counts must be whole numbers.")
        if need < 0 or reached < 0:
            raise ValueError("Counts cannot be negative.")
        if reached > need:
            raise ValueError("People reached cannot exceed people in need.")
        gap = need - reached
        results.append({
            "category": category,
            "people_in_need": need,
            "people_reached": reached,
            "estimated_gap": gap,
            "gap_percent": round((gap / need) * 100, 1) if need else 0.0,
            "assumption": "Need and reached figures use comparable populations and reporting periods.",
        })
    return sorted(results, key=lambda item: item["estimated_gap"], reverse=True)
