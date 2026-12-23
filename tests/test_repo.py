"""Runs with no keys and no network. The model, the search and the mail server are replaced."""
import importlib
import json
import re
import runpy
import shutil
import smtplib
import socket
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
CH = ROOT / "chapters"
N8N = sorted(CH.rglob("n8n-*.json"))
MODULES = ("agent", "memory", "email_tool", "server", "pipeline", "faq", "helpers")


class Reply:
    def __init__(self, text):
        self.text = text


@pytest.fixture(autouse=True)
def offline(monkeypatch, tmp_path):
    """Placeholder keys, an empty folder to work in, and no way out."""
    from chromadb.api.shared_system_client import SharedSystemClient
    from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2

    # Chroma keeps one client per path, and ./chroma_data is a new folder in every test
    SharedSystemClient.clear_system_cache()

    for name in ("OPENAI_API_KEY", "TAVILY_API_KEY"):
        monkeypatch.setenv(name, "placeholder")
    monkeypatch.chdir(tmp_path)

    def blocked(self, address):
        raise OSError(f"the tests tried to reach {address}")

    monkeypatch.setattr(socket.socket, "connect", blocked)

    # Chroma's own model is an 80 MB download. Counting words is enough here.
    def by_words(self, input):
        rows = []
        for text in input:
            row = [0.01] * 512
            for word in re.findall(r"[a-z]+", text.lower()):
                row[sum(map(ord, word)) * len(word) % 512] += 1.0
            rows.append(row)
        return rows

    monkeypatch.setattr(ONNXMiniLM_L6_V2, "__call__", by_words)


@pytest.fixture
def load(monkeypatch):
    def _load(folder, name):
        for module in MODULES:
            sys.modules.pop(module, None)
        monkeypatch.syspath_prepend(str(CH / folder))
        return importlib.import_module(name)

    return _load


def test_chapter_5_page_limits(load, monkeypatch):
    from fastapi.testclient import TestClient

    server = load("05-put-it-online", "server")
    monkeypatch.setattr(server, "research", lambda t: "# Hi\n\n<script>x</script>")
    client = TestClient(server.app)
    assert client.get("/").status_code == 200
    page = client.get("/research", params={"topic": "a" * 500})
    assert page.status_code == 200
    assert "<h1>Hi</h1>" in page.text and "<script>" not in page.text
    assert client.get("/research", params={"topic": "a" * 501}).status_code == 400
    codes = [client.get("/research?topic=").status_code for _ in range(9)]
    assert codes == [400] * 8 + [429]


def test_chapter_6_helpers(load, monkeypatch):
    helpers = load("06-make-it-reliable", "helpers")
    waits, tries = [], []
    monkeypatch.setattr(helpers.time, "sleep", waits.append)

    def flaky():
        tries.append(1)
        if len(tries) < 3:
            raise RuntimeError("busy")
        return "ok"

    assert helpers.call_with_retry(flaky) == "ok" and waits == [1, 2]
    fenced = 'Here you go:\n```json\n{"price": 4}\n```'
    assert helpers.parse_json_response(fenced) == {"price": 4}
    assert helpers.parse_json_response("no json") is None


def test_chapter_7_remembers(load, monkeypatch, tmp_path):
    agent = load("07-add-memory-and-email/server", "agent")
    prompts = []

    class Fake:
        def invoke(self, request):
            prompts.append(request["messages"][0]["content"])
            report = agent.ResearchReport(
                title="Bakeries", summary="Agents for bakeries.",
                key_findings=["one"], sources=[], confidence="low",
            )
            return {"messages": [], "structured_response": report}

    monkeypatch.setattr(agent, "agent", Fake())
    agent.research("agents for bakeries")
    agent.research("agents for bakeries")
    assert "from memory" not in prompts[0] and "from memory" in prompts[1]
    assert (tmp_path / "agents_for_bakeries_report.md").exists()


def test_chapter_7_failed_email_does_not_stop_the_run(load, monkeypatch):
    mail = load("07-add-memory-and-email", "email_tool")
    message = {"to": "a@example.com", "subject": "s", "body": "b"}
    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert "chose not to send" in mail.send_email.invoke(message)

    monkeypatch.setattr("builtins.input", lambda _: "y")
    monkeypatch.delenv("EMAIL_FROM", raising=False)
    assert "was not sent" in mail.send_email.invoke(message)

    def refuse(*args):
        raise smtplib.SMTPAuthenticationError(535, b"bad password")

    monkeypatch.setenv("EMAIL_FROM", "you@gmail.com")
    monkeypatch.setattr(smtplib, "SMTP", refuse)
    assert "was not sent" in mail.send_email.invoke(message)


@pytest.mark.parametrize("answer, rounds", [("APPROVED", 0), ("Too long.", 2)])
def test_chapter_8_team_stops(load, monkeypatch, answer, rounds):
    team = load("08-build-a-team", "pipeline")

    class Research:
        def invoke(self, request):
            return {"messages": [Reply("facts")]}

    class Model:
        def invoke(self, prompt):
            return Reply(answer if "Draft:" in str(prompt) else "a draft")

    monkeypatch.setattr(team, "research_agent", Research())
    monkeypatch.setattr(team, "llm", Model())
    result = team.pipeline.invoke({"topic": "coffee"})
    assert result["revisions"] == rounds and result["draft"]


@pytest.mark.parametrize("script, line", [
    ("test_tool.py", "not on the approved list"),
    ("test_clients.py", "PASS"),
])
def test_chapter_10_checks(load, capsys, script, line):
    load("10-check-before-launch", "memory")
    runpy.run_path(str(CH / "10-check-before-launch" / script))
    assert line in capsys.readouterr().out


def test_chapter_11_faq_follows_the_file(load, tmp_path):
    folder = "11-build-your-portfolio/support-agent"
    shutil.copy(CH / folder / "faq.csv", tmp_path)
    faq = load(folder, "faq")
    assert faq.faq.count() == 8
    assert "$25" in faq.search_faq.invoke({"question": "Do you deliver?"})
    Path("faq.csv").write_text("question,answer\nOpen on Sunday?,No.\n")
    assert faq.load_faq().count() == 1


@pytest.mark.parametrize("path", N8N, ids=lambda p: p.stem)
def test_n8n_file(path):
    flow = json.loads(path.read_text(encoding="utf-8"))
    names = {node["name"] for node in flow["nodes"]}
    for source, kinds in flow["connections"].items():
        targets = [t["node"] for kind in kinds.values() for out in kind for t in out]
        assert source in names and set(targets) <= names
    assert not flow["active"] and not flow["pinData"]
    for node in flow["nodes"]:
        assert "credentials" not in node
        if node["type"].endswith("lmChatOpenAi"):
            assert node["parameters"]["model"]["value"] == "gpt-6-luna"
        if node["type"].endswith("tavilyTool"):
            assert node["parameters"]["searchDepth"] == "basic"


def body(path):
    """A file without its first line, which says what this copy is for."""
    return path.read_text(encoding="utf-8").split("\n", 1)[1]


COPIES = {
    "agent": ["04-build-your-first-agent/agent.py", "05-put-it-online/agent.py"],
    "server": ["05-put-it-online/server.py", "07-add-memory-and-email/server/server.py"],
    "memory": sorted(str(p.relative_to(CH)) for p in CH.rglob("memory.py")),
    "pipeline": sorted(str(p.relative_to(CH)) for p in CH.rglob("pipeline.py")),
}


@pytest.mark.parametrize("name", COPIES)
def test_copies_stay_the_same(name):
    same = len({body(CH / copy) for copy in COPIES[name]}) == 1
    assert same, "make the same change in: " + ", ".join(COPIES[name])


def test_every_folder_you_deploy():
    folders = [p.parent for p in CH.rglob("Procfile")]
    assert len(folders) == 4
    for folder in folders:
        ignored = (folder / ".gitignore").read_text().split()
        assert {".env", "*_report.md"} <= set(ignored), folder
        wanted = set((folder / "requirements.txt").read_text().split())
        assert wanted <= set((ROOT / "requirements.txt").read_text().split())
