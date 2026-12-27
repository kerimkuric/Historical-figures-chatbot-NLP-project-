# Historical Figure Chatbot: Marcus Aurelius

An M3 university NLP project that builds a retrieval-based chatbot that responds
in the voice of Marcus Aurelius using public-domain historical text.

## Dataset and License

- **Figure:** Marcus Aurelius
- **Marcus's own words:** *Meditations*, translated by George Long
  ([Project Gutenberg, eBook 15877](https://www.gutenberg.org/ebooks/15877)),
  public domain in the USA
- **Life facts:** *Encyclopædia Britannica* (1911), public domain in the USA,
  and English Wikipedia,
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

The texts are stored in `data/raw/`. Exact versions, links and licenses are in
[`data/raw/SOURCES.md`](data/raw/SOURCES.md).

`data/processed/passages.csv` holds the cleaned passages. Its `source` and
`author` columns show where each passage comes from. Rows with the source
`Wikipedia` stay under CC BY-SA 4.0.

## Team

| Team placeholder | Role |
|---|---|
| Student: Kerim Kurić | Data and preprocessing |
| Student: Viktor Polić| Evaluation and visualization |
| Student: Nedim Omerčević | Baseline and documentation |

## Installation

The project uses Python 3.12. Run every command from the repository root in a
Windows terminal.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

With [uv](https://docs.astral.sh/uv/), use these commands instead:

```powershell
uv venv --python 3.12 .venv
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
```

## Run the Pipeline

Run in this order:

```powershell
python src/preprocess.py
python src/eda.py
python src/baseline.py
python src/baseline.py --chat
```

| Script | Creates |
|---|---|
| `preprocess.py` | `data/processed/passages.csv` |
| `eda.py` | `figures/corpus_summary.csv`, `figures/passage_length_by_source.png`, `figures/top_terms.png` |
| `baseline.py` | `figures/baseline_results.csv` |

Run the tests with `python -m pytest`.

## Passages

The three texts are split into 916 passages of at most 150 words. Each numbered
section of the *Meditations* is its own passage, and longer sections are divided
between sentences. Footnotes, indexes and the Britannica bibliography are left
out. George Long's own essays are labeled with his name, so they are not
presented as the words of Marcus Aurelius.

All passages are searchable. They are not divided into training and test sets,
because a passage left out of the search could never be found.

## Questions

`data/questions/questions.csv` holds 30 development and 120 test questions with
reference answers and source quotes. The baseline runs on the development
questions. The test questions are kept for the final results. See
[`data/questions/README.md`](data/questions/README.md) for the format and the
checking steps.

## Pipeline

```mermaid
flowchart LR
    A["Meditations, Britannica, Wikipedia<br/>[External Dataset]"] --> B["Cleaning and splitting<br/>[Team Work]"]
    B --> C["passages.csv<br/>[Team Work]"]
    C --> D["TF-IDF vectorizer<br/>[External Library]"]
    D --> E["Cosine-similarity retrieval<br/>[External Library]"]
    E --> F["Best passage + its author<br/>[Team Work]"]
    G["Development questions<br/>[Team Work]"] --> H["ROUGE-1 and similarity metrics<br/>[Team Work]"]
    F --> H
```

## Baseline Design

The baseline uses scikit-learn `TfidfVectorizer` with 1--2 word n-grams and
cosine similarity over all passages. It is deterministic and is
a retrieval baseline, not evidence that a response is factually correct or
stylistically authentic.

```powershell
python src/baseline.py --chat
```

Type `exit` or `quit` to stop.

## Bias, Hallucination, and Limitation Risks

- **Dataset bias:** *Meditations* reflects elite Roman patriarchal culture and
  does not represent the social diversity or beliefs of the wider Roman world.
- **Translation bias:** Text editions and translations vary; vocabulary and
  interpretation can change retrieved results.
- **Hallucination risk:** Retrieval can return irrelevant passages and does not
  verify historical facts. Generated text must not be presented as a verified
  quotation or authentic first-person statement.
- **Anachronisms:** The model has no historical-time guard. Use test prompts to
  expose and later mitigate modern-topic traps.
- **Privacy:** No real student names, emails, IDs, or sensitive attributes are
  required. Use placeholder member names and remove personal data from logs.
- **Limitations:** TF-IDF does not robustly understand semantic equivalence,
  cannot hold deep stateful conversation, and has no source-citation UI.
  Retrieval similarity is not answer correctness.
- **Persona ethics:** Clearly label the system as a simulation and avoid
  representing it as the thoughts or statements of a real person.

## Reproducibility

`src/config.py` sets `SEED = 42` and seeds Python and NumPy. Preprocessing and
the baseline contain no random steps.
All paths resolve from the repository root, so no manual path edits are needed.

