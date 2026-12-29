"""A deck of German words: the notes are rows in SQLite, the flashcards an .apkg file."""

import sqlite3
from collections.abc import Iterable
from contextlib import closing
from html import escape
from pathlib import Path

import genanki

from anki.notes import Note

# Anki recognises a deck and a note type by its number. Do not change them: Anki would
# then add a second deck and keep the old cards next to the new ones.
DECK_ID = 1_520_884_367
NOTE_TYPE_ID = 1_873_306_914

GERMAN = (
    "{{German Word}}<br><br>{{German Sentence}}"
    "{{#Other Forms}}<br><br><b>Other forms:</b> {{Other Forms}}{{/Other Forms}}"
)
ENGLISH = "{{Translation}}<br><br>{{English Sentence}}"
BACK = '{{FrontSide}}<hr id="answer">'

COLUMNS = tuple(Note.model_fields)

NOTE_TYPE = genanki.Model(
    NOTE_TYPE_ID,
    "German word",
    fields=[{"name": column.replace("_", " ").title()} for column in COLUMNS],
    templates=[
        {"name": "German to English", "qfmt": GERMAN, "afmt": BACK + ENGLISH},
        {"name": "English to German", "qfmt": ENGLISH, "afmt": BACK + GERMAN},
    ],
)

CREATE = f"""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY,
    {", ".join(f"{column} TEXT NOT NULL" for column in COLUMNS)}
)"""
INSERT = f"""
INSERT INTO notes ({", ".join(COLUMNS)})
SELECT {", ".join(f":{column}" for column in COLUMNS)}
WHERE NOT EXISTS (SELECT 1 FROM notes WHERE german_word = :german_word)"""
SELECT = f"SELECT {', '.join(COLUMNS)} FROM notes ORDER BY id"


class GermanDeck:
    def __init__(self, path: str | Path) -> None:
        """Open or create a deck. "data/german" means data/german.db and data/german.apkg."""
        self.db_path = Path(path).with_suffix(".db")
        self.apkg_path = Path(path).with_suffix(".apkg")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db_path)) as db:
            db.execute(CREATE)

    def add(self, notes: Iterable[Note]) -> int:
        """Store the notes and return how many are new. A known word stays as it is."""
        with closing(sqlite3.connect(self.db_path)) as db, db:
            return sum(db.execute(INSERT, note.model_dump()).rowcount for note in notes)

    def notes(self) -> list[Note]:
        with closing(sqlite3.connect(self.db_path)) as db:
            rows = db.execute(SELECT).fetchall()
        return [Note(**dict(zip(COLUMNS, row, strict=True))) for row in rows]

    def export(self) -> Path:
        """Write two flashcards for every stored note. Open the file in Anki."""
        deck = genanki.Deck(DECK_ID, "German Vocabulary")
        for note in self.notes():
            fields = [
                escape(value, quote=False) for value in note.model_dump().values()
            ]
            deck.add_note(genanki.Note(model=NOTE_TYPE, fields=fields))
        genanki.Package(deck).write_to_file(self.apkg_path)
        return self.apkg_path
