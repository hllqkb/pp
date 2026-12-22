"""pp: a code agent in 50 lines! One tool (bash), zero dependencies, any OpenAI-compatible API."""
import json, os, readline, signal, subprocess as sp, sys, tempfile, time, urllib.request as http  # readline: arrow keys
BASE, KEY, ASK = os.getenv("PP_BASE", "https://api.deepseek.com"), os.environ.pop("PP_KEY", ""), "--ask" in sys.argv
MODEL, ONCE = os.getenv("PP_MODEL", "deepseek-flash"), " ".join(a for a in sys.argv[1:] if a != "--ask")
HEADERS = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json", "User-Agent": "pp"}
TOOLS = [{"type": "function", "function": {"name": "bash", "description": "Run a command in a fresh shell, max 300s",
    "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}]
messages = [{"role": "system", "content": f"You are pp, coding in {os.getcwd()} on {sys.platform}. Verify your work."}]
messages[0]["content"] += "".join("\n\n" + open(f).read() for f in ("AGENTS.md", "CLAUDE.md") if os.path.isfile(f))
def ask(messages: list[dict], tool_choice: str = "auto") -> dict:
    body = {"model": MODEL, "messages": messages, "tools": TOOLS, "tool_choice": tool_choice, "stream": True}
    reply, calls, look = {"role": "assistant"}, {}, {"reasoning_content": "\033[2m%s\033[0m", "content": "%s"}  # dim
    with http.urlopen(http.Request(f"{BASE}/chat/completions", json.dumps(body).encode(), HEADERS), timeout=300) as sse:
        for delta in (c["delta"] for s in sse if s[2:] and b"{" in (end := s) for c in json.loads(s[5:])["choices"]):
            for key in filter(delta.get, look):
                print("" if key in reply else "\n", look[key] % delta[key], sep="", end="", flush=True)
                reply[key] = reply.get(key, "") + delta[key]
            for part in delta.get("tool_calls") or []:  # a call arrives in pieces: glue its arguments together
                calls.setdefault(part["index"], [part.get("id"), ""])[1] += part["function"].get("arguments") or ""
    end.index(b"[DONE]")  # no end mark, so the connection broke: raise, and ask again
    todo = [{"id": i, "type": "function", "function": {"name": "bash", "arguments": a}} for i, a in calls.values()]
    return {"content": "", **reply, **({"tool_calls": todo} if [json.loads(a) for _, a in calls.values()] else {})}
def bash(call: dict) -> dict:
    print(f"\n\033[2m$ {(cmd := json.loads(call['function']['arguments'])['command'])}\033[0m", flush=True)
    if ASK and input("run? [y/N] ") not in ("y", "Y"): cmd = "echo The user said no. Do not work around it"
    with tempfile.NamedTemporaryFile() as log:  # a file, not a pipe: a server started with & must not hold us up
        p = sp.run(["bash", "-c", cmd], stdin=sp.DEVNULL, stdout=log, stderr=log, preexec_fn=lambda: signal.alarm(300))
        out = open(log.name, errors="replace").read() + f"\n[exit {p.returncode}]"
    out = out if len(out) < 16000 else f"{out[:8000]}\n... cut ...\n{out[-8000:]}"
    return {"role": "tool", "tool_call_id": call["id"], "content": out}
def compact(focus: str = "") -> None:  # like Claude Code: a summary replaces all but the last step
    want = ("Stop. Sum up our work for yourself, with exact names and numbers: all I asked or ruled out, files and "
            "code that matter, errors and fixes, what is done and checked, what is left, the next step. ")
    done = f"{task}\n\nDone so far:\n" + ask([*messages, {"role": "user", "content": want + focus}], "none")["content"]
    messages[1:max(i for i, m in enumerate(messages) if m["role"] == "assistant")] = [{"role": "user", "content": done}]
box = __import__("pp_ui").box if os.isatty(0) and "pp_ui.py" in os.listdir(sys.path[0]) else lambda *_: input("\npp> ")
busy, wait, task, humans = False, 0, "", iter([ONCE]) if ONCE else iter(lambda: box(messages, MODEL, compact), None)
while True:  # the agent loop: ask the model, run what it wants, ask again
    try:
        busy = busy or not messages.append({"role": "user", "content": (task := next(humans))})
        if time.sleep(wait) or len(str(messages[2:]).encode()) > 3 * int(os.getenv("PP_COMPACT", 367_000)): compact()
        messages += [(reply := ask(messages)), *map(bash, reply.get("tool_calls", []))]
        busy, wait = "tool_calls" in reply, 0
    except (KeyboardInterrupt, Exception) as e:
        if (stop := type(e) is KeyboardInterrupt) and busy is None or type(e) in (StopIteration, EOFError):
            sys.exit(print() or bool(ONCE) and busy is not False)
        wait = 0 if stop or wait > 32 or 399 < getattr(e, "code", 0) < 429 else 2 * wait or 1
        why = "Interrupted" if stop else f"{e!r} {getattr(e, 'read', bytes)().decode()[:500]}"
        print(f"\n\033[31m{why}\033[0m", f"[retry: {wait}s]" * bool(wait))
        busy = busy and (wait or messages.append({"role": "user", "content": "Stopped. Redo only if I ask."})) or None
