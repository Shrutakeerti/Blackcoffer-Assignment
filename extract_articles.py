"""
extract_articles.py
-------------------
Scrapes article title + body text from each URL in Input.xlsx
and saves each article as a .txt file named by URL_ID.


Usage:
    python extract_articles.py
"""


import os
import time
import requests
import pandas as pd
from bs4 import BeautifulSoup


# ── Configuration ──────────────────────────────────────────────────────────────
INPUT_FILE       = "/home/shrutakeerti/Downloads/da_assign/Input.xlsx"
OUTPUT_DIR       = "extracted_articles"
REQUEST_DELAY    = 1.0          # seconds between requests (be polite)
REQUEST_TIMEOUT  = 20           # seconds before giving up on a URL
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}
# ──────────────────────────────────────────────────────────────────────────────



def load_urls(filepath: str) -> pd.DataFrame:
    """Read URL_ID and URL columns from Input.xlsx."""
    df = pd.read_excel(filepath, usecols=["URL_ID", "URL"])
    df.dropna(subset=["URL_ID", "URL"], inplace=True)
    df["URL_ID"] = df["URL_ID"].astype(str).str.strip()
    df["URL"]    = df["URL"].astype(str).str.strip()
    return df



def extract_article_text(url: str) -> str:
    """
    Download a page and extract only the article title + article body text.
    Skips headers, footers, navbars, sidebars, and ad blocks.
    Returns an empty string on failure.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"    [ERROR] Could not fetch {url}: {e}")
        return ""


    soup = BeautifulSoup(response.content, "lxml")


    # ── Remove boilerplate tags ────────────────────────────────────────────────
    for tag in soup(["header", "footer", "nav", "aside", "script",
                     "style", "noscript", "form", "iframe"]):
        tag.decompose()


    # ── Remove common class/id patterns for non-article content ───────────────
    boilerplate_patterns = [
        "wp-block-related-posts", "related-posts", "related_posts",
        "comments", "comment-section", "sidebar", "widget",
        "breadcrumb", "pagination", "social-share", "share-buttons",
        "newsletter", "subscribe", "advertisement", "ad-", "ads-",
        "menu", "navbar", "site-footer", "site-header",
        "post-navigation", "entry-meta", "author-bio",
    ]
    for el in list(soup.find_all(True)):
        try:
            el_id = str(el.get("id", "")).lower()
            el_class = " ".join(el.get("class", [])).lower()
            combined = f"{el_id} {el_class}"


            if any(pat in combined for pat in boilerplate_patterns):
                el.decompose()
        except Exception:
            continue


    # ── Extract title ──────────────────────────────────────────────────────────
    title = ""
    title_tag = (
        soup.find("h1", class_=lambda c: c and "title" in " ".join(c).lower())
        or soup.find("h1")
        or soup.find("title")
    )
    if title_tag:
        title = title_tag.get_text(separator=" ", strip=True)


    # ── Extract article body ───────────────────────────────────────────────────
    body_text = ""


    # Find the main article container
    article_container = (
        soup.find("article")
        or soup.find("main")
        or soup.find(class_=lambda c: c and any(
            k in " ".join(c).lower()
            for k in [
                "entry-content",
                "post-content",
                "article-content",
                "td-post-content",
                "post-body",
                "article-body",
                "content-area",
                "blog-content"
            ]
        ))
    )


    if article_container:
        parts = []
        for el in article_container.find_all(
            ["p", "h2", "h3", "h4", "h5", "h6", "li"]
        ):
            text = el.get_text(" ", strip=True)
            if text:
                parts.append(text)

        body_text = "\n".join(parts)

    else:
        # Fallback: extract from all <p> tags if no container found
        body_text = "\n".join(
            p.get_text(" ", strip=True)
            for p in soup.find_all("p")
            if p.get_text(strip=True)
        )


    # Remove duplicate title if it appears at the start of body
    if title and body_text.startswith(title):
        body_text = body_text[len(title):].strip()


    # Combine title and body
    full_text = title
    if body_text.strip():
        full_text += "\n\n" + body_text


    return full_text



def run_extraction():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


    df = load_urls(INPUT_FILE)
    total = len(df)
    success = 0
    failed  = []


    print(f"Starting extraction of {total} articles …\n")


    for i, row in df.iterrows():
        url_id = row["URL_ID"]
        url    = row["URL"]
        out_path = os.path.join(OUTPUT_DIR, f"{url_id}.txt")


        # Skip already-extracted files
        if os.path.exists(out_path):
            print(f"  [{i+1}/{total}] Skipping (already exists): {url_id}")
            success += 1
            continue


        print(f"  [{i+1}/{total}] Extracting: {url_id}")
        text = extract_article_text(url)


        if text:
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(text)
            success += 1
        else:
            failed.append(url_id)
            # Write empty file so we can track failures
            with open(out_path, "w", encoding="utf-8") as f:
                f.write("")


        time.sleep(REQUEST_DELAY)


    print(f"\n✔ Done. {success}/{total} articles extracted.")
    if failed:
        print(f"✘ Failed ({len(failed)}): {', '.join(failed[:20])}"
              + (" …" if len(failed) > 20 else ""))



if __name__ == "__main__":
    run_extraction()