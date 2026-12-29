"""Run the notebooks in a temporary folder. The model call goes to a fake server."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from threading import Thread

import pytest

from anki import GermanDeck

ANSWER = {
    "notes": [
        {
            "german_word": "leihen",
            "translation": "to lend",
            "german_sentence": "Kannst du mir dein Buch leihen?",
            "english_sentence": "Can you lend me your book?",
            "other_forms": "lieh, hat geliehen",
        }
    ]
}


@pytest.fixture
def requests(monkeypatch):
    """Answer like the OpenAI API and remember the requests."""
    received = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            size = int(self.headers["Content-Length"])
            received.append(json.loads(self.rfile.read(size)))
            message = {"role": "assistant", "content": json.dumps(ANSWER)}
            choice = {"index": 0, "finish_reason": "stop", "message": message}
            body = {
                "id": "1",
                "object": "chat.completion",
                "created": 0,
                "model": "fake",
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body | {"choices": [choice]}).encode())

        def log_message(self, format, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OPENAI_API_KEY", "not-a-key")
    monkeypatch.setenv("OPENAI_BASE_URL", f"http://127.0.0.1:{server.server_port}")
    yield received
    server.shutdown()
    server.server_close()


def run(name, tmp_path, monkeypatch):
    notebook = json.loads(Path("notebooks", name).read_text(encoding="utf-8"))
    code = ["".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code"]
    (tmp_path / "notebooks").mkdir()
    monkeypatch.chdir(tmp_path / "notebooks")
    exec("\n".join(code), {})
    deck = GermanDeck(tmp_path / "data/german_vocabulary")
    assert deck.apkg_path.exists()
    return [note.german_word for note in deck.notes()]


def test_the_notebook_without_a_model(requests, tmp_path, monkeypatch):
    words = run("0-anki.ipynb", tmp_path, monkeypatch)
    assert words == ["vereinbaren", "das Mädchen"]
    assert requests == []


def test_the_notebook_with_a_model(requests, tmp_path, monkeypatch):
    assert run("1-openai.ipynb", tmp_path, monkeypatch) == ["leihen"]
    (request,) = requests  # one call for the whole list
    assert "leihen - давать взаймы" in request["messages"][1]["content"]
    # The model must return the five fields and gets their descriptions.
    schema = request["response_format"]["json_schema"]
    assert schema["strict"] is True
    fields = schema["schema"]["$defs"]["Note"]["properties"]
    assert list(fields) == list(ANSWER["notes"][0])
    assert "Präteritum" in fields["other_forms"]["description"]
