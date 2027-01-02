# TenderScope

TenderScope finds open public tenders in Benin, reads the official notices, and turns each one into a short structured summary that can be published to a Telegram channel.

Most notices are scanned PDFs in formal French, several pages long. TenderScope pulls out what a bidder needs first: what is being bought, by whom, the deadline, and what it takes to qualify.

## How it works

```mermaid
flowchart LR
    A[Procurement portal] --> B[Download PDF]
    B --> C{Has text?}
    C -- no --> D[OCR]
    C -- yes --> E{Long?}
    D --> E
    E -- yes --> F[Hybrid retrieval]
    E -- no --> G[LLM extraction]
    F --> G
    G --> H{Checks pass?}
    H -- retry once --> G
    H -- yes --> I[(ready)]
    H -- no --> J[(needs review)]
    I --> K[Telegram]
```

1. **Find.** `portal.py` lists open tenders from [Benin's procurement portal](https://www.marches-publics.bj/appels-doffres) and skips ones already in the database.
2. **Read.** `ocr.py` uses the PDF's own text when there is any, and otherwise recognises the scanned pages locally with RapidOCR.
3. **Retrieve.** Long documents are split into chunks and stored in Postgres with pgvector. Dense embeddings and BM25 keyword search are combined with reciprocal rank fusion, so only the relevant parts reach the model.
4. **Extract.** A Groq-hosted model fills in a Pydantic schema. It is told to leave missing fields empty and never guess.
5. **Check.** A LangGraph workflow retries once when something looks wrong. The deadline read from the document is then compared with the portal's own record. Any conflict marks the tender `needs_review`, and only `ready` tenders can be posted.
6. **Publish.** `telegram_post.py` writes a French post with a link to the official notice. It previews by default and publishes only with `--send`.

## Setup

You need Python 3.11 or newer, a Postgres database with pgvector ([Neon](https://neon.tech) works), and a [Groq](https://console.groq.com) API key.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file:

```text
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
DATABASE_URL=your_postgres_connection_string
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHANNEL=@your_channel
```

The Telegram lines are only needed for publishing. The bot must be an admin of the channel.

## Usage

Process the newest tenders:

```powershell
python pipeline.py --limit 5
```

Preview the posts, then publish them:

```powershell
python telegram_post.py
python telegram_post.py --send
```

Extract any other tender PDF:

```powershell
python rag_extract.py "https://example.org/tender.pdf"
```

## Evaluation

`evaluate.py` scores extraction on 13 English and French tenders from Benin, Nigeria and Ghana, 66 fields in total.

```powershell
python evaluate.py
```

The last complete run scored 65 of 66. Results vary slightly between runs.

The evaluation covers extraction only. It does not measure OCR accuracy.

The unit tests need no keys, database or network:

```powershell
python -m pytest
```

## Limitations

- OCR makes small mistakes, and stamps or handwriting can be misread. Every post links to the official notice.
- OCR takes about 20 seconds a page on a laptop CPU, and only the first 10 pages of a scan are read.
- Groq's free tier limits how many tenders can be processed in a day. When the limit is reached the run stops, and the next run carries on from there.
- The portal's data feed is not a documented public API, so it could change.

## Project layout

| File | Purpose |
| --- | --- |
| `pipeline.py` | Runs the steps from finding tenders to saving them |
| `portal.py` | Lists and downloads tenders from the portal |
| `ocr.py` | Reads text and scanned PDFs |
| `extract.py` | Tender schema and LLM extraction |
| `graph.py` | LangGraph extract, check and retry workflow |
| `rag_extract.py`, `store.py`, `search.py` | Chunking, embeddings and hybrid retrieval |
| `db.py` | Table of extracted tenders |
| `telegram_post.py` | Formats and publishes posts |
| `evaluate.py`, `cases.py`, `tenders/` | Evaluation and its test documents |
| `download.py`, `refetch.py` | Fetched the evaluation documents |
| `check_store.py` | Quick check of the vector store |
| `tests/` | Unit tests |
