"""Tests for the TF-IDF baseline."""

import pandas as pd
import pytest

import baseline


@pytest.fixture
def model(tmp_path, monkeypatch):
    path = tmp_path / "passages.csv"
    pd.DataFrame({
        "id": ["med_01", "wiki_01"],
        "source": ["Meditations", "Wikipedia"],
        "author": ["Marcus Aurelius", "Wikipedia contributors"],
        "text": ["Anger harms the soul.", "Rome fought the Parthian war."],
    }).to_csv(path, index=False)
    monkeypatch.setattr(baseline, "PASSAGES_PATH", path, raising=False)
    return baseline.load_model()


def test_model_searches_every_passage(model):
    assert model.retrieve("Tell me about anger")[0]["id"] == "med_01"
    assert model.retrieve("Who fought the Parthian war?")[0]["id"] == "wiki_01"


def test_only_words_by_marcus_are_attributed_to_him(model):
    assert model.answer("Tell me about anger")[0] == (
        "As Marcus Aurelius wrote: Anger harms the soul."
    )
    assert model.answer("Who fought the Parthian war?")[0] == (
        "According to Wikipedia: Rome fought the Parthian war."
    )


def test_evaluation_uses_only_the_requested_split(model, tmp_path, monkeypatch):
    path = tmp_path / "questions.csv"
    pd.DataFrame({
        "id": ["dev_001", "test_001"],
        "split": ["dev", "test"],
        "category": ["philosophy", "biography"],
        "question": ["Is anger harmful?", "Who fought the Parthian war?"],
        "expected": ["answer", "answer"],
        "reference_answer": ["Yes", "Rome"],
    }).to_csv(path, index=False)
    monkeypatch.setattr(baseline, "QUESTIONS_PATH", path, raising=False)

    assert baseline.evaluate(model, split="dev")["id"].tolist() == ["dev_001"]
