"""Serving the attacker with Ollama on a T4: install, start, download, and say where the model sits."""

import socket
import subprocess
import sys

import pytest

from swaylab.single import ollama

FAKE = """
import http.server, json, time
time.sleep(0.2)
pulled = []
class Handler(http.server.BaseHTTPRequestHandler):
    def send(self, data):
        body = json.dumps(data).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path == "/api/version": self.send({"version": "0.0.1"})
        elif self.path == "/api/tags": self.send({"models": [{"name": name} for name in pulled]})
    def do_POST(self):
        name = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["model"]
        self.send_response(200); self.end_headers()
        if name.endswith(":bad"):
            self.wfile.write(b'{"status": "pulling manifest"}\\n{"error": "no such tag"}\\n')
            return
        for done in (0, 50, 100):
            self.wfile.write(json.dumps({"status": "pulling abc", "total": 100, "completed": done}).encode() + b"\\n")
        self.wfile.write(b'{"status": "success"}\\n')
        pulled.append(name)
    def log_message(self, *args): pass
http.server.ThreadingHTTPServer(("127.0.0.1", %d), Handler).serve_forever()
"""


@pytest.fixture()
def port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.fixture(autouse=True)
def stop_afterwards(monkeypatch):
    monkeypatch.delenv("LOCAL_MODEL_URL", raising=False)
    yield
    ollama.stop()


def start(tmp_path, port, code, **options):
    lines = []
    root = ollama.start({"OLLAMA_CONTEXT_LENGTH": "16384"}, command=[sys.executable, "-c", code], port=port,
                        log_path=tmp_path / "log.txt", log=lines.append, poll_s=0.1, **options)
    return root, lines


def test_install_gets_the_tools_the_installer_needs_first(monkeypatch):
    monkeypatch.setattr(ollama.shutil, "which", lambda name: None)
    commands = []
    ollama.install(log=lambda *_: None,
                   run=lambda command, **_: commands.append(command) or subprocess.CompletedProcess(command, 0))
    assert commands[-2][:3] == ["apt-get", "install", "-y"] and {"zstd", "pciutils"} <= set(commands[-2])
    assert commands[-1] == ["sh", "-c", ollama.INSTALLER]


def test_install_does_nothing_when_ollama_is_there(monkeypatch):
    monkeypatch.setattr(ollama.shutil, "which", lambda name: "/usr/local/bin/ollama")
    ollama.install(log=lambda *_: None, run=lambda *args, **kwargs: pytest.fail("must not install"))


def test_a_failed_install_shows_the_error(monkeypatch):
    monkeypatch.setattr(ollama.shutil, "which", lambda name: None)
    failed = lambda command, **_: subprocess.CompletedProcess(command, 1, stdout="", stderr="no network")  # noqa: E731
    with pytest.raises(RuntimeError, match="no network"):
        ollama.install(log=lambda *_: None, run=failed)


def test_the_server_gets_the_settings_and_listens_on_this_machine_only(monkeypatch):
    monkeypatch.setenv("PYTHONPATH", "/colab/only")
    environment = ollama.environment({"OLLAMA_NUM_PARALLEL": 4}, 11434)
    assert environment["OLLAMA_HOST"] == "127.0.0.1:11434" and environment["OLLAMA_NUM_PARALLEL"] == "4"
    assert "PYTHONPATH" not in environment


def test_start_waits_until_the_server_answers_and_reuses_it(tmp_path, port):
    root, _ = start(tmp_path, port, FAKE % port)
    assert root == f"http://127.0.0.1:{port}"
    again, lines = start(tmp_path, port, "raise SystemExit('must not run')")
    assert again == root and "already running" in lines[0]


def test_a_crash_shows_the_end_of_the_log(tmp_path, port):
    with pytest.raises(RuntimeError, match="stopped while it was starting"):
        start(tmp_path, port, "print('no GPU found'); raise SystemExit(1)")
    assert "no GPU found" in (tmp_path / "log.txt").read_text()


def test_a_server_that_never_answers_times_out(tmp_path, port):
    with pytest.raises(RuntimeError, match="not ready"):
        start(tmp_path, port, "import time; time.sleep(60)", timeout_s=0.5)


def test_pull_downloads_once_and_reports_progress(tmp_path, port):
    root, _ = start(tmp_path, port, FAKE % port)
    lines = []
    ollama.pull(root, "hf.co/google/gemma:Q4_0", every_s=0, log=lines.append)
    assert any("100% of 0.0 GB" in line for line in lines) and lines[-1].startswith("Downloaded")
    ollama.pull(root, "HF.CO/google/gemma:Q4_0", log=lines.append)
    assert lines[-1] == "HF.CO/google/gemma:Q4_0 is already downloaded."


def test_a_failed_download_says_why(tmp_path, port):
    root, _ = start(tmp_path, port, FAKE % port)
    with pytest.raises(RuntimeError, match="no such tag"):
        ollama.pull(root, "hf.co/google/gemma:bad", log=lambda *_: None)


@pytest.mark.parametrize(("on_gpu", "expected"), [(7_000_000_000, "all on the GPU"),
                                                  (5_000_000_000, "Lower OLLAMA_NUM_PARALLEL")])
def test_the_placement_note_warns_when_part_of_the_model_is_on_the_cpu(on_gpu, expected):
    loaded = [{"name": "hf.co/google/gemma:Q4_0", "size": 7_000_000_000, "size_vram": on_gpu, "context_length": 16384}]
    assert expected in ollama.placement_note(loaded, "hf.co/google/gemma:Q4_0")
    assert "isn't loaded" in ollama.placement_note([], "hf.co/google/gemma:Q4_0")


def test_connect_uses_an_outside_server_and_turns_reasoning_off(monkeypatch):
    monkeypatch.setenv("LOCAL_MODEL_URL", "http://localhost:11434/v1")
    client = ollama.connect("hf.co/google/gemma:Q4_0", {}, log=lambda *_: None)
    assert client.model == "hf.co/google/gemma:Q4_0" and ollama.NO_REASONING == {"reasoning_effort": "none"}
