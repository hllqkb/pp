"""pp: a code agent in 50 lines! One tool (bash), zero dependencies, any OpenAI-compatible API."""
import json, os, readline, signal, subprocess as sp, sys, tempfile, time, urllib.request as http  # readline: arrow keys
BASE, ONCE = os.getenv("PP_BASE", "https://api.deepseek.com"), " ".join(a for a in sys.argv[1:] if a != "--ask")
H = {"Authorization": "Bearer " + os.environ.pop("PP_KEY", ""), "Content-Type": "application/json", "User-Agent": "pp"}
options = dict(zip(["model", "reasoning_effort"], os.getenv("PP_MODEL", "deepseek-flash").split()), stream=True,
    stream_options={"include_usage": True}, tools=[{"type": "function", "function": {"name": "bash",
    "description": "A fresh shell. Stops after timeout_s seconds, 300 if not set", "parameters": {"type": "object",
    "properties": {"command": {"type": "string"}, "timeout_s": {"type": "integer"}}, "required": ["command"]}}}])
messages = [{"role": "system", "content": f"You are pp, coding in {os.getcwd()} on {sys.platform}. Your chat so far is "
    f"{(CHAT := tempfile.TemporaryDirectory()).name}/chat: edit the JSON to drop what is done, or see an image_url."}]
messages[0]["content"] += "".join("\n\n" + open(f).read() for f in ("AGENTS.md", "CLAUDE.md") if os.path.isfile(f))
def ask(messages: list[dict], tool_choice: str = "auto") -> dict:  # no [DONE] means the line broke: raise, ask again
    raw, data = {}, json.dumps({**options, "messages": messages, "tool_choice": tool_choice}).encode()
    reply, look = {"role": "assistant", "content": ""}, {"reasoning_content": "\033[2m%s\033[0m", "content": "%s"}
    for end in filter(bytes.strip, http.urlopen(http.Request(f"{BASE}/chat/completions", data, H), timeout=300)):
        usage.extend(filter(None, [(chunk := json.loads(end[5:]) if b"{" in end else {}).get("usage")]))
        for delta in (c["delta"] for c in chunk.get("choices", [])):
            for k, t in ((k, delta[k]) for k in look if delta.get(k)):  # thinking is dim
                reply[k] = reply.get(k, "") + (print("\n"[bool(reply.get(k)):] + look[k] % t, end="", flush=True) or t)
            for bit in delta.get("tool_calls") or []:  # a call arrives in pieces: glue its arguments together
                raw.setdefault(bit.pop("index", bit.get("id")), [bit, ""])[1] += bit["function"].get("arguments") or ""
    todo = [{**p, "type": "function", "function": {"name": "bash", "arguments": a}} for p, a in raw.values()]
    return dict(reply, tool_calls=todo) if end.index(b"[DONE]") and [json.loads(a) for _, a in raw.values()] else reply
def bash(call: dict) -> dict:
    cmd, t = (a := json.loads(call["function"]["arguments"]))["command"], int(a.get("timeout_s") or 300)
    f, _ = tempfile.NamedTemporaryFile(), print(f"\n\033[2m$ {cmd}\033[0m", flush=True)  # no pipe: servers hold it open
    if "--ask" in sys.argv and input("run? [y/N] ").lower() != "y": cmd = "echo The user said no. Do not work around it"
    p = sp.run(["bash", "-c", cmd], stdin=sp.DEVNULL, stdout=f, stderr=f, preexec_fn=lambda: signal.alarm(t)).returncode
    s = (s := open(f.name, errors="replace").read())[:8000] + "\n[cut]\n" * (len(s) > 16000) + s[8000:][-8000:]
    return dict(role="tool", tool_call_id=call.get("id"), content=f"{s}\n[exit {p}] turn {len(usage)}, {usage[-1:]}")
def compact(focus: str = "") -> None:  # like Claude Code: a summary replaces all but the last step
    want = "Sum up, exact: goals, ideas, files, fixes, checks, all I said word for word, to do, work now, next step. "
    done = f"{task}\n\nGo on from:\n" + ask([*messages, {"role": "user", "content": want + focus}], "none")["content"]
    messages[1:max(i for i, m in enumerate(messages) if m["role"] == "assistant")] = [{"role": "user", "content": done}]
box = __import__("pp_ui").box if os.isatty(0) and "pp_ui.py" in os.listdir(sys.path[0]) else lambda: input("\npp> ")
busy, wait, task, usage, old, new, you = False, 0, "", [], [], [], iter([ONCE]) if ONCE else iter(box, None)
while True:  # the agent loop: ask the model, run what it wants, ask again
    try:
        busy = busy or not messages.append({"role": "user", "content": (task := next(you))})
        if time.sleep(wait) or len(str(messages[2:]).encode()) > 3 * int(os.getenv("PP_COMPACT", 367_000)): compact()
        reply, _ = ask(messages), json.dump(new := (old := messages[1:]), open(CHAT.name + "/chat", "w"), indent=1)
        messages += [reply, *map(bash, reply.get("tool_calls", []))]
        busy, wait, messages[1:len(old) + 1] = "tool_calls" in reply, 0, (new := json.load(open(CHAT.name + "/chat")))
    except (KeyboardInterrupt, Exception) as e:
        if (stop := type(e) is KeyboardInterrupt) and busy is None or type(e) in (StopIteration, EOFError):
            sys.exit(print() or bool(ONCE) and busy is not False)
        wait = 0 if stop or wait > 32 or (bad := 399 < getattr(e, "code", 0) < 429) and new == old else 2 * wait or 1
        if wait and bad: messages[1:len(new) + 1], new = old + [dict(role="user", content="Undid your edit")], old
        print(f"\n\033[31m{e!r} {getattr(e, 'read', bytes)().decode()[:500]}\033[0m", f"[retry: {wait}s]" * bool(wait))
        busy = busy and (wait or messages.append({"role": "user", "content": "Stopped. Redo only if I ask."})) or None
