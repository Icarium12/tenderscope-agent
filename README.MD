# TenderScope

TenderScope is an experimental Python pipeline for extracting structured tender and procurement information from tender documents. It combines PDF/text ingestion, dense semantic search, BM25 keyword search, and Groq-hosted structured LLM extraction.

The extractor returns a Pydantic model containing the tender title, buyer, country, submission deadline, budget, bidder requirements, and contract terms.

## Features

- Extracts tender details from PDF URLs or plain text.
- Uses a hybrid retrieval pipeline with:
  - dense embeddings from `intfloat/multilingual-e5-small`
  - BM25 keyword matching
  - reciprocal rank fusion
- Stores document chunks and embeddings in PostgreSQL with pgvector.
- Includes a LangGraph workflow that retries extraction when required fields are missing.
- Provides evaluation cases for English, French, Benin, and Nigerian tender documents.

## Example

Input (the sample in `extract.py`):

```text
The Ministry of Digital Economy of Benin invites bids for the supply and
installation of 200 laptops for public schools. Bids close on 15 January 2027.
Bidders must be registered companies with at least 3 years of experience
and must provide a tax clearance certificate.
```

Expected output (illustrative; exact wording varies by model):

```json
{
  "title": "Supply and installation of 200 laptops for public schools",
  "buyer": "Ministry of Digital Economy",
  "country": "Benin",
  "deadline": "2027-01-15",
  "budget": null,
  "requirements": [
    "Registered company",
    "At least 3 years of experience",
    "Tax clearance certificate"
  ],
  "contract_terms": []
}
```

## Project layout

- `extract.py` - Pydantic tender schema and Groq structured extraction.
- `rag_extract.py` - PDF/text ingestion and hybrid RAG extraction.
- `store.py` - PostgreSQL, pgvector, embeddings, chunk storage, and hybrid search.
- `search.py` - PDF loading, chunking, and search experiments.
- `graph.py` - LangGraph extraction and review workflow.
- `evaluate.py` - extraction accuracy evaluation over the test cases.
- `cases.py` - evaluation cases and expected results.
- `download.py` / `refetch.py` - download tender documents for the test set.
- `tenders/` - downloaded tender text and PDF-derived text fixtures.

## Requirements

- Python 3.11 or newer
- PostgreSQL with the pgvector extension available
- A Groq API key

The main Python dependencies include:

```text
python-dotenv
langchain-groq
langgraph
pydantic
psycopg[binary]
pgvector
rank-bm25
sentence-transformers
requests
beautifulsoup4
pypdf
```

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Install the required packages:

```powershell
python -m pip install -r requirements.txt
```

Start PostgreSQL and create a database, then configure the environment:

```text
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=your_groq_model_name
DATABASE_URL=postgresql://postgres:password@localhost:5432/tenderscope
```

The default database connection is `postgresql://postgres:dev@localhost:5432/tenderscope`. An optional `.env` file can hold the configuration values above. For a hosted database such as Neon, set `DATABASE_URL` to the connection string it gives you.

## Usage

Extract a tender directly from sample text:

```powershell
python extract.py
```

Extract a tender from a PDF URL:

```powershell
python rag_extract.py "https://example.org/tender.pdf"
```

Run the LangGraph extraction workflow:

```powershell
python graph.py
```

Test PostgreSQL chunk storage and hybrid search:

```powershell
python check_store.py
```

Download the configured tender documents:

```powershell
python download.py
```

Run the evaluation suite:

```powershell
python evaluate.py
```

Evaluation score is reported as the number of fields passed across all test cases.