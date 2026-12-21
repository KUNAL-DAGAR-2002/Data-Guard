# DataGuard — Automated Data Validation & Quality Engine

![Python](https://img.shields.io/badge/Python-3-blue) ![Pydantic](https://img.shields.io/badge/Pydantic-v2-red) ![Version](https://img.shields.io/badge/Version-1.3-green) ![Status](https://img.shields.io/badge/Phase_1-Complete-green)

## Overview

DataGuard is a Python-based batch data validation and quality assessment engine designed to validate transactional JSON data before downstream analytics and reporting.

It automates schema validation, business-rule enforcement, duplicate detection, record segregation and data quality reporting. The project was independently developed as a foundation for a larger data quality platform.

## Key features

- **Schema validation:** Pydantic models validate required fields and data types.
- **Business-rule validation:** Detects negative amounts, non-positive quantities, blank outlet names and future dates.
- **Duplicate detection:** Retains the first valid occurrence of an order ID within each file. Invalid records do not reserve an ID.
- **Batch processing:** Automatically processes input files from the `data/` directory.
- **Record segregation:** Exports valid, invalid and duplicate records separately.
- **Data quality reporting:** Generates per-file record counts and quality scores.
- **File-level failure reporting:** Consolidates ingestion failures in `failed.json`.
- **Independent file processing:** Maintains separate validation state and output directories for each input file.
- **Fresh-run output management:** Recreates the output directory before each execution.
- **Execution monitoring:** Uses a custom Python decorator to measure per-file processing time.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Core application and processing logic |
| Pydantic v2 | Schema and business-rule validation |
| JSON | Input, output and reporting format |
| pathlib, os, shutil | File and directory management |
| datetime | Date validation |
| time | Execution-time measurement |
| Python sets and lists | Duplicate detection and record segregation |

## Project structure

```text
DataGuard/
├── main.py              # Batch orchestration and report generation
├── model.py             # Pydantic schema and validation rules
├── utils.py             # Ingestion, segregation, duplicates and timer
├── data/                # Input JSON files and test fixtures
├── outputs/             # Generated results (recreated on each run)
│   ├── <input_filename>/
│   │   ├── valid.json
│   │   ├── invalid.json
│   │   ├── duplicated.json
│   │   └── report.json
│   └── failed.json
└── README.md
```

## Processing workflow

```mermaid
flowchart TD
    A[Input directory] --> B[Load JSON file]
    B --> C{Ingestion successful and non-empty?}
    C -- No --> D[Record file failure]
    D --> E[failed.json]
    C -- Yes --> F[Pydantic validation]
    F --> G{Valid record?}
    G -- No --> H[Invalid records]
    G -- Yes --> I{Order ID already accepted?}
    I -- Yes --> J[Duplicate records]
    I -- No --> K[Valid records]
    H --> L[Per-file exports and quality report]
    J --> L
    K --> L
```

## Validation rules

All five fields are required and must not be null.

| Field | Type | Business rule |
|---|---|---|
| `order_id` | Integer | Used for duplicate detection within a file |
| `outlet` | String | Must not be empty or whitespace-only |
| `amount` | Float | Must be greater than or equal to zero |
| `quantity` | Integer | Must be greater than zero |
| `date` | Date | Must not be in the future; use ISO `YYYY-MM-DD` |

Validation precedes duplicate detection. A rejected transaction does not prevent a subsequent valid transaction with the same ID from being accepted. Duplicate detection uses the original input IDs, rather than normalized Pydantic values.

## Getting started

### 1. Set up the environment

From the project directory, create a virtual environment:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on Linux/macOS:

```bash
source .venv/bin/activate
```

### 2. Install the dependency

```bash
python -m pip install "pydantic>=2,<3"
```

### 3. Add input data

Place JSON files inside `data/`. The application supports transaction objects and arrays of transaction objects. For example, save the following as `data/sample.json`:

```json
[
  {"order_id": 101, "outlet": "Delhi", "amount": 450.0, "quantity": 2, "date": "2025-12-01"},
  {"order_id": 102, "outlet": "Delhi", "amount": -50.0, "quantity": 1, "date": "2025-12-01"},
  {"order_id": 101, "outlet": "Delhi", "amount": 450.0, "quantity": 2, "date": "2025-12-01"}
]
```

### 4. Run the engine

```bash
python main.py
```

Run from the project root because the application uses relative paths.

> **Warning:** Every run deletes and recreates `outputs/`, including all previous results. Back up any outputs you wish to retain before executing the application.

## Generated outputs

| File | Description |
|---|---|
| `valid.json` | Accepted transactions |
| `invalid.json` | Rejected transactions with a `haveError` message |
| `duplicated.json` | Transactions identified as duplicates |
| `report.json` | Per-file counts, quality score and duplicate IDs |
| `failed.json` | Centralized ingestion failures and associated messages |

Category files are generated only when their corresponding category contains records.

### Example quality report

The sample input above produces the following report:

```json
{
  "Total Orders": 3,
  "Valid Orders": 1,
  "Rejected Orders Count": 1,
  "Duplicated Orders Count": 1,
  "Record Validation Summary": "3/ 1 /1/ 1",
  "Quality Score": "33.33%",
  "Rejected Orders": 1,
  "Duplicated Orders": [101]
}
```

**Quality score = (Valid orders / Total classified orders) × 100**

The validation summary is ordered as total / valid / rejected / duplicated. The `Rejected Orders` field currently repeats the rejected count.

## Testing

The repository includes JSON fixtures covering valid and invalid transactions, mixed datasets, amount and quantity boundaries, missing fields, incorrect types, null values, duplicate IDs, invalid-then-valid sequences, single records, empty files and malformed JSON.

Run `python main.py` with the supplied fixtures and inspect the generated reports and category files. These are manual regression fixtures, not an automated assertion-based test suite.

## Known limitations — V1.3

- Unsupported root types, such as non-empty JSON strings, may cause execution errors.
- Non-object array elements other than null are not consistently classified.
- Duplicate detection uses raw IDs, so an integer ID and its string equivalent may be treated as different values.
- Pydantic-normalized values are not used for output serialization; alternate date formats are not reliably supported.
- Validation currently reports the first error, and error-message extraction is sensitive to Pydantic message formatting.
- Processing is sequential; validation rules are hardcoded and timing is printed to the console.

These limitations are deferred to future development. V1.3 is the frozen Phase 1 baseline.

## Development roadmap

| Phase | Scope | Status |
|---|---|---|
| 1 | Core Python, Pydantic and batch validation | Complete |
| 2 | Advanced Python, concurrency, configurable rules, logging and automated tests | Planned |
| 3 | FastAPI integration | Planned |
| 4 | LLM-powered data quality explanations | Planned |
| 5 | RAG and LangChain integration | Planned |
| 6 | Agentic workflows with LangGraph | Planned |
| 7 | Deployment and production hardening | Planned |

## Author

**Kunal Dagar** — Data Analyst | Python & AI Engineering

[Portfolio](https://kunal-dagar-data-analyst-portfolio.onrender.com/)
