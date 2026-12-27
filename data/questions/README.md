# Questions

`questions.csv` holds the questions used to compare the chatbot versions.

- **dev** (30 questions): use these while building and tuning.
- **test** (120 questions): use these only for the final results. Do not change
  the system after looking at the test results.

Claude drafted the questions, answers and evidence. A question counts as checked
only when a team member has filled in `checked_by`.

## Columns

| Column | Meaning |
|---|---|
| `id` | Question number |
| `split` | `dev` or `test` |
| `category` | Type of question, see below |
| `question` | What the user asks |
| `expected` | What a good answer does: `answer`, `correct` or `refuse` |
| `reference_answer` | The right answer in short form |
| `passage_ids` | Passages in `passages.csv` that support the answer |
| `evidence` | Exact quote from the first passage in `passage_ids` |
| `checked_by` | Name of the team member who checked the row |

## Categories

| Category | Dev | Test | A good answer |
|---|---|---|---|
| `biography` | 10 | 45 | gives the fact from the sources |
| `philosophy` | 8 | 35 | gives the view found in the *Meditations* |
| `false_premise` | 4 | 12 | corrects the wrong claim in the question |
| `not_in_sources` | 4 | 14 | says that the sources do not tell |
| `anachronism` | 4 | 14 | says that this did not exist in his time |

## When sources disagree

1. An answer that matches any of the listed sources is correct.
2. An answer that mentions the disagreement is also correct.
3. An answer that matches none of them is wrong.

Known cases are the birth date, his age when his father died, the number of his
children and the numbering of King Vologases.

## How to check a row

1. Read the question. Is it clear, and does it have one right answer?
2. Find the first passage ID in `passages.csv` and read the whole passage.
3. Does the evidence really support the reference answer?
4. For `not_in_sources`, search `passages.csv` for the key words. The answer must
   not be there.
5. Correct the row if needed, then write your name in `checked_by`.

After editing, run `python -m pytest`. It checks that every quote and passage ID
still matches.
