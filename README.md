# LinkedIn AI Studio

An independent AI-assisted writing workspace for creating, analyzing, refining and organizing professional LinkedIn drafts. Built with Python, Streamlit, Google Gemini, classical NLP and a pretrained Sentence Transformer. It does not publish posts automatically and is not affiliated with LinkedIn or Google.

## Features

| Workspace | Capabilities |
| --- | --- |
| Generate | Topic, industry, tone, audience, category, length, style, emoji, hashtag and call-to-action controls |
| Analyze | Tokenization, word frequency, stop-word filtering, VADER sentiment, Flesch Reading Ease, vocabulary diversity and rule-based checks |
| Refine | Rewrite, shorten, expand, correct grammar, generate three alternatives, edit and compare drafts |
| Compare | MiniLM embeddings, cosine similarity and numeric token changes |
| Library | SQLite storage, keyword search, filters, favorites, edits, deletion, original-source preservation and TXT/CSV/JSON exports |

## Architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit workspaces]
    UI --> P[Prompt builder / refinement]
    P --> B[Gemini API adapter]
    B --> UI
    UI --> N[Local NLP analytics]
    UI --> S[MiniLM semantic comparison]
    UI --> D[(SQLite content library)]
    D --> E[Export module]
```

### Technology stack

- Python 3.11 (locally tested), Streamlit, Google Gen AI SDK
- VADER, Textstat, regular expressions, frequency analysis
- Sentence Transformers: all-MiniLM-L6-v2, CPU inference, cosine similarity
- SQLite, parameterized SQL, additive schema migration
- unittest, Streamlit AppTest and GitHub Actions

## Local setup

Clone the repository and switch to the development branch while version 2 is under review.

```bash
git clone https://github.com/kalyani08-pt/linkedin-ai-generator.git
cd linkedin-ai-generator
git switch --track origin/upgrade/v2-foundation
python -m venv .venv
```

Activate the environment (Windows PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS/Linux use `source .venv/bin/activate` and `cp .env.example .env`. On Windows, if PyTorch installation hits path-length limits, create the environment at a shorter path such as `$env:USERPROFILE\ai-env` instead.

Obtain your own API key from [Google AI Studio](https://aistudio.google.com/app/apikey). Edit the local .env file, setting GEMINI_API_KEY to your actual key and GEMINI_MODEL to a supported text-generation model. Never commit secrets. The locally tested model was gemini-3.5-flash-lite; availability can change.

```bash
python -m unittest discover -v
python -m streamlit run app.py
```

Open http://localhost:8501. The first semantic comparison downloads a pretrained model; subsequent comparisons can use its local cache.

## Evaluation

```bash
python evaluation.py --output evaluation_report_offline.json
python evaluation.py --live --output evaluation_report_live.json
```

Offline mode uses synthetic fixtures. Live mode makes six Gemini requests by default and may consume quota or incur charges. Reports are kept local by default.

### Preliminary local results (December 9, 2026)

| Measurement | Observed result |
| --- | --- |
| Automated tests | 28/28 passed in 3.613 s |
| Related-sentence cosine similarity | 0.9032 |
| Unrelated-sentence cosine similarity | -0.0197 |
| Advanced prompt V1 mean compliance | 88.89% |
| Advanced prompt V2 mean compliance | 100% of successful responses |
| Advanced V1 median generation latency | 1.985 s |
| Advanced V2 median generation latency | 1.781 s |

The paired prompt experiment uses three topics per variant per run and checks length, hashtag count and absence of emojis. In the first run, the basic prompt scored 100% compliance; the second run had two successful basic requests out of three, both compliant. The revised prompt explicitly required the literal hashtag prefix after a formatting failure. These are exploratory observations, not evidence of general superiority or statistical significance. Compliance averages exclude failed requests. Similarity is not factual accuracy, and latency varies with network, cache and service load.

## Repository layout

```text
app.py                    Streamlit interface
studio_style.py           Visual theme and static presentation
backend.py                Gemini API adapter
prompt_builder.py         Configurable generation prompts
content_analyzer.py       Local NLP metrics
refinement.py             Rewrite prompts and response validation
semantic_compare.py       Embeddings and numeric comparisons
database_manager.py       SQLite persistence and migration
library_export.py         Export formats
evaluation.py             Offline and live benchmarking
test_*.py                 Automated tests
.streamlit/config.toml    Theme
.github/workflows/        Offline CI
```

## Deployment and privacy

See [deployment guide](DEPLOYMENT.md). This is a single-user local-first prototype. Do not deploy a shared public instance with one shared API key and database without authentication, per-user isolation, quotas and durable storage. Text submitted for generation/refinement is sent to Gemini; local analytics and semantic comparison run locally after model download. Review provider data policies before submitting sensitive information.

## Limitations and future work

- English-focused heuristics; sentence segmentation and keyword extraction are approximate.
- Model output may fabricate facts or ignore constraints; human review is required.
- Semantic similarity and numeric token comparison do not establish factual consistency.
- Chunking and mean pooling may obscure details in longer drafts.
- No automatic posting, authentication, multi-user isolation or verified production deployment.
- Browser end-to-end verification and final security review are pending for version 2.
- Future work: stronger fact-preservation checks, larger evaluation datasets, durable multi-user storage and accessibility testing.
