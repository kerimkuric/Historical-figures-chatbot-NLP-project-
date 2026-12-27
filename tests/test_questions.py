"""Checks that the question file is complete and matches the passages."""

import pandas as pd
import pytest

from config import PASSAGES_PATH, QUESTIONS_PATH


@pytest.fixture(scope="module")
def questions() -> pd.DataFrame:
    return pd.read_csv(QUESTIONS_PATH, keep_default_na=False)


@pytest.fixture(scope="module")
def passage_texts() -> dict[str, str]:
    passages = pd.read_csv(PASSAGES_PATH)
    return dict(zip(passages["id"], passages["text"]))


def test_test_set_has_at_least_100_questions(questions):
    assert (questions["split"] == "test").sum() >= 100


def test_ids_and_questions_are_unique(questions):
    assert questions["id"].is_unique
    assert questions["question"].str.lower().is_unique


def test_only_known_labels_are_used(questions):
    assert set(questions["split"]) == {"dev", "test"}
    assert set(questions["expected"]) == {"answer", "correct", "refuse"}


def test_every_question_has_a_reference_answer(questions):
    assert questions[questions["reference_answer"] == ""]["id"].tolist() == []


def test_all_source_passages_exist(questions, passage_texts):
    missing = [
        (row.id, passage_id)
        for row in questions.itertuples()
        for passage_id in row.passage_ids.split()
        if passage_id not in passage_texts
    ]
    assert missing == []


def test_evidence_is_an_exact_quote_from_the_first_passage(questions, passage_texts):
    supported = questions[questions["expected"] != "refuse"]
    wrong = [
        row.id
        for row in supported.itertuples()
        if not row.evidence
        or row.evidence not in passage_texts[row.passage_ids.split()[0]]
    ]
    assert wrong == []


def test_refusal_questions_have_no_evidence(questions):
    refusals = questions[questions["expected"] == "refuse"]
    assert set(refusals["passage_ids"]) == {""}
    assert set(refusals["evidence"]) == {""}
