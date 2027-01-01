# SentinelAid AI

[![CI](https://github.com/MHKhan50/sentinelaid-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/MHKhan50/sentinelaid-ai/actions/workflows/ci.yml)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25135042.svg)](https://doi.org/10.5281/zenodo.25135042)

**Local multi-agent humanitarian crisis intelligence and civilian-protection research assistant.**

SentinelAid organizes researcher-supplied public reports into claims, humanitarian needs, evidence gaps, contradictions, and a cautious situation brief. It is a research prototype, not an operational command system.

**Main finding (real data):** Needs, conflict and rainfall are local almost everywhere; displacement and market prices are not.

## Easy start (no terminal needed)

1. Download this repository (green **Code** button → **Download ZIP**) and unzip it, or clone it.
2. On a Mac, double-click **`start.command`** (the first time, right-click → Open, because it was downloaded).
   On Windows or Linux, run the same steps by hand: `pip install -r requirements.txt` then `streamlit run app.py`.
3. The page opens in your browser.

It uses a free local model through [Ollama](https://ollama.com): install it once and run `ollama pull mistral:7b && ollama pull qwen2.5:7b && ollama pull llama3.1:8b && ollama pull qwen2.5:3b && ollama pull llama3.2:3b`. Nothing leaves your computer.

## Real-data study: where is local humanitarian data missing?

`gaps_study/gaps_study.py` reads the HDX HAPI data-availability table (OCHA Centre for Humanitarian Data; run on
12 December 2026), which lists every admin area each indicator covers. For each country, coverage is the share of
its districts (the admin-2 units in its baseline-population table) that have district-level data for an indicator.
The main view uses the 17 countries with a humanitarian response that also have a district list; 24 countries have
humanitarian-needs data, but 7 (Afghanistan, Myanmar, Nigeria, Syria, Chad, Ukraine, Yemen) lack a district
population list in HAPI and are left out of the coverage shares. The raw table is not committed.

| Indicator | Median share of districts covered | Countries at 90% or more | Countries with no district data |
|---|---|---|---|
| conflict events | 100% | 13 | 3 |
| humanitarian needs | 100% | 13 | 4 |
| hazards rainfall | 98% | 13 | 2 |
| operational presence | 91% | 9 | 3 |
| food security | 82% | 8 | 5 |
| idps | 49% | 6 | 4 |
| food prices market monitor | 47% | 2 | 0 |

![Evidence gaps](gaps_study/results/evidence_gaps.png)

Findings:

1. **Needs, conflict and rainfall are local almost everywhere; displacement and market prices are not.** Half or
   more of the districts lack IDP or food-price data in the median response country.
2. **Gaps cluster by country.** The Central American responses (El Salvador, Guatemala, Honduras) have
   district-level needs figures but little else, so a brief there rests on one source.
3. **Some large responses publish needs only at province level** (Burkina Faso, DR Congo, Ethiopia, Colombia):
   a district ranking of needs is not possible from HAPI there.
4. A situation brief should state, district by district, which indicators it actually had, so that a missing
   alarm is not read as a calm district.

**Use it: the coverage paragraph for a brief.** `python -m sentinelaid.coverage SDN` writes, from the study's
table, which indicators a brief on that country has at district level, which only in some districts, and which not
at all, ending with the warning in finding 4. A country with no district list in HAPI gets a statement that
district coverage cannot be stated, never an empty "all clear".

Limits: coverage, not quality or recency (the table carries no reference dates); one snapshot; HAPI holds a subset
of what exists on HDX. Kaggle CPU notebook: `notebooks/evidence_gaps_cpu.ipynb`.

## Safety and scope
- No targeting, combat, troop movement, weapon, or tactical recommendations.
- No individual-level tracking or identification.
- Does not determine that a legal violation occurred.
- Uses only material pasted by the researcher; it does not independently verify events.
- Use public, non-sensitive sources only. Human review is mandatory.

## Requirements
- macOS, Python 3.10+
- Ollama installed and running
- Models: `qwen2.5:7b`, `llama3.1:8b`, `mistral:7b`, `qwen2.5:3b`, `llama3.2:3b`

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
ollama list
streamlit run app.py
```
Open the local URL printed by Streamlit (usually http://localhost:8501).

If Ollama is not running, start it in another terminal with `ollama serve`.

## Demo
Click **Load fictional demo**, then **Run assessment**. The included scenario is synthetic and does not describe a real conflict.

## Limitations

- **Real-data study:** Coverage, not quality or recency (the table carries no reference dates); one snapshot; HAPI holds a subset of what exists on HDX.

## Roadmap

Compare single-model summarization with the multi-agent pipeline. Evaluate claim extraction, evidence attribution, humanitarian-needs categorization, contradiction detection, unsupported-claim rate, expert-rated usefulness, latency, and local memory use. Publish the annotation protocol and report failure cases.

## Development

```bash
make install   # dependencies
make test      # unit tests
make lint      # ruff lint and format check
make run       # open the app at http://localhost:8501
make docker    # build and run the container
```

Every push runs lint and tests on Python 3.10 and 3.12 (GitHub Actions).

### Command line

```bash
pip install -e .
sentinelaid --help
```

`sentinelaid` is installed as a command; the page (`app.py` or `start.command`) works as before.

## One claims ledger with the other research tools

SentinelAid, ConflictLens and MENA verification can write to one shared file:

```bash
python -m sentinelaid.brief_cli reports.json --ledger shared.json
```

A claim that another tool has already recorded is joined rather than added again: the same place, and at least half
of the meaningful words in common. The joined entry keeps:
- every source, link and figure;
- which tools found it;
- the most cautious confidence. When the tools disagree, the entry is marked for a person to check.

The ledger counts a claim once across the three tools. It does not decide whether the claim is true.


## Use it as an MCP server

MCP (Model Context Protocol) is the open standard agents and AI apps use to find and call each other's tools.
`sentinelaid-mcp` (or `python -m sentinelaid.mcp_server`) starts sentinelaid as an MCP server over stdio, with no extra packages:
its commands become tools that MUAVİN, other agents, or any MCP client can call. Commands that serve, send, publish
or delete are not offered, so a person still takes those steps. A client configuration looks like:

```json
{"mcpServers": {"sentinelaid": {"command": "sentinelaid-mcp"}}}
```

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).

## Evidence brief from your own reports

For a researcher who has collected public reports (CSV or JSON with `source,date,url,text`), a code-only tool builds
a situation brief without any model:

```bash
python -m sentinelaid.brief_cli reports.csv --title "Flood situation brief" --docx --pdf --out out   # or a folder of PDF, HTML and text files
```

- every count (people displaced, cases, families) is pulled out with its sentence and source
- reports that copy another report's wording count as one source, so a figure repeated by five sites is not "five
  confirmations"
- figures are shown as ranges across sources, marked corroborated or single source
- a timeline from the dates named in the reports, and a check for old content re-shared as new
- a "Not known" list: sectors with no figures and figures resting on one source
- e-mail addresses and phone numbers are masked

It is for research and reporting only: it does not locate people or advise on operations.

### Privacy masking

Before anything is written to a brief, SentinelAid hides emails, phone numbers, exact coordinates (decimal and
degree-minute-second), military grid references, street addresses, and photo files and links. To hide civilians'
names too, pass `--names names.txt` (one per line). Ordinary counts and dates stay as they are.

### Urdu and Arabic briefs

`--lang ur` or `--lang ar` writes the brief's headings, labels and notes in Urdu or Arabic, plus a right-to-left
`brief.html` for reading or printing. Statements and events quoted from reports stay in their original words,
because a machine translation of evidence could change what a source said.

## Papers from MUAVİN's deep research

Run `muavin deepresearch "your question" --out folder`, then `python -m sentinelaid.brief_cli reports/ --research folder`. Related papers (title, year, venue, DOI)
are added as background reading, kept apart from the primary evidence; they never change a verdict or a figure.

### Reports in other languages

Figures for people killed, injured and displaced are also read from reports in Arabic, Persian, Urdu, Turkish,
Russian, Ukrainian and French: Arabic-Indic and Persian digits are converted, words for thousand and million are
applied, and the sentence is kept in its original words next to the figure so a reader of the language can check
it. Keyword lists (`sentinelaid/figures_ml.py`, `sentinelaid/lexicon.py`) are open to correction.

### IHL principles from ConflictLens

`--ihl` runs ConflictLens on the same reports (set `CONFLICTLENS_CMD`, e.g. `python -m conflict_lens.claims_cli`)
and adds which IHL principles the claims touch (distinction, proportionality, precaution, medical protection,
humanitarian access). These are research tags for the reader, never findings that a law was broken.
