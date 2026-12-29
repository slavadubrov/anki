# German words to Anki

Turn a list of German words into an [Anki](https://apps.ankiweb.net/) deck. Every word gets a translation, an example
sentence and two flashcards. You can write the notes yourself or let a language model write them.

For any other document, and for a command line, see [anything2anki](https://github.com/slavadubrov/anything2anki).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/one-note-two-cards.dark.svg">
  <img alt="The note for vereinbaren becomes two cards: one asks for the English word, the other for the German word" src="docs/diagrams/one-note-two-cards.svg" width="840">
</picture>

## Make the example deck

You need [uv](https://docs.astral.sh/uv/) and Make. This part needs no API key.

```bash
git clone https://github.com/slavadubrov/anki
cd anki
make setup
make run
```

`make run` opens JupyterLab. Open [`0-anki.ipynb`](notebooks/0-anki.ipynb) and run all cells. They write
`data/german_vocabulary.apkg` with two notes and four cards. Open this file in Anki with *File, Import*.

## Let a model write the notes

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/diagrams/one-call.dark.svg">
  <img alt="One call to gpt-6-luna turns the word Mädchen into a note with article, translation, two sentences and plural" src="docs/diagrams/one-call.svg" width="840">
</picture>

1. Put `OPENAI_API_KEY=…` into a file `.env` in this folder.
2. Open [`1-openai.ipynb`](notebooks/1-openai.ipynb) and paste your words into `text`. Any format works, also with
   translations into another language.
3. Run the cells one by one. The second one makes a single paid call and prints the notes. Correct or remove wrong notes, then
   run the last cell.

The deck grows with every run: the notes stay in `data/german_vocabulary.db`, and each export contains all of them. A word that
is already in the deck is skipped. To start again, delete the files in `data/`.

## Change it

| You want | Change |
| --- | --- |
| other sentences or another level | the field descriptions in [`anki/notes.py`](anki/notes.py): the model gets them with your text |
| another OpenAI model | `write_notes(text, model="…")` |
| other text on the cards | the templates `GERMAN` and `ENGLISH` in [`anki/deck.py`](anki/deck.py) |

## Development

`make check` runs Ruff, Pyrefly, Skylos and the tests. The tests run both notebooks; a small local server answers in place of
OpenAI. `make help` lists all targets. The project supports Python 3.12 and later; 3.14 is the default.

[MIT license](LICENSE)
