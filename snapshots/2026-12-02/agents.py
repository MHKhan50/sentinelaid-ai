import json, requests
from datetime import datetime, timezone
from evidence import assess_source_metadata
SYSTEM = """Cautious humanitarian research assistant. Use only supplied text. Never invent facts,
dates, numbers, sources or citations. Mark uncertainty. Do not expose personal data or precise
sensitive locations. No military, targeting or tactical advice. Human review is required."""
def ask(prompt, base_url, model):
    r=requests.post(base_url.rstrip("/")+"/api/chat",json={"model":model,"stream":False,"format":"json",
      "messages":[{"role":"system","content":SYSTEM},{"role":"user","content":prompt}],
      "options":{"temperature":0.1}},timeout=240)
    r.raise_for_status()
    raw=r.json()["message"]["content"]
    try: return json.loads(raw)
    except json.JSONDecodeError: return {"raw_output":raw,"parse_warning":"Invalid JSON"}
def run_pipeline(source, base_url, model, metadata=None):
    results={"source_metadata_completeness":assess_source_metadata(**(metadata or {}))}
    tasks={"claim_extraction":"Extract claims with attribution, stated date and confidence (low/medium/high/unknown). Return JSON.",
      "humanitarian_needs":"Identify reported food, water, healthcare, shelter, sanitation and access needs; do not invent quantities. Return JSON.",
      "civilian_protection":"Identify civilian humanitarian concerns only, with evidence and uncertainty. Return JSON.",
      "evidence_review":"Flag missing attribution, dates, contradictions and corroboration gaps. Return JSON.",
      "situation_report":"Draft neutral summary, reported needs, concerns, evidence gaps and human-review notes. Return JSON."}
    for name,task in tasks.items():
        results[name]=ask(f"Task: {task}\nSource:\n{source}\nPrior notes:\n{json.dumps(results)}",base_url,model)
    return {"project":"SentinelAid AI","generated_at_utc":datetime.now(timezone.utc).isoformat(),
            "status":"preliminary_unverified_analysis","agents":results,
            "notice":"Not independently verified. Humanitarian expert review required."}
