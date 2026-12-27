"""Generate summary statistics and charts for the passages.

Team-written aggregation and plotting flow. Pandas, Matplotlib, Seaborn and
the scikit-learn stop word list are external.
"""

import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Save charts to files without opening a window.

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from config import FIGURES_DIR, HISTORICAL_FIGURE, PASSAGES_PATH


# Function words of George Long's 1862 English, missing from modern lists.
OLD_ENGLISH_STOP_WORDS = {
    "thou", "thee", "thy", "thine", "thyself", "art", "hast", "hath", "dost",
    "doth", "wilt", "shalt", "canst", "mayest", "shall", "ye",
}
STOP_WORDS = ENGLISH_STOP_WORDS | OLD_ENGLISH_STOP_WORDS


def load_passages() -> pd.DataFrame:
    """Load the processed passages."""

    if not PASSAGES_PATH.exists():
        raise FileNotFoundError(
            f"Missing {PASSAGES_PATH}. Run: python src/preprocess.py"
        )
    return pd.read_csv(PASSAGES_PATH)


def tokenize(text: str) -> list[str]:
    """Return lowercase word tokens while retaining Unicode letters."""

    return re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)?", text.lower())


def build_summary(passages: pd.DataFrame) -> pd.DataFrame:
    """Count passages, words and distinct words for each source."""

    rows = []
    for source, group in passages.groupby("source", sort=False):
        token_lists = group["text"].map(tokenize)
        word_counts = token_lists.map(len)
        rows.append({
            "source": source,
            "passages": len(group),
            "total_words": word_counts.sum(),
            "avg_words": round(word_counts.mean(), 1),
            "vocabulary_size": len(set().union(*token_lists)),
        })
    return pd.DataFrame(rows)


def count_terms(texts: pd.Series) -> Counter:
    """Count words that carry meaning, leaving out stop words."""

    return Counter(
        token
        for text in texts
        for token in tokenize(text)
        if token not in STOP_WORDS and len(token) > 2
    )


def save_length_chart(passages: pd.DataFrame, output: Path) -> None:
    """Save the distribution of passage lengths for each source."""

    plotted = passages.assign(
        word_count=passages["text"].map(lambda text: len(tokenize(text)))
    )
    sns.set_theme(style="whitegrid")
    fig, axis = plt.subplots(figsize=(9, 5))
    sns.boxplot(data=plotted, x="word_count", y="source", color="#6baed6", ax=axis)
    axis.set_title("Passage Length by Source")
    axis.set_xlabel("Words per passage")
    axis.set_ylabel("")
    fig.tight_layout()
    fig.savefig(output, dpi=300)
    plt.close(fig)


def save_frequency_chart(texts: pd.Series, output: Path) -> None:
    """Save the 15 most frequent terms."""

    terms, frequencies = zip(*count_terms(texts).most_common(15))
    sns.set_theme(style="whitegrid")
    fig, axis = plt.subplots(figsize=(9, 6))
    sns.barplot(x=list(frequencies), y=list(terms), color="#6baed6", ax=axis)
    axis.set_title("Most Frequent Terms in the Meditations")
    axis.set_xlabel("Frequency")
    axis.set_ylabel("")
    fig.tight_layout()
    fig.savefig(output, dpi=300)
    plt.close(fig)


def main() -> None:
    passages = load_passages()
    summary = build_summary(passages)
    print(summary.to_string(index=False))

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    summary.to_csv(FIGURES_DIR / "corpus_summary.csv", index=False)
    save_length_chart(passages, FIGURES_DIR / "passage_length_by_source.png")
    marcus = passages[passages["author"] == HISTORICAL_FIGURE]
    save_frequency_chart(marcus["text"], FIGURES_DIR / "top_terms.png")
    print(f"Saved the summary and two charts to {FIGURES_DIR}")


if __name__ == "__main__":
    main()
