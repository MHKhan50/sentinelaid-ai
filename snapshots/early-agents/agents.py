import requests
from datetime import datetime, timezone

AGENTS = [
    ("1. News Intelligence Agent",
     "Extract the main reported humanitarian events and preserve attribution. Separate direct statements from interpretation."),
    ("2. Humanitarian Needs Agent",
     "Identify reported needs related to food, safe water, healthcare, shelter, sanitation, and access. Do not invent quantities."),
    ("3. Civilian Risk Screening Agent",
     "Screen only for civilian humanitarian concerns. Use qualitative labels LOW/MODERATE/HIGH/UNKNOWN with a brief evidence-based rationale. Do not assess military advantage or recommend force."),
    ("4. Evidence Verification Agent",
     "Compare claims within the supplied text. Flag contradictions, missing dates, missing sources, and claims needing independent corroboration. Never claim external verification."),
    ("5. Humanitarian Report Agent",
     "Produce a concise, neutral situation report with executive summary, reported needs, civilian-protection concerns, evidence gaps, and safe next steps for humanitarian responders.")
]

SYSTEM = """You are a cautious humanitarian research assistant. Use only the supplied material.
Never fabricate facts, casualty counts, locations, source names, dates, or citations.
Mark uncertainty explicitly. Do not identify civilians or reveal precise sensitive locations.
Do not provide targeting, tactical, weapons, or military operational advice.
Outputs are preliminary analysis requiring qualified human review."""

def ask_ollama(prompt, base_url, model):
    response = requests.post(
        base_url.rstrip("/") + "/api/chat",
        json={"model": model, "stream": False, "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": prompt}
        ], "options": {"temperature": 0.2}},
        timeout=240
    )
    response.raise_for_status()
    return response.json()["message"]["content"]

def run_pipeline(source_text, base_url, model):
    outputs = []
    context = source_text
    for title, instruction in AGENTS:
        prompt = f"""Task: {instruction}

Source material:
{source_text}

Prior analysis (if any):
{chr(10).join(outputs) if outputs else "None"}

Return concise structured findings. Label unsupported details as unknown."""
        result = ask_ollama(prompt, base_url, model)
        outputs.append(f"## {title}\n\n{result}")
    header = (
        "# SentinelAid AI — Preliminary Humanitarian Situation Report\n\n"
        f"Generated: {datetime.now(timezone.utc).isoformat()}\n\n"
        "> **Research prototype.** This report is model-generated, not independently verified. "
        "A qualified human must review it before any decision or publication.\n\n"
    )
    return header + "\n\n".join(outputs)
