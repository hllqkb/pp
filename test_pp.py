"""Runs the real pp.py against a fake API. Usage: python3 test_pp.py"""
import json, os, subprocess, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PP = Path(__file__).resolve().parent / "pp.py"


def calls(*commands: str) -> dict:
    return {"role": "assistant", "content": "", "tool_calls": [{"id": str(i), "type": "function", "function": {
        "name": "bash", "arguments": json.dumps({"command": c})}} for i, c in enumerate(commands)]}


class TestPP(unittest.TestCase):
    def run_pp(self, replies: list, *args: str, stdin: str = "") -> subprocess.CompletedProcess:
        """Serve the replies in order (a dict is a message, a string is an HTTP 429 body) and keep the requests."""
        self.requests: list[dict] = []
        test = self

        class Fake(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                test.requests.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
                reply = replies[len(test.requests) - 1]
                self.send_response(429 if isinstance(reply, str) else 200)
                self.end_headers()
                body = reply if isinstance(reply, str) else json.dumps({"choices": [{"message": reply}]})
                self.wfile.write(body.encode())

            def log_message(self, *args: object) -> None:
                pass

        server = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        env = {**os.environ, "PP_KEY": "secret", "PP_BASE": f"http://127.0.0.1:{server.server_port}", "NO_PROXY": "*"}
        try:
            return subprocess.run([sys.executable, str(PP), *args], input=stdin, env=env, cwd=self.dir,
                                  capture_output=True, text=True, timeout=30)
        finally:
            server.shutdown()
            server.server_close()

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def results(self) -> list[str]:
        return [m["content"] for m in self.requests[-1]["messages"] if m["role"] == "tool"]

    def test_loop(self) -> None:
        done = {"role": "assistant", "content": "all done"}
        p = self.run_pp([calls("echo hi > a", "cat a; exit 3"), done], "-y", "write", "a")
        self.assertEqual((p.returncode, self.results()), (0, ["\n[exit 0]", "hi\n\n[exit 3]"]))
        self.assertIn("all done", p.stdout)
        self.assertEqual(self.requests[0]["messages"][1]["content"], "write a")

    def test_key_is_hidden_and_output_is_cut(self) -> None:
        self.run_pp([calls("echo [$PP_KEY]", "seq 99999"), {"role": "assistant", "content": "ok"}], "-y", "x")
        self.assertIn("[]", self.results()[0])
        self.assertTrue(len(self.results()[1]) < 17000 and "99999\n" in self.results()[1])

    def test_only_y_runs_a_command(self) -> None:
        ok = {"role": "assistant", "content": "ok"}
        p = self.run_pp([calls("touch no", "touch yes"), ok, ok], stdin="go\n\ny\nagain\n")
        self.assertEqual((p.returncode, [f.name for f in self.dir.iterdir()]), (0, ["yes"]))
        self.assertIn("refused", self.results()[0])
        self.assertEqual(len(self.requests), 3)

    def test_no_terminal_means_no_command(self) -> None:
        p = self.run_pp([calls("touch no")], "x")
        self.assertEqual((p.returncode, list(self.dir.iterdir())), (1, []))
        self.assertIn("use -y", p.stderr)

    def test_bad_arguments_and_api_errors(self) -> None:
        bad = calls("x")
        bad["tool_calls"][0]["function"]["arguments"] = "{"
        p = self.run_pp([bad, "over budget"], "-y", "x")
        self.assertEqual(p.returncode, 1)
        self.assertIn("JSONDecodeError", self.results()[0])
        self.assertIn("over budget", p.stdout)


if __name__ == "__main__":
    unittest.main()
