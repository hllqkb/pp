"""What the installed command pp does: start pp.py, the 50 lines, as they are. For scripts, it also knows --json."""
from __future__ import annotations
import ast, contextlib, glob, json, os, re, subprocess, sys, time

PP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pp.py")

def prompts() -> dict[str, str]:
    """Your own commands: /review says what is in ~/.pp/prompts/review.md, or in .pp/prompts of this folder."""
    found = {}
    for folder in (os.path.expanduser("~/.pp"), ".pp"):
        for file in sorted(glob.glob(f"{glob.escape(folder)}/prompts/*.md")):
            name = "/" + os.path.basename(file)[:-3]
            with contextlib.suppress(OSError), open(file, errors="replace") as f:
                if (text := f.read().strip()) and not re.search(r"\s", name):
                    found[name] = text
    return found

def gist(prompt: str) -> str:
    """One line for the menu: the description at the top, or else how the prompt starts."""
    head, body = split(prompt)
    said = re.search(r"^description:\s*(.+)", head, re.M)
    return (said[1].strip("\"' ") if said else body.split("\n")[0])[:80]

def split(prompt: str) -> tuple[str, str]:
    head = re.match(r"---\n(.*?\n)?---(\n|$)", prompt, re.S)
    return (head[0], prompt[head.end():].strip()) if head else ("", prompt)

def spell_out(text: str) -> str:
    """/review src becomes the prompt of that name. What comes after the name goes where it says $ARGUMENTS."""
    name, rest = re.match(r"(\S*)\s*(.*)", text, re.S).groups()
    prompt = prompts().get(name) if name[:1] == "/" else None
    if prompt is None:
        return text
    body = split(prompt)[1]
    return body.replace("$ARGUMENTS", rest) if "$ARGUMENTS" in body else f"{body}\n\n{rest}".strip()

def last_choice() -> None:
    """Without a terminal pp_ui.py is not there to say which API and model you chose, so do it here."""
    try:
        with open(os.path.expanduser("~/.pp/apis.json")) as f:
            said = json.load(f)
        api, model, effort = said["apis"][said["use"]["api"]], said["use"]["model"], said["use"].get("effort")
        base, key = api["base"], api["key"]
    except (OSError, ValueError, KeyError):
        return
    if key[:1] == "$":
        key = os.getenv(key[1:], "")
    elif key[:1] == "!":
        key = subprocess.run(key[1:], shell=True, stdout=subprocess.PIPE, text=True).stdout.strip()
    os.environ.update(PP_BASE=base, PP_KEY=key)
    os.environ.setdefault("PP_MODEL", model + f" {effort}" * (effort not in (None, "auto", "none")))

def as_json(task: str) -> int:
    """Do one task. What you would see goes to stderr, and in the end one line of JSON to stdout."""
    if not task or task[0] == "-" or "--ask" in sys.argv:
        sys.exit('pp --json "TASK" does one task and asks nothing, so there is no --ask, -c or -r')
    start, code, pp = time.time(), 1, {"__name__": "__main__", "__file__": PP}
    sys.argv, sys.path[0] = [PP, task], os.path.dirname(PP)
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)  # no terminal, no box
    with open(PP) as f:
        *first, loop = ast.parse(f.read()).body
    with contextlib.redirect_stdout(sys.stderr):
        try:
            exec(compile(ast.Module(first, []), PP, "exec"), pp)
            pp["options"]["stream_options"] = {"include_usage": True}
            exec(compile(ast.Module([loop], []), PP, "exec"), pp)
        except SystemExit as e:
            code = int(e.code or 0)
    used = pp["usage"]
    def total(key: str, group: str = "") -> float:
        return sum((u.get(group) or {} if group else u).get(key) or 0 for u in used)
    print(json.dumps({
        "ok": not code, "result": pp.get("reply", {}).get("content", ""), "model": pp["options"]["model"],
        "seconds": round(time.time() - start, 1), "requests": len(used),
        "tokens": {"sent": total("prompt_tokens"), "cached": total("cached_tokens", "prompt_tokens_details"),
                   "written": total("completion_tokens"),
                   "thinking": total("reasoning_tokens", "completion_tokens_details")},
        "cost": round(total("cost"), 6) if any(u.get("cost") is not None for u in used) else None}, ensure_ascii=False))
    return code

def main() -> None:
    words, scripted = [a for a in sys.argv[1:] if a != "--json"], not os.isatty(0)
    if (scripted or "--json" in sys.argv) and not {"PP_KEY", "PP_BASE"} & set(os.environ):
        last_choice()
    if "--json" in sys.argv:
        sys.exit(as_json(spell_out(" ".join(words))))
    if scripted and words and words[0][:1] == "/":
        words = [spell_out(" ".join(words))]
    os.execv(sys.executable, [sys.executable, PP, *words])

if __name__ == "__main__":
    main()
