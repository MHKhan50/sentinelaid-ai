from collections import defaultdict

VALID = {"present", "absent"}

def _counts(rows):
    tp = sum(r["gold"] == "present" and r["predicted"] == "present" for r in rows)
    tn = sum(r["gold"] == "absent" and r["predicted"] == "absent" for r in rows)
    fp = sum(r["gold"] == "absent" and r["predicted"] == "present" for r in rows)
    fn = sum(r["gold"] == "present" and r["predicted"] == "absent" for r in rows)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    accuracy = (tp + tn) / len(rows) if rows else 0.0
    return {"n": len(rows), "tp": tp, "tn": tn, "fp": fp, "fn": fn,
            "precision": round(precision, 4), "recall": round(recall, 4),
            "f1": round(f1, 4), "accuracy": round(accuracy, 4)}

def evaluate_rows(gold_rows, prediction_rows):
    gold = {r["id"]: r for r in gold_rows}
    pred = {r["id"]: r for r in prediction_rows}
    if len(gold) != len(gold_rows) or len(pred) != len(prediction_rows):
        raise ValueError("Duplicate record id found")
    if set(gold) != set(pred):
        raise ValueError("Gold and prediction IDs must match exactly")
    joined = []
    for rid in sorted(gold):
        g, p = gold[rid], pred[rid]
        if g.get("category") != p.get("category"):
            raise ValueError(f"Category mismatch for id {rid}")
        if g.get("gold") not in VALID or p.get("predicted") not in VALID:
            raise ValueError(f"Invalid label for id {rid}; use {sorted(VALID)}")
        joined.append({"id": rid, "category": g["category"],
                       "gold": g["gold"], "predicted": p["predicted"]})
    groups = defaultdict(list)
    for row in joined:
        groups[row["category"]].append(row)
    return {"scope_note": "Metrics compare system labels with human annotations; they do not establish ground truth.",
            "overall": _counts(joined),
            "by_category": {k: _counts(v) for k, v in sorted(groups.items())},
            "record_count": len(joined)}
