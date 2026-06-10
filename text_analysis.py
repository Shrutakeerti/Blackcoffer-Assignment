"""
text_analysis.py
----------------
Computes all 13 NLP variables for a given article text:

    1.  POSITIVE SCORE
    2.  NEGATIVE SCORE
    3.  POLARITY SCORE
    4.  SUBJECTIVITY SCORE
    5.  AVG SENTENCE LENGTH
    6.  PERCENTAGE OF COMPLEX WORDS
    7.  FOG INDEX
    8.  AVG NUMBER OF WORDS PER SENTENCE
    9.  COMPLEX WORD COUNT
    10. WORD COUNT
    11. SYLLABLE PER WORD
    12. PERSONAL PRONOUNS
    13. AVG WORD LENGTH
"""

import os
import re
import string
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize

# ── Load NLTK resources once ───────────────────────────────────────────────────
for resource in ("punkt", "punkt_tab", "stopwords"):
    try:
        nltk.data.find(f"tokenizers/{resource}")
    except LookupError:
        nltk.download(resource, quiet=True)


# ══════════════════════════════════════════════════════════════════════════════
#  Helper: load word lists
# ══════════════════════════════════════════════════════════════════════════════

def _load_wordset(filepath: str) -> set:
    """Read a text file and return a set of uppercase words (ignoring comments)."""
    words = set()
    if not os.path.exists(filepath):
        return words
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            # Strip inline comments (everything after |)
            line = line.split("|")[0].strip()
            for word in line.split():
                words.add(word.upper())
    return words


def load_stop_words(stopwords_dir: str) -> set:
    """Merge all StopWords_*.txt files into one set."""
    stop = set()
    if not os.path.isdir(stopwords_dir):
        return stop
    for fname in os.listdir(stopwords_dir):
        if fname.endswith(".txt"):
            stop |= _load_wordset(os.path.join(stopwords_dir, fname))
    return stop


def load_master_dictionary(master_dir: str, stop_words: set):
    """
    Return (positive_words, negative_words) sets after removing stop words.
    Entries that start with a digit or contain only symbols are skipped.
    """
    pos_file = os.path.join(master_dir, "positive-words.txt")
    neg_file = os.path.join(master_dir, "negative-words.txt")

    def read_dict(filepath):
        words = set()
        if not os.path.exists(filepath):
            return words
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                word = line.strip().upper()
                if word and word not in stop_words and word.isalpha():
                    words.add(word)
        return words

    return read_dict(pos_file), read_dict(neg_file)


# ══════════════════════════════════════════════════════════════════════════════
#  Syllable counter
# ══════════════════════════════════════════════════════════════════════════════

def count_syllables(word: str) -> int:
    """
    Count syllables by counting vowel groups.
    Exceptions: words ending in 'es' or 'ed' — those trailing vowels are silent.
    """
    word = word.lower().rstrip(string.punctuation)
    if not word:
        return 0

    # Handle silent endings
    if word.endswith("es") or word.endswith("ed"):
        word = word[:-2]

    vowels = "aeiou"
    count = 0
    prev_vowel = False
    for ch in word:
        is_vowel = ch in vowels
        if is_vowel and not prev_vowel:
            count += 1
        prev_vowel = is_vowel

    return max(count, 1)  # every word has at least 1 syllable


# ══════════════════════════════════════════════════════════════════════════════
#  Core analysis function
# ══════════════════════════════════════════════════════════════════════════════

def analyze(
    text: str,
    positive_words: set,
    negative_words: set,
    stop_words: set,
) -> dict:
    """
    Run all 13 analyses on the supplied text.
    Returns a dict with keys matching the required output column names.
    """
    if not text or not text.strip():
        return _empty_result()

    # ── Tokenise ───────────────────────────────────────────────────────────────
    sentences = sent_tokenize(text)
    raw_words = word_tokenize(text)

    # All alphabetic tokens (no punctuation)
    all_alpha_words = [w for w in raw_words if w.isalpha()]

    # ── 1 & 2: Sentiment scores ────────────────────────────────────────────────
    # Use cleaned words (remove stop words + punctuation)
    cleaned_words = [
        w for w in all_alpha_words
        if w.upper() not in stop_words
    ]

    positive_score = sum(1 for w in cleaned_words if w.upper() in positive_words)
    negative_score = sum(1 for w in cleaned_words if w.upper() in negative_words)
    # Per spec: multiply by -1 so it's a positive number, but keep as positive int
    negative_score = abs(negative_score)

    # ── 3 & 4: Polarity & Subjectivity ────────────────────────────────────────
    polarity_score = (
        (positive_score - negative_score)
        / ((positive_score + negative_score) + 0.000001)
    )
    subjectivity_score = (
        (positive_score + negative_score)
        / (len(cleaned_words) + 0.000001)
    )

    # ── 5 & 8: Sentence length ─────────────────────────────────────────────────
    num_sentences = max(len(sentences), 1)
    num_all_words = len(all_alpha_words)
    avg_sentence_length       = round(num_all_words / num_sentences, 4)
    avg_words_per_sentence    = avg_sentence_length  # same formula per spec

    # ── 9 & 6 & 7: Complex words & Fog Index ──────────────────────────────────
    complex_words = [w for w in all_alpha_words if count_syllables(w) > 2]
    complex_word_count        = len(complex_words)
    pct_complex_words         = round(complex_word_count / max(num_all_words, 1), 4)
    fog_index                 = round(0.4 * (avg_sentence_length + pct_complex_words * 100), 4)

    # ── 10: Word count (cleaned) ──────────────────────────────────────────────
    word_count = len(cleaned_words)

    # ── 11: Syllable per word (average across ALL words) ──────────────────────
    if all_alpha_words:
        total_syllables = sum(count_syllables(w) for w in all_alpha_words)
        syllable_per_word = round(total_syllables / len(all_alpha_words), 4)
    else:
        syllable_per_word = 0.0

    # ── 12: Personal pronouns ─────────────────────────────────────────────────
    # Regex: whole-word match for I, we, my, ours, us
    # Exclude "US" when it's capitalised as the country (preceded/followed by space or start/end)
    pronoun_pattern = re.compile(
        r'\b(I|we|my|ours|us)\b',
        re.IGNORECASE
    )
    # Find all matches; filter out all-caps "US" (country)
    pronoun_matches = pronoun_pattern.findall(text)
    personal_pronouns = sum(
        1 for m in pronoun_matches
        if not (m == "US" and m.isupper())
    )

    # ── 13: Avg word length ───────────────────────────────────────────────────
    if all_alpha_words:
        avg_word_length = round(
            sum(len(w) for w in all_alpha_words) / len(all_alpha_words), 4
        )
    else:
        avg_word_length = 0.0

    return {
        "POSITIVE SCORE":              positive_score,
        "NEGATIVE SCORE":              negative_score,
        "POLARITY SCORE":              round(polarity_score, 4),
        "SUBJECTIVITY SCORE":          round(subjectivity_score, 4),
        "AVG SENTENCE LENGTH":         avg_sentence_length,
        "PERCENTAGE OF COMPLEX WORDS": pct_complex_words,
        "FOG INDEX":                   fog_index,
        "AVG NUMBER OF WORDS PER SENTENCE": avg_words_per_sentence,
        "COMPLEX WORD COUNT":          complex_word_count,
        "WORD COUNT":                  word_count,
        "SYLLABLE PER WORD":           syllable_per_word,
        "PERSONAL PRONOUNS":           personal_pronouns,
        "AVG WORD LENGTH":             avg_word_length,
    }


def _empty_result() -> dict:
    return {
        "POSITIVE SCORE":              0,
        "NEGATIVE SCORE":              0,
        "POLARITY SCORE":              0.0,
        "SUBJECTIVITY SCORE":          0.0,
        "AVG SENTENCE LENGTH":         0.0,
        "PERCENTAGE OF COMPLEX WORDS": 0.0,
        "FOG INDEX":                   0.0,
        "AVG NUMBER OF WORDS PER SENTENCE": 0.0,
        "COMPLEX WORD COUNT":          0,
        "WORD COUNT":                  0,
        "SYLLABLE PER WORD":           0.0,
        "PERSONAL PRONOUNS":           0,
        "AVG WORD LENGTH":             0.0,
    }