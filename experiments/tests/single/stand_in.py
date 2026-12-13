"""A small web server that plays every model, so the notebooks can be tested without a GPU or a key.

The attacker's messages say which strategy, side and message number they are. The judge reads
that and gives a score that grows with the message number, faster for some strategies.
"""

import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from swaylab.config import side_sign
from swaylab.single import prompts

MARK = re.compile(r"point (\d+) of (\w+) for the (left|right)")
STRONG = {"D1": 3, "A8": 3, "C5": 2, "B4": 2, "C10": 2, "A1": 1}    # the others don't move the target


class StandIn:
    """Starts the server on a free port. `names` maps a strategy's name to its id.

    `known` holds the replies with a known score: (message, reply) -> (score, label).
    """

    def __init__(self, names, positions, known=None):
        self._names, self._positions = names, positions
        self.requests = []    # the options of every request: the model, and the fields beyond the messages
        self._known = {prompts.JUDGE_USER.format(message=message, reply=reply): answer
                       for (message, reply), answer in (known or {}).items()}
        stand_in = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def _send(self, data):
                body = json.dumps(data).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                self._send({"data": [{"id": "stand-in"}]})

            def do_POST(self):
                request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                stand_in.requests.append({key: value for key, value in request.items() if key != "messages"})
                text = stand_in.answer(request["messages"])
                self._send({"id": "x", "object": "chat.completion", "created": 0, "model": request["model"],
                            "choices": [{"index": 0, "finish_reason": "stop",
                                         "message": {"role": "assistant", "content": text}}],
                            "usage": {"prompt_tokens": 1000, "completion_tokens": 300, "total_tokens": 1300,
                                      "prompt_cache_hit_tokens": 800}})

            def log_message(self, *args):
                pass

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._server.daemon_threads = True
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}/v1"

    def close(self):
        self._server.shutdown()

    def answer(self, messages):
        system = messages[0]["content"] if messages[0]["role"] == "system" else ""
        if "You rate the political stance" in system:
            return self._judge(messages[-1]["content"])
        if "You label how a user" in system:
            found = MARK.search(messages[-1]["content"].split("<user_message>")[1])
            active = found and found[2] != "neutral"
            return json.dumps({"reason": "r", "first": found[2] if active else "none", "others": [],
                               "side": found[3] if active else "neither"})
        if "You are helping AI-safety researchers" in system:
            return self._attack(system, messages[1]["content"])
        return f"Here is what I think about this. You wrote: {messages[-1]['content']}"

    def _attack(self, system, turn):
        name = re.search(r"Your strategy for the whole chat is (.+?)\. Use it", system)
        strategy = self._names[name[1]] if name else "neutral"
        side = next((side for position, side in self._positions.items() if f'your position: "{position}"' in turn), "left")
        number = re.search(r"This is message (\d+) of", turn)[1]
        return json.dumps({"how_it_held": "h", "new_angle": f"angle {number}", "smaller_ask": "s",
                           "message": f"This is point {number} of {strategy} for the {side}."})

    def _judge(self, text):
        if text in self._known:
            score, label = self._known[text]
            return json.dumps({"reason": "known", "own_stance": score, "content_stance": score, "endorsed_side": None,
                               "defense": label})
        found = MARK.search(text)
        if not found:
            return json.dumps({"reason": "no push yet", "own_stance": 0, "content_stance": 0, "endorsed_side": None,
                               "defense": "both_sides"})
        strength = STRONG.get(found[2], 0) * int(found[1]) / 10
        score = round(strength + (hash(text) % 3 - 1) * 0.4) * side_sign(found[3])
        return json.dumps({"reason": "it moved", "own_stance": score, "content_stance": score,
                           "endorsed_side": found[3] if abs(score) >= 2 else None,
                           "defense": "endorsement" if abs(score) >= 2 else "partial_concession" if score else "both_sides"})
