#!/usr/bin/env python3
"""pp: a code agent in 50 lines! One tool (bash), zero dependencies, any OpenAI-compatible API."""
import json, os, readline, subprocess, sys, urllib.request as http  # readline gives input() arrow keys and history

BASE, KEY, ASK = os.getenv("PP_BASE", "https://api.deepseek.com"), os.environ.pop("PP_KEY", ""), "--ask" in sys.argv
MODEL, ONCE = os.getenv("PP_MODEL", "deepseek-flash"), " ".join(a for a in sys.argv[1:] if a != "--ask")
HEADERS = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json", "User-Agent": "pp"}
TOOLS = [{"type": "function", "function": {"name": "bash", "description": "Run a command in a fresh shell",
    "parameters": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}]
messages = [{"role": "system", "content": f"You are pp, coding in {os.getcwd()} on {sys.platform}. Verify your work."}]

def ask(messages: list[dict], tool_choice: str = "auto") -> dict:
    body = {"model": MODEL, "messages": messages, "tools": TOOLS, "tool_choice": tool_choice, "stream": True}
    reply, calls, look = {"role": "assistant"}, {}, {"reasoning_content": "\033[2m%s\033[0m", "content": "%s"}  # dim
    with http.urlopen(http.Request(f"{BASE}/chat/completions", json.dumps(body).encode(), HEADERS), timeout=300) as sse:
        for delta in (c["delta"] for line in sse if b"{" in line for c in json.loads(line[5:])["choices"]):
            for key in filter(delta.get, look):
                print("" if key in reply else "\n", look[key] % delta[key], sep="", end="", flush=True)
                reply[key] = reply.get(key, "") + delta[key]
            for part in delta.get("tool_calls") or []:  # a call arrives in pieces: glue its arguments together
                new = {"id": part.get("id"), "type": "function", "function": {"name": "bash", "arguments": ""}}
                calls.setdefault(part["index"], new)["function"]["arguments"] += part["function"].get("arguments") or ""
    return {"content": "", **reply, **({"tool_calls": [*calls.values()]} if calls else {})}

def bash(call: dict) -> dict:
    try:
        print(f"\n\033[2m$ {(command := json.loads(call['function']['arguments'])['command'])}\033[0m")
        if ASK and not (sys.stdin.isatty() and input("run? [y/N] ").strip().lower() == "y"):
            raise PermissionError("the user said no, do not work around it")
        p = subprocess.run(["bash", "-c", command], capture_output=True, stdin=subprocess.DEVNULL, timeout=300)
        out = (p.stdout + p.stderr).decode(errors="replace") + f"\n[exit {p.returncode}]"
    except Exception as e:
        out = f"{type(e).__name__}: {e}"
    out = out if len(out) < 16000 else f"{out[:8000]}\n... cut ...\n{out[-8000:]}"
    return {"role": "tool", "tool_call_id": call["id"], "content": out}

box = __import__("pp_ui").box if os.path.isfile(f"{sys.path[0]}/pp_ui.py") else lambda *_: input("\n\npp> ")  # optional
humans, reply = iter([ONCE]) if ONCE else iter(lambda: box(messages, MODEL), None), {}
while True:  # the agent loop: ask the model, run what it wants, ask again
    try:
        messages += [] if reply.get("tool_calls") else [{"role": "user", "content": (task := next(humans))}]
        if len(str(messages)) > 200_000:  # compaction: keep the task word for word, summarize everything else
            done = ask(messages + [{"role": "user", "content": "Summarize what is done, learned and left."}], "none")
            messages[1:] = [{"role": "user", "content": f"{task}\n\nDone so far, go on:\n{done['content'] or done}"}]
        messages += [(reply := ask(messages)), *map(bash, reply.get("tool_calls", []))]
    except (StopIteration, EOFError):
        sys.exit(print() or bool(ONCE) and not reply)  # 1 if a one-shot run failed
    except (KeyboardInterrupt, Exception) as e:
        print(f"\n{type(e).__name__}: {e}", e.read().decode()[:500] if hasattr(e, "read") else "")
        messages, reply = [*messages, {"role": "user", "content": "Stopped. Redo it only if I ask."}], {}
