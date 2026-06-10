"""
run_analysis.py
---------------
Loads extracted article .txt files, runs all 13 NLP analyses,
and writes results to output.xlsx (and output.csv as backup).

Usage:
    python run_analysis.py
"""

import os
import pandas as pd
from text_analysis import analyze, load_stop_words, load_master_dictionary

# ── Configuration ──────────────────────────────────────────────────────────────
INPUT_FILE       = "/home/shrutakeerti/Downloads/da_assign/Input.xlsx"
ARTICLES_DIR     = "/home/shrutakeerti/Downloads/da_assign/extracted_articles"
STOPWORDS_DIR    = "/home/shrutakeerti/Downloads/da_assign/StopWords"
MASTER_DICT_DIR  = "/home/shrutakeerti/Downloads/da_assign/MasterDictionary"
OUTPUT_XLSX      = "/home/shrutakeerti/Downloads/da_assign/output.xlsx"
OUTPUT_CSV       = "/home/shrutakeerti/Downloads/da_assign/output.csv"
# ──────────────────────────────────────────────────────────────────────────────

OUTPUT_COLUMNS = [
    "URL_ID",
    "URL",
    "POSITIVE SCORE",
    "NEGATIVE SCORE",
    "POLARITY SCORE",
    "SUBJECTIVITY SCORE",
    "AVG SENTENCE LENGTH",
    "PERCENTAGE OF COMPLEX WORDS",
    "FOG INDEX",
    "AVG NUMBER OF WORDS PER SENTENCE",
    "COMPLEX WORD COUNT",
    "WORD COUNT",
    "SYLLABLE PER WORD",
    "PERSONAL PRONOUNS",
    "AVG WORD LENGTH",
]


def run_analysis():
    # 1. Load dictionaries
    print("Loading stop words …")
    stop_words = load_stop_words(STOPWORDS_DIR)
    print(f"  {len(stop_words):,} stop words loaded.")

    print("Loading master dictionary …")
    positive_words, negative_words = load_master_dictionary(MASTER_DICT_DIR, stop_words)
    print(f"  {len(positive_words):,} positive | {len(negative_words):,} negative words.")

    # 2. Load input URLs
    df_input = pd.read_excel(INPUT_FILE, usecols=["URL_ID", "URL"])
    df_input.dropna(subset=["URL_ID", "URL"], inplace=True)
    df_input["URL_ID"] = df_input["URL_ID"].astype(str).str.strip()
    df_input["URL"]    = df_input["URL"].astype(str).str.strip()
    total = len(df_input)
    print(f"\nAnalysing {total} articles …\n")

    # 3. Analyse each article
    results = []
    for i, row in df_input.iterrows():
        url_id = row["URL_ID"]
        url    = row["URL"]
        txt_path = os.path.join(ARTICLES_DIR, f"{url_id}.txt")

        if os.path.exists(txt_path):
            with open(txt_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        else:
            print(f"  [{i+1}/{total}] WARNING — no file for {url_id}")
            text = ""

        metrics = analyze(text, positive_words, negative_words, stop_words)

        record = {"URL_ID": url_id, "URL": url}
        record.update(metrics)
        results.append(record)

        if (i + 1) % 50 == 0 or (i + 1) == total:
            print(f"  Progress: {i+1}/{total}")

    # 4. Build DataFrame in required column order
    df_out = pd.DataFrame(results, columns=OUTPUT_COLUMNS)

    # 5. Save outputs
    df_out.to_excel(OUTPUT_XLSX, index=False)
    df_out.to_csv(OUTPUT_CSV, index=False)

    print(f"\n✔ Analysis complete!")
    print(f"  → {OUTPUT_XLSX}")
    print(f"  → {OUTPUT_CSV}")
    print(f"\nSample output (first 3 rows):")
    print(df_out.head(3).to_string())


if __name__ == "__main__":
    run_analysis()