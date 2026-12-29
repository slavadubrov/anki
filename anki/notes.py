"""What a note contains, and the model call that writes notes."""

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

MODEL = "gpt-6-luna"

# The model also gets the description of each field below.
INSTRUCTIONS = """You are a German teacher. The user sends vocabulary notes, often with a
translation into another language.

Return one note for each German word or phrase, in the order of the text. Keep a phrase in
one piece, for example "noch einmal". Do not add words that are not in the text."""


class Note(BaseModel):
    """One German word with everything that its two flashcards show."""

    german_word: str = Field(
        min_length=1,
        description="The word or phrase. A noun gets its article, also when the text has none.",
    )
    translation: str = Field(description="The closest English word or phrase.")
    german_sentence: str = Field(
        description="One simple German sentence on level B1 with this word."
    )
    english_sentence: str = Field(description="The same sentence in simple English.")
    other_forms: str = Field(
        description="Verb: Präteritum and Perfekt. Noun: plural. Any other word: empty."
    )


class Notes(BaseModel):
    """The complete answer of the model."""

    notes: list[Note]


def write_notes(text: str, model: str = MODEL) -> list[Note]:
    """Turn vocabulary notes into complete notes with one paid model call."""
    chat = ChatOpenAI(model=model).with_structured_output(Notes)
    answer = chat.invoke([("system", INSTRUCTIONS), ("user", text)])
    return Notes.model_validate(answer).notes
