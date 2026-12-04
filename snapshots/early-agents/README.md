# SentinelAid AI
**Multi-Agent Humanitarian Crisis Intelligence & Civilian Protection System**

A research prototype for analysing *public, user-provided humanitarian reports* in conflict settings. It is designed for civilian-protection and humanitarian situational awareness—not targeting, combat, or operational military decision-making.

## Features
- Five transparent analysis stages: news intelligence, humanitarian needs, civilian-risk screening, evidence verification, and report synthesis.
- Local LLM inference through Ollama.
- Evidence-aware output: asks the model to distinguish reported facts, uncertainty, and unsupported claims.
- Export a Markdown situation report.
- Includes clearly labelled synthetic sample reports for a safe demo.

## Requirements
- macOS, Python 3.10+
- Ollama installed and running
- One installed model, e.g. `qwen2.5:7b`, `mistral:7b`, or `llama3.2:3b`

## Run
```bash
ollama serve
ollama pull qwen2.5:7b   # skip if already installed
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

## Research safeguards
- Do not enter personally identifying information about civilians, precise shelter locations, troop positions, or other sensitive operational details.
- Model outputs are hypotheses for trained human review, not verified facts.
- This prototype does not geolocate, identify individuals, predict attacks, or recommend military action.
- Preserve source URLs and timestamps; independently corroborate claims before publication.

## Suggested GitHub repository
`sentinelaid-ai`
