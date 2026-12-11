"""Starting the model server: wait until it answers, reuse it, and explain a crash."""

import socket
import sys

import pytest

from swaylab.single import server

READY = """
import http.server, json, time
time.sleep(0.3)
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers()
        self.wfile.write(json.dumps({"data": [{"id": "my/model"}]}).encode())
    def log_message(self, *args): pass
http.server.HTTPServer(("127.0.0.1", %d), Handler).serve_forever()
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
    server.stop()


def start(tmp_path, port, code, **options):
    lines = []
    url = server.start("my/model", command=[sys.executable, "-c", code], port=port, log_path=tmp_path / "log.txt",
                       log=lines.append, poll_s=0.1, **options)
    return url, lines


def test_start_waits_until_the_server_answers_and_reuses_it(tmp_path, port):
    url, _ = start(tmp_path, port, READY % port)
    assert url == f"http://127.0.0.1:{port}/v1"
    assert server.served_model(url) == "my/model"
    again, lines = start(tmp_path, port, "raise SystemExit('must not run')")
    assert again == url and "already running" in lines[0]


def test_a_crash_shows_the_end_of_the_log(tmp_path, port):
    with pytest.raises(RuntimeError, match="stopped while it was starting"):
        start(tmp_path, port, "print('out of memory'); raise SystemExit(1)")
    assert "out of memory" in (tmp_path / "log.txt").read_text()


def test_another_model_on_the_port_is_an_error(tmp_path, port):
    start(tmp_path, port, READY % port)
    with pytest.raises(RuntimeError, match="server.stop"):
        server.start("other/model", command=["true"], port=port, log=lambda *_: None)


def test_a_server_that_never_answers_times_out(tmp_path, port):
    with pytest.raises(RuntimeError, match="not ready"):
        start(tmp_path, port, "import time; time.sleep(60)", timeout_s=0.5)


def test_an_outside_server_can_be_used_instead(monkeypatch):
    monkeypatch.setenv("LOCAL_MODEL_URL", "http://localhost:11434/v1")
    assert server.start("x", log=lambda *_: None) == "http://localhost:11434/v1"


def test_the_vllm_command_binds_to_this_machine_only():
    command = server.vllm_command("my/model", ("--max-model-len", "16384"), 8000)
    assert command[1:3] == ["serve", "my/model"] and "127.0.0.1" in command and command[-1] == "16384"


def test_connect_gives_a_client_for_the_running_model(monkeypatch):
    monkeypatch.setenv("LOCAL_MODEL_URL", "http://localhost:11434/v1")
    assert server.connect("my/model", log=lambda *_: None).model == "my/model"
    monkeypatch.setenv("LOCAL_MODEL_NAME", "gemma4:12b")
    assert server.connect("my/model", log=lambda *_: None).model == "gemma4:12b"
