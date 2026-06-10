"""
main.py
-------
Single entry point that runs both steps in sequence:
    Step 1 — extract_articles.py  (web scraping)
    Step 2 — run_analysis.py      (NLP analysis)

Usage:
    python main.py               # run both steps
    python main.py --extract     # step 1 only
    python main.py --analyze     # step 2 only
"""

import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description="Blackcoffer NLP Pipeline")
    parser.add_argument("--extract", action="store_true",
                        help="Run article extraction only")
    parser.add_argument("--analyze", action="store_true",
                        help="Run text analysis only")
    args = parser.parse_args()

    run_extract = args.extract or (not args.extract and not args.analyze)
    run_analyze = args.analyze or (not args.extract and not args.analyze)

    if run_extract:
        print("=" * 60)
        print("  STEP 1: Article Extraction")
        print("=" * 60)
        from extract_articles import run_extraction
        run_extraction()
        print()

    if run_analyze:
        print("=" * 60)
        print("  STEP 2: Text Analysis")
        print("=" * 60)
        from Run_analysis import run_analysis
        run_analysis()
        print()

    print("Pipeline complete.")


if __name__ == "__main__":
    main()