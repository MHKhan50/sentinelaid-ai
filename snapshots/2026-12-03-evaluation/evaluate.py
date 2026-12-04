import argparse, json
from pathlib import Path
from sentinelaid_eval.metrics import evaluate_rows

def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{path}:{line_no}: invalid JSON: {exc}") from exc
    return rows

def main():
    p = argparse.ArgumentParser(description="Evaluate SentinelAid predictions against human labels")
    p.add_argument("--gold", required=True)
    p.add_argument("--predictions", required=True)
    p.add_argument("--out", required=True)
    args = p.parse_args()
    gold, pred = load_jsonl(args.gold), load_jsonl(args.predictions)
    report = evaluate_rows(gold, pred)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report["overall"], indent=2))
    print(f"Report written to {out}")

if __name__ == "__main__":
    main()
