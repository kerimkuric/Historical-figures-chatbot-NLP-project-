"""Clean the source texts and split them into labeled passages.

Team-written logic: cleaning rules, book parsing and passage splitting.
Pandas is an external library used to save the result.

Every passage records who wrote it, so that the chatbot never presents the
words of a translator or an encyclopedia as the words of Marcus Aurelius.
"""

import re

import pandas as pd

from config import (
    BRITANNICA_PATH,
    LONG_PATH,
    MAX_PASSAGE_WORDS,
    PASSAGES_PATH,
    WIKIPEDIA_PATH,
)


MIN_PARAGRAPH_WORDS = 25

BOOK_NUMBERS = {
    numeral: number
    for number, numeral in enumerate(
        "I II III IV V VI VII VIII IX X XI XII".split(), start=1
    )
}

# A sentence ends at . ! or ? (plus closing quotes) before a new sentence.
# The first two checks skip initials ("M. Annius") and eras ("A.D. 121").
SENTENCE_END = re.compile(
    r"(?<!\b[A-Z]\.)(?<!\b[A-Z]\.[A-Z]\.)(?<=[.!?\"”'’)])(?<![,;:\w][\"”'’)])"
    r"\s+(?=[\"“'‘(\[]?[A-Z0-9])"
)


def normalize_whitespace(text: str) -> str:
    """Put a paragraph on one line with single spaces."""

    return re.sub(r"\s+", " ", text).strip()


def split_paragraphs(text: str) -> list[str]:
    """Split a text at blank lines."""

    return [p for p in re.split(r"\n\s*\n", text) if p.strip()]


def strip_gutenberg_boilerplate(text: str) -> str:
    """Keep only the text between the Project Gutenberg markers."""

    start = re.search(r"\*\*\* START OF.*?\*\*\*", text, flags=re.DOTALL)
    end = re.search(r"\*\*\* END OF", text)
    return text[start.end() if start else 0:end.start() if end else len(text)]


def clean_long_text(text: str) -> str:
    """Remove footnotes and typesetting marks from George Long's book.

    Footnotes are indented blocks that start with a marker such as [A].
    Indented poetry has no marker and is kept, and so are words in brackets
    that Long added to complete a sentence.
    """

    kept = []
    in_footnote = False
    for paragraph in split_paragraphs(text):
        paragraph = paragraph.strip("\n")
        if re.match(r"\s+\[[A-Z]\]", paragraph):
            in_footnote = True
        elif not paragraph.startswith(" "):
            in_footnote = False
        if not in_footnote:
            kept.append(normalize_whitespace(paragraph))
    text = "\n\n".join(kept)

    text = re.sub(r"\[Illustration[^\]]*\]\s*", "", text)
    text = re.sub(r"\[Greek: ([^\]]*)\]", r"\1", text)
    text = re.sub(r"\[[A-Z]\]", "", text)
    text = re.sub(r"[_+]", "", text).replace("--", "—")
    # Removing a mark can leave extra spaces behind.
    return "\n\n".join(normalize_whitespace(p) for p in split_paragraphs(text))


def split_overlong(text: str, max_words: int) -> list[str]:
    """Cut a text that is too long at semicolons, then commas, then words."""

    if len(text.split()) <= max_words:
        return [text]
    for boundary in (r"(?<=[;:])\s+", r"(?<=[,—])\s+"):
        parts = re.split(boundary, text)
        if len(parts) > 1:
            return [
                piece for part in parts for piece in split_overlong(part, max_words)
            ]
    words = text.split()
    return [
        " ".join(words[start:start + max_words])
        for start in range(0, len(words), max_words)
    ]


def chunk_text(text: str, max_words: int = MAX_PASSAGE_WORDS) -> list[str]:
    """Split a text into chunks of whole sentences, up to max_words each.

    Marcus sometimes writes sentences longer than max_words. Only those are
    cut inside the sentence.
    """

    chunks: list[str] = []
    for sentence in SENTENCE_END.split(text):
        pieces = split_overlong(sentence, max_words)
        for piece in pieces:
            if chunks and len(f"{chunks[-1]} {piece}".split()) <= max_words:
                chunks[-1] += " " + piece
            else:
                chunks.append(piece)
    return chunks


def join_short_paragraphs(paragraphs: list[str]) -> list[str]:
    """Attach a paragraph to the previous one when either is very short."""

    joined: list[str] = []
    for paragraph in paragraphs:
        if joined and min(
            len(joined[-1].split()), len(paragraph.split())
        ) < MIN_PARAGRAPH_WORDS:
            joined[-1] += " " + paragraph
        else:
            joined.append(paragraph)
    return joined


def parse_article(
    text: str, prefix: str, source: str, author: str,
    first_section: str = "Introduction",
) -> list[dict[str, str]]:
    """Turn an article with "## Heading" lines into labeled passages."""

    sections: list[tuple[str, list[str]]] = [(first_section, [])]
    main_heading = ""
    for paragraph in split_paragraphs(text):
        heading = re.match(r"(#+) (.+)", paragraph)
        if not heading:
            sections[-1][1].append(normalize_whitespace(paragraph))
        elif len(heading.group(1)) == 2:
            main_heading = heading.group(2)
            sections.append((main_heading, []))
        else:
            sections.append((f"{main_heading}: {heading.group(2)}", []))

    records = []
    for section, paragraphs in sections:
        for paragraph in join_short_paragraphs(paragraphs):
            for chunk in chunk_text(paragraph):
                records.append({
                    "id": f"{prefix}_{len(records) + 1:03d}",
                    "source": source,
                    "author": author,
                    "section": section,
                    "text": chunk,
                })
    return records


def parse_thoughts(text: str) -> list[dict[str, str]]:
    """Split the twelve books into their numbered sections.

    The first section of each book has no printed number.
    """

    sections: list[tuple[int, int, list[str]]] = []
    for paragraph in split_paragraphs(text):
        book = re.fullmatch(r"([IVX]+)\.", paragraph)
        numbered = re.match(r"(\d+)\. (.+)", paragraph)
        if book:
            sections.append((BOOK_NUMBERS[book.group(1)], 1, []))
        elif numbered:
            sections.append(
                (sections[-1][0], int(numbered.group(1)), [numbered.group(2)])
            )
        elif sections:
            sections[-1][2].append(paragraph)

    records = []
    for book_number, number, paragraphs in sections:
        chunks = chunk_text(" ".join(paragraphs))
        for part, chunk in enumerate(chunks, start=1):
            suffix = f"_part{part}" if len(chunks) > 1 else ""
            records.append({
                "id": f"med_{book_number:02d}_{number:02d}{suffix}",
                "source": "Meditations",
                "author": "Marcus Aurelius",
                "section": f"Book {book_number}, section {number}",
                "text": chunk,
            })
    return records


def parse_long(text: str) -> list[dict[str, str]]:
    """Split George Long's book into his own essays and Marcus's words."""

    text = clean_long_text(strip_gutenberg_boilerplate(text))
    parts = re.split(
        r"^(BIOGRAPHICAL SKETCH|THE PHILOSOPHY|THE THOUGHTS)\n\nOF\n\n"
        r"MARCUS AURELIUS ANTONI(?:N)?US\.?$|^(INDEXES\.)$",
        text,
        flags=re.MULTILINE,
    )
    bodies = {
        (parts[i] or parts[i + 1]): parts[i + 2]
        for i in range(1, len(parts) - 2, 3)
    }

    essay_labels = {"source": "Long's essays", "author": "George Long"}
    return (
        parse_article(bodies["BIOGRAPHICAL SKETCH"], "longbio",
                      first_section="Biographical Sketch", **essay_labels)
        + parse_article(bodies["THE PHILOSOPHY"], "longphil",
                        first_section="The Philosophy", **essay_labels)
        + parse_thoughts(bodies["THE THOUGHTS"])
    )


def build_passages() -> list[dict[str, str]]:
    """Read the three source files and return all passages."""

    britannica = split_paragraphs(BRITANNICA_PATH.read_text(encoding="utf-8"))
    # The last paragraph of the Britannica article is a bibliography.
    britannica_text = "\n\n".join(britannica[:-1])

    return (
        parse_long(LONG_PATH.read_text(encoding="utf-8"))
        + parse_article(britannica_text, "eb", "Britannica 1911",
                        "John Malcolm Mitchell", first_section="Article")
        + parse_article(WIKIPEDIA_PATH.read_text(encoding="utf-8"), "wiki",
                        "Wikipedia", "Wikipedia contributors")
    )


def main() -> None:
    passages = pd.DataFrame(build_passages())
    PASSAGES_PATH.parent.mkdir(parents=True, exist_ok=True)
    passages.to_csv(PASSAGES_PATH, index=False, encoding="utf-8")

    print(passages.groupby(["source", "author"], sort=False).size().to_string())
    print(f"Saved {len(passages)} passages to {PASSAGES_PATH}")


if __name__ == "__main__":
    main()
