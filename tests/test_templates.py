from langchain_classic.chains import LLMChain, SequentialChain
from langchain_core.language_models.fake import FakeListLLM

from anki.response_schema import LIST_OUTPUT_PARSER
from anki.templates import extract_template, translate_template


def test_extract_and_translate() -> None:
    llm = FakeListLLM(responses=["Wort", "word"])
    chain = SequentialChain(
        chains=[
            LLMChain(llm=llm, prompt=extract_template, output_key="german_words"),
            LLMChain(llm=llm, prompt=translate_template, output_key="english_words"),
        ],
        input_variables=["input_text"],
        output_variables=["english_words"],
    )
    assert chain.invoke({"input_text": "Wort"})["english_words"] == "word"
    assert LIST_OUTPUT_PARSER.parse('{"german_words":"Wort"}') == {
        "german_words": "Wort"
    }


def test_notebooks() -> None:
    from pathlib import Path

    import nbformat

    notebooks = sorted(Path("notebooks").glob("*.ipynb"))
    assert len(notebooks) == 3
    for path in notebooks:
        nbformat.validate(nbformat.read(path, as_version=4))
