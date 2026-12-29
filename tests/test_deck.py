"""Read the written deck the way Anki does: a zip file with an SQLite database."""

import json
import sqlite3
from contextlib import closing
from zipfile import ZipFile

import pytest
from pydantic import ValidationError

from anki import GermanDeck, Note

AGREE = Note(
    german_word="vereinbaren",
    translation="to agree",
    german_sentence="Wir haben ein Treffen vereinbart.",
    english_sentence="We agreed on a meeting.",
    other_forms="vereinbarte, hat vereinbart",
)
FAST = Note(
    german_word="schnell",
    translation="fast",
    german_sentence="Der Zug ist schnell.",
    english_sentence="The train is fast.",
    other_forms="",
)


def read_package(path, folder):
    """Return the rows of the notes, the number of cards and the note type."""
    with ZipFile(path) as package:
        package.extract("collection.anki2", folder)
    with closing(sqlite3.connect(folder / "collection.anki2")) as anki:
        notes = [row[0].split("\x1f") for row in anki.execute("SELECT flds FROM notes")]
        cards = anki.execute("SELECT count(*) FROM cards").fetchone()[0]
        (note_type,) = json.loads(
            anki.execute("SELECT models FROM col").fetchone()[0]
        ).values()
    return notes, cards, note_type


def test_each_note_becomes_two_cards(tmp_path):
    deck = GermanDeck(tmp_path / "german")
    assert deck.add([AGREE, FAST]) == 2
    notes, cards, note_type = read_package(deck.export(), tmp_path)
    assert notes == [list(note.model_dump().values()) for note in (AGREE, FAST)]
    assert cards == 4
    front, back = (note_type["tmpls"][0][side] for side in ("qfmt", "afmt"))
    assert "{{German Word}}" in front and "{{Translation}}" not in front
    assert "{{Translation}}" in back


def test_a_known_word_is_not_added_again(tmp_path):
    deck = GermanDeck(tmp_path / "german")
    other_sentence = AGREE.model_copy(
        update={"german_sentence": "Vereinbaren wir das."}
    )
    assert deck.add([AGREE]) == 1
    assert deck.add([other_sentence, FAST]) == 1
    # A new object reads the same file, as the next run of a notebook does.
    assert GermanDeck(tmp_path / "german").notes() == [AGREE, FAST]


def test_a_failed_insert_stores_nothing(tmp_path):
    deck = GermanDeck(tmp_path / "german")
    broken = AGREE.model_copy(update={"translation": None})
    with pytest.raises(sqlite3.IntegrityError):
        deck.add([FAST, broken])
    assert deck.notes() == []


def test_signs_with_a_meaning_in_html_survive(tmp_path):
    deck = GermanDeck(tmp_path / "german")
    deck.add([AGREE.model_copy(update={"translation": "a < b & c"})])
    notes, _, _ = read_package(deck.export(), tmp_path)
    assert notes[0][1] == "a &lt; b &amp; c"


def test_a_note_needs_a_word():
    with pytest.raises(ValidationError):
        Note(**AGREE.model_dump() | {"german_word": ""})
