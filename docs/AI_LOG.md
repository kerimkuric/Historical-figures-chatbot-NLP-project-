
# AI Assistance Log

Use this table for course disclosure of AI-assisted work. Add one row for every
significant AI tool interaction. Use placeholders rather than private student
details.

| Date | Member | Tool | Where | How | Result |
|---|---|---|---|---|---|
| 2026-11-21 | Student Kerim | GitHub Copilot | Project setup and source files under `src/`, `data/`, and `docs/` | Requested generation of the M3 preprocessing, EDA, TF-IDF baseline, test set, and documentation deliverables. | Accepted after review and revisions to project paths, split counts, and privacy-safe placeholders. |
| 2026-11-22 | Student Kerim | GitHub Copilot | `data/processed/team_test_set.json` and `src/eda.py` | Requested custom evaluation prompts, expected answers, persona traits, and an example of adding another test case. | Accepted after changing it to privacy-safe placeholder records and JSON-compatible examples. |
| 2026-12-27 | Student Kerim | Claude Code (Claude Opus 5.6) | `data/raw/` | Asked for a project plan based on the course brief, then for source texts with checked licenses. Claude compared the old sample quotes with two translations, downloaded three sources and wrote `SOURCES.md`. | Old sample quotes removed; three sources added. |
| 2026-12-27 | Student Kerim | Claude Code (Claude Opus 5.6) | `src/`, `tests/`, `README.md` | Claude rewrote the preprocessing to split the three sources into labeled passages, adapted the EDA and the TF-IDF baseline, and wrote tests. | 916 passages, two charts and new baseline results created. |
| 2026-12-27 | Student Kerim | Claude Code (Claude Opus 5.6) | `data/questions/`, `src/baseline.py`, `tests/` | Asked for the test set. Claude drafted the questions, reference answers and source quotes, wrote the checking guide and tests, and connected the baseline to the development questions. | 120 test and 30 development questions drafted; the old 15-item test set was replaced. |

## Disclosure Template For Future AI Logs

```text
Date: YYYY-MM-DD
Member: Student A
Tool: [tool name and version]
Where: [path or command]
How: [brief description of the request]
Result: [accepted/revised/rejected and final code/content]
```
