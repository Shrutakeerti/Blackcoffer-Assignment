# Blackcoffer NLP Assignment — Text Analysis Pipeline

This project scrapes article text from URLs listed in `Input.xlsx`, then computes 13 NLP metrics for each article and writes the results to `output.xlsx`.

The analysis logic has been verified against the provided dictionary files (1,804 positive words, 4,568 negative words, 12,751 stop words after merging all stop-word lists).

---

## Solution Approach

The pipeline is split into two independent steps, orchestrated by a single entry point.

### Step 1 — Article Extraction (`extract_articles.py`)

1. Read `URL_ID` and `URL` from `Input.xlsx` (855 URLs).
2. For each URL, fetch the page with `requests` and parse HTML with **BeautifulSoup**.
3. Strip non-article content (headers, footers, nav, sidebars, ads, scripts) using tag removal and common CSS class/id patterns.
4. Extract the article **title** (`<h1>` or `<title>`) and **body** (paragraphs and headings inside `<article>`, `<main>`, or known content containers).
5. Save each article as `extracted_articles/<URL_ID>.txt`.
6. Skip URLs that were already extracted (resume-friendly).
7. Wait 1 second between requests to avoid overloading servers.

### Step 2 — Text Analysis (`Run_analysis.py` + `text_analysis.py`)

1. Load all stop-word lists from `StopWords/` and merge them into one set.
2. Load `MasterDictionary/positive-words.txt` and `negative-words.txt`, removing stop words and non-alphabetic entries.
3. For each `URL_ID` in `Input.xlsx`, read the matching `.txt` file and run the core `analyze()` function in `text_analysis.py`.
4. Write all 13 metrics plus `URL_ID` and `URL` to `output.xlsx` (and `output.csv` as a backup).

### Core NLP Logic (`text_analysis.py`)

All 13 variables are computed in one function using **NLTK** tokenization:

| # | Variable | Method |
|---|----------|--------|
| 1 | POSITIVE SCORE | Count of cleaned words found in the positive dictionary |
| 2 | NEGATIVE SCORE | Count of cleaned words found in the negative dictionary |
| 3 | POLARITY SCORE | `(positive − negative) / (positive + negative + ε)` |
| 4 | SUBJECTIVITY SCORE | `(positive + negative) / (cleaned word count + ε)` |
| 5 | AVG SENTENCE LENGTH | Total alphabetic words ÷ number of sentences |
| 6 | PERCENTAGE OF COMPLEX WORDS | Complex words ÷ total alphabetic words |
| 7 | FOG INDEX | `0.4 × (avg sentence length + % complex words × 100)` |
| 8 | AVG NUMBER OF WORDS PER SENTENCE | Same formula as #5 (per assignment spec) |
| 9 | COMPLEX WORD COUNT | Words with more than 2 syllables |
| 10 | WORD COUNT | Cleaned words (alphabetic, stop words removed) |
| 11 | SYLLABLE PER WORD | Average syllables across all alphabetic words |
| 12 | PERSONAL PRONOUNS | Regex count of `I`, `we`, `my`, `ours`, `us` (excluding country "US") |
| 13 | AVG WORD LENGTH | Mean character length of alphabetic words |

**Cleaning rules:** Only alphabetic tokens are counted. Stop words are removed before sentiment scoring and word count. Syllables are estimated by vowel-group counting, with silent `es`/`ed` endings handled.

---

## Project Structure

```
da_assign/
├── main.py                  # Single entry point — runs both steps
├── extract_articles.py      # Step 1: web scraping
├── text_analysis.py         # Core NLP logic (13 variables)
├── Run_analysis.py          # Step 2: reads .txt files → writes output
├── requirements.txt         # Python dependencies
├── Input.xlsx               # Input URLs (URL_ID, URL)
├── StopWords/               # Stop-word lists (StopWords_*.txt)
├── MasterDictionary/        # positive-words.txt, negative-words.txt
├── extracted_articles/      # Scraped article text (created by Step 1)
├── output.xlsx              # Final output (created by Step 2)
└── output.csv               # CSV backup of the same results
```

---

## Prerequisites

- **Python 3.9+** (tested with Python 3.14)
- Internet access (required for Step 1 scraping and NLTK data download on first run)

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Shrutakeerti/da_assign.git
```

### 2. Update the file paths

Open `extract_articles.py` and `Run_analysis.py` and update the file paths to the actual location on your machine.


```python
# In extract_articles.py:
INPUT_FILE = "/path/to/your/da_assign/Input.xlsx"

# In Run_analysis.py:
INPUT_FILE      = "/path/to/your/da_assign/Input.xlsx"
ARTICLES_DIR    = "/path/to/your/da_assign/extracted_articles"
STOPWORDS_DIR   = "/path/to/your/da_assign/StopWords"
MASTER_DICT_DIR = "/path/to/your/da_assign/MasterDictionary"
OUTPUT_XLSX     = "/path/to/your/da_assign/output.xlsx"
OUTPUT_CSV      = "/path/to/your/da_assign/output.csv"
```

Replace `/path/to/your/da_assign` with the actual location on your machine.

---

## How to Run

All commands below assume you are in the project root with the virtual environment activated.

### Option A — Run the full pipeline (recommended)

```bash
python main.py
```

This runs Step 1 (scraping) followed by Step 2 (analysis) and produces `output.xlsx`.

### Option B — Run individual steps

**Step 1 only** — scrape articles from URLs:

```bash
python main.py --extract
# or
python extract_articles.py
```

**Step 2 only** — analyze already-extracted `.txt` files:

```bash
python main.py --analyze
# or
python Run_analysis.py
```

Use `--analyze` alone if `extracted_articles/` already contains the scraped text and you only need to regenerate the output.

---

## Expected Output

After a successful run, you will have:

- `extracted_articles/<URL_ID>.txt` — one text file per article
- `output.xlsx` — primary deliverable with columns:

  `URL_ID`, `URL`, `POSITIVE SCORE`, `NEGATIVE SCORE`, `POLARITY SCORE`, `SUBJECTIVITY SCORE`, `AVG SENTENCE LENGTH`, `PERCENTAGE OF COMPLEX WORDS`, `FOG INDEX`, `AVG NUMBER OF WORDS PER SENTENCE`, `COMPLEX WORD COUNT`, `WORD COUNT`, `SYLLABLE PER WORD`, `PERSONAL PRONOUNS`, `AVG WORD LENGTH`

- `output.csv` — identical data in CSV format

### Runtime notes

- **Step 1** takes roughly 15–20 minutes for 855 URLs (1-second delay between requests).
- **Step 2** completes in under a minute once all `.txt` files are present.
- If a URL fails to load, an empty `.txt` file is created and all metrics for that row are set to zero.

---
