# German vocabulary decks for Anki

![Turn German vocabulary into an Anki deck. German words, enrichment, export.](docs/workflow.svg)

## Run offline

Install [uv](https://docs.astral.sh/uv/) and Make. From the repository root, run

```sh
make setup
make test
```

The project defaults to Python 3.14 and also supports 3.12. Tests use temporary SQLite databases, sample cards and a fake language model. They require no API key.

## Create a deck

Run `make run` to open JupyterLab. Start with [0-anki](notebooks/0-anki.ipynb) for a local example. It writes `data/german_vocabulary.db` and `data/german_vocabulary.apkg` under the repository root. Rerunning the save step appends notes to the database and replaces the package. Change `FILE_PATH` before rerunning if you want to keep a separate deck.

The other notebooks send vocabulary to OpenAI. Set `OPENAI_API_KEY` in your shell before starting JupyterLab. Calls may incur charges.

- [1-openai](notebooks/1-openai.ipynb) uses the sample text in `txt_input`.
- [2-openai+anki+preprocess](notebooks/2-openai+anki+preprocess.ipynb) reads `notebooks/data/input.txt`. Create that file with one German term per line. Review the generated entries before saving the deck.

## Development

`make check` runs Ruff, Pyrefly, Skylos and pytest. `make format` formats Python and notebook code. `make lock` refreshes `uv.lock` and exports the runtime packages to `requirements.lock` for pip users.

The project uses the [MIT license](LICENSE).
