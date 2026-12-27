"""Tests for cleaning the source texts and splitting them into passages."""

import pandas as pd
import pytest

import preprocess
from config import MAX_PASSAGE_WORDS

LONG_SAMPLE = """\
header
*** START OF THE PROJECT GUTENBERG EBOOK THOUGHTS ***

BIOGRAPHICAL SKETCH

OF

MARCUS AURELIUS ANTONINUS.


M. Antoninus was born at Rome, A.D. 121.

THE PHILOSOPHY

OF

MARCUS AURELIUS ANTONIUS


The Stoic philosophy passed from Greece to Rome.

THE THOUGHTS

OF

MARCUS AURELIUS ANTONIUS.


I.


From my grandfather Verus[A] [I learned] good morals and the government
of my temper.

2. From my father,[B] modesty and a manly character.

    [A] Annius Verus was his grandfather's name.

    [B] His father died young.

II.


Begin the morning by saying to thyself, I shall meet with the busybody.

INDEXES.

INDEX OF TERMS.

*** END OF THE PROJECT GUTENBERG EBOOK THOUGHTS ***
footer
"""


def test_footnotes_and_their_markers_are_removed():
    text = "He was wise.[A]\n\n    [A] A note by Long.\n    More note.\n\nNext line."
    assert preprocess.clean_long_text(text) == "He was wise.\n\nNext line."


def test_indented_poetry_is_kept():
    text = 'Homer says:\n\n    "Leaves, some the wind scatters."\n\nThe end.'
    assert "Leaves, some the wind scatters." in preprocess.clean_long_text(text)


def test_words_added_by_the_translator_are_kept():
    assert preprocess.clean_long_text("Verus [I learned] morals") == "Verus [I learned] morals"


def test_typesetting_marks_are_removed():
    text = "[Illustration: THE TEMPLE]\n\nThe word [Greek: physis] is _nature_,+ he says--so"
    assert preprocess.clean_long_text(text) == "The word physis is nature, he says—so"


def test_short_text_stays_one_chunk():
    assert preprocess.chunk_text("One. Two.", max_words=10) == ["One. Two."]


def test_long_text_is_split_between_sentences():
    text = "First sentence has five words. Second sentence has five words."
    assert preprocess.chunk_text(text, max_words=6) == [
        "First sentence has five words.",
        "Second sentence has five words.",
    ]


def test_initials_and_dates_do_not_end_a_sentence():
    text = "He was born in A.D. 121 as M. Annius Verus. He ruled Rome."
    assert preprocess.chunk_text(text, max_words=10) == [
        "He was born in A.D. 121 as M. Annius Verus.",
        "He ruled Rome.",
    ]


def test_overlong_sentence_is_split_without_losing_words():
    text = " ".join(f"w{i}" for i in range(25)) + "."
    chunks = preprocess.chunk_text(text, max_words=10)
    assert max(len(chunk.split()) for chunk in chunks) <= 10
    assert " ".join(chunks) == text


def test_overlong_sentence_is_split_at_a_semicolon_or_comma():
    text = "He was calm, kind and fair; he never lied, and he worked hard."
    assert preprocess.chunk_text(text, max_words=7) == [
        "He was calm, kind and fair;",
        "he never lied, and he worked hard.",
    ]
    assert preprocess.chunk_text(text, max_words=5) == [
        "He was calm,",
        "kind and fair;",
        "he never lied,",
        "and he worked hard.",
    ]


def test_long_book_separates_marcus_from_his_translator():
    authors = {r["section"]: r["author"] for r in preprocess.parse_long(LONG_SAMPLE)}
    assert authors == {
        "Biographical Sketch": "George Long",
        "The Philosophy": "George Long",
        "Book 1, section 1": "Marcus Aurelius",
        "Book 1, section 2": "Marcus Aurelius",
        "Book 2, section 1": "Marcus Aurelius",
    }


def test_section_number_is_in_the_id_and_not_in_the_text():
    records = {r["id"]: r["text"] for r in preprocess.parse_long(LONG_SAMPLE)}
    assert records["med_01_02"] == "From my father, modesty and a manly character."


def test_article_passages_keep_their_heading():
    text = "Intro paragraph here.\n\n## Early life\n\n### Name\n\nHe was born Marcus."
    records = preprocess.parse_article(text, "wiki", "Wikipedia", "Wikipedia contributors")
    assert [(r["id"], r["section"], r["text"]) for r in records] == [
        ("wiki_001", "Introduction", "Intro paragraph here."),
        ("wiki_002", "Early life: Name", "He was born Marcus."),
    ]


def test_short_paragraphs_in_one_section_are_joined():
    text = "## Children\n\nAnnia (147).\n\nLucius (149)."
    records = preprocess.parse_article(text, "wiki", "Wikipedia", "Wikipedia contributors")
    assert [r["text"] for r in records] == ["Annia (147). Lucius (149)."]


@pytest.fixture(scope="module")
def passages() -> pd.DataFrame:
    return pd.DataFrame(preprocess.build_passages())


def test_all_487_sections_of_the_meditations_are_present(passages):
    marcus = passages[passages["author"] == "Marcus Aurelius"]
    assert marcus["section"].nunique() == 487


def test_real_passages_have_unique_ids_and_fit_the_limit(passages):
    assert passages["id"].is_unique
    assert passages["text"].str.split().str.len().max() <= MAX_PASSAGE_WORDS


def test_real_passages_contain_no_leftover_markup(passages):
    leftovers = r"\[[A-Z]\]|\[Greek|\[Illustration|Gutenberg|_|\+"
    # Wikipedia is not checked: it uses "[T]he" for a changed letter in a quote.
    long_book = passages[passages["author"].isin(["Marcus Aurelius", "George Long"])]
    assert long_book[long_book["text"].str.contains(leftovers)]["id"].tolist() == []


def test_britannica_bibliography_is_left_out(passages):
    assert not passages["text"].str.contains("Teubner").any()


def test_real_passages_have_no_stray_spaces(passages):
    assert passages[passages["text"].str.contains(r"^\s|\s$|\s\s")]["id"].tolist() == []
