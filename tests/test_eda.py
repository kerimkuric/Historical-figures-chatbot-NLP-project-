"""Tests for the corpus analysis."""

import pandas as pd

import eda


def test_summary_has_one_row_per_source():
    passages = pd.DataFrame({
        "source": ["A", "A", "B"],
        "text": ["one two", "one two three four", "five"],
    })
    summary = eda.build_summary(passages).set_index("source")
    assert summary.loc["A", "passages"] == 2
    assert summary.loc["A", "avg_words"] == 3
    assert summary.loc["A", "vocabulary_size"] == 4
    assert summary.loc["B", "passages"] == 1


def test_old_english_function_words_are_not_counted_as_terms():
    counts = eda.count_terms(pd.Series(["Thou hast thy soul", "the soul"]))
    assert counts == {"soul": 2}
