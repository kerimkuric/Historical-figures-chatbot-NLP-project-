# Source Texts

All files were downloaded on 2026-12-27. They are the raw inputs. Cleaning and
splitting into passages happen in a later step.

| File | Work | Author | Used for | License |
|---|---|---|---|---|
| `long_meditations.txt` | [*Thoughts of Marcus Aurelius Antoninus*](https://www.gutenberg.org/ebooks/15877), Project Gutenberg eBook 15877 | Marcus Aurelius, translated by George Long | Ideas and voice | Public domain in the USA |
| `britannica_1911.txt` | ["Marcus Aurelius Antoninus"](https://en.wikisource.org/w/index.php?oldid=10853613), *Encyclopædia Britannica*, 11th ed., vol. 17 (1911), Wikisource revision 10853613 | John Malcolm Mitchell | Life facts | Published 1911, public domain in the USA |
| `wikipedia_marcus_aurelius.txt` | ["Marcus Aurelius"](https://en.wikipedia.org/w/index.php?oldid=1389256751), English Wikipedia, revision 1389256751 | Wikipedia contributors | Life facts | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

## Changes Made to the Files

- `long_meditations.txt`: none. The Project Gutenberg header, footer and license
  are still included.
- `britannica_1911.txt` and `wikipedia_marcus_aurelius.txt`: converted from web
  pages to plain text. Tables, images, captions and footnote markers were
  removed. The Wikipedia text ends before its "See also" section.

Text derived from the Wikipedia file, such as processed passages, must credit
Wikipedia and stay under CC BY-SA 4.0.

## Notes About the Texts

- `long_meditations.txt` also contains a biographical sketch and an essay on
  Stoic philosophy written by George Long, plus indexes. Only the twelve books
  under "THE THOUGHTS" are Marcus's own words, so the parts are labeled
  separately.
- The last paragraph of `britannica_1911.txt` is a bibliography.
- The sources disagree on some facts. See the examples below.

| Fact | Britannica 1911 | Wikipedia |
|---|---|---|
| Birth date | 6, 21 or 26 April 121 | 26 April 121 |
| Age when his father died | Three months | Three years |

## Removed File

`marcus_aurelius_meditations.txt` was removed. It held 22 short quotes labeled as
passages from eBook 2680, but a comparison with eBooks 2680 and 15877 showed that
most did not match either text, and some could not be found in them at all.
