"""Optional looks for pp.py: keep this file next to it for an input box, commands and (pip install rich) Markdown."""
import atexit, functools, getpass, glob, gzip, json, os, re, readline, select, shutil, signal, subprocess, sys
import termios, threading, time, tty, urllib.request
import __main__ as pp
from concurrent.futures import ThreadPoolExecutor
try:
    from rich.console import Console
    from rich.live import Live
    from rich.markdown import Markdown
    from rich.segment import Segment
    from rich.theme import Theme
except ImportError:  # no rich, no Markdown
    Console, Markdown = None, object

LIGHT = os.getenv("COLORFGBG", "").endswith(("7", "15"))  # some terminals say if they are light or dark
BAND = "\033[48;5;254;38;5;235m" if LIGHT else "\033[48;5;236;38;5;252m"
MODE = "ask before each command" if "--ask" in sys.argv else "bypass permissions on"
HELP = """/model         pick a model              /new           start over
  /login         connect another API       /resume        back to the last chat
  /effort        how hard it thinks        /compact KEEP  sum up a long chat
  /usage         context, tokens, cost     /exit          or ctrl-c twice
  /copy          copy the last answer
  !COMMAND       run it yourself, the output goes along with your next message
  tab            complete a command, a file or a model name
  esc            stop. What you type while pp works is sent next"""
LEVELS = ["auto", "none", "minimal", "low", "medium", "high", "xhigh", "max"]
QUIT = "Press ctrl-c again to exit"
NORMAL = termios.tcgetattr(0)
HOME = os.path.expanduser("~/.pp")
CHATS = f"{HOME}/" + os.getcwd().replace("/", "-")[-200:]
chat = f"{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}.json"

# models.dev has no address for these, or one that does not speak the OpenAI format
BASES = {"openai": "https://api.openai.com/v1", "anthropic": "https://api.anthropic.com/v1",
         "google": "https://generativelanguage.googleapis.com/v1beta/openai", "xai": "https://api.x.ai/v1",
         "groq": "https://api.groq.com/openai/v1", "mistral": "https://api.mistral.ai/v1",
         "togetherai": "https://api.together.xyz/v1", "minimax": "https://api.minimax.io/v1",
         "minimax-cn": "https://api.minimaxi.com/v1"}
FIRST = ["deepseek", "openrouter", *BASES, "moonshotai-cn", "zhipuai", "alibaba-cn", "siliconflow-cn", "volcengine"]
ENV, ENV_SAYS = pp.BASE.split("//")[-1].split("/")[0], [os.getenv("PP_BASE"), os.getenv("PP_MODEL")]
OWN_LIMIT = os.getenv("PP_COMPACT")
FROM_ENV = {"base": pp.BASE, "key": pp.H["Authorization"][7:]} if pp.H["Authorization"][7:] or ENV_SAYS[0] else {}
now = {"api": ENV, "model": pp.options["model"], "effort": pp.options.get("reasoning_effort", "auto"), "context": 0}

class Block(Markdown):
    def __rich_console__(self, console, options):
        for i, part in enumerate(super().__rich_console__(console, options)):
            if i or part != Segment.line():  # rich starts a list or a table with an empty line
                yield part

class Page:
    """Stands in for stdout. The model's words have no color codes: rich draws those, one paragraph at a time."""
    def __init__(self, out) -> None:
        self.out, self.text, self.live = out, "", None

    def __getattr__(self, name: str):
        return getattr(self.out, name)

    def write(self, words: str) -> None:
        if "\033" in words or not (self.text + words).strip():
            self.end()
            self.out.write(words)
            return
        for letter in words:
            if self.text.endswith("\n\n") and not letter.isspace() and self.text.count("```") % 2 == 0:
                self.end("\n")
            self.text += letter
        self.draw()

    def draw(self) -> None:
        if not self.live:
            console = Console(file=self.out, theme=Theme({"markdown.code": "bold cyan"}))  # rich puts it on black
            self.live = Live(console=console, refresh_per_second=12, redirect_stdout=False)
            self.live.start()
            keys(busy=True, echo=False)
        self.live.update(Block(self.text, code_theme="ansi_light" if LIGHT else "ansi_dark", hyperlinks=False))

    def end(self, gap: str = "") -> None:
        if self.text:
            self.draw()
            self.live.stop()
            self.out.write(gap)
            keys(busy=True)
        self.text, self.live = "", None

def keys(busy: bool, echo: bool = True) -> None:
    """While pp works, esc sends SIGQUIT. While rich draws, typing is not shown: it would tear the page."""
    mode = termios.tcgetattr(0)
    mode[3] = NORMAL[3] & ~(termios.ICANON if busy else 0) & ~(0 if echo else termios.ECHO)
    mode[6][termios.VQUIT] = b"\033" if busy else NORMAL[6][termios.VQUIT]
    termios.tcsetattr(0, termios.TCSADRAIN, mode)

def wait_for_esc() -> None:
    while signal.sigwait([signal.SIGQUIT]):
        time.sleep(0.03)
        if select.select([0], [], [], 0)[0]:  # more than esc: an arrow key
            termios.tcflush(0, termios.TCIFLUSH)
        else:
            os.killpg(0, signal.SIGINT)  # the same as ctrl-c

signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGQUIT])  # commands inherit this, so only the thread sees esc
threading.Thread(target=wait_for_esc, daemon=True).start()
atexit.register(keys, busy=False)
keys(busy=True)
if Console and sys.stdout.isatty():
    sys.stdout = Page(sys.stdout)
    atexit.register(sys.stdout.end)

def bash(call: dict, run=pp.bash) -> dict:
    result = run(call)
    lines = [line for line in result["content"].replace("\033", "").split("\n") if line.strip()]
    more = [f"... {len(lines) - 5} more lines"] if len(lines) > 6 else []
    print("\033[2m" + "\n".join("  " + line[:200] for line in more + lines[-5 if more else 0:]) + "\033[0m")
    return result

pp.bash = bash  # the same, but you see the end of the output

def note(text: str) -> None:
    print(f"  \033[2m{text}\033[0m")

def save() -> None:
    try:
        os.makedirs(CHATS, 0o700, exist_ok=True)  # only you can look inside
        with open(f"{CHATS}/new", "w") as f:
            json.dump(pp.messages[1:], f)
        os.replace(f"{CHATS}/new", f"{CHATS}/{chat}")
        for old in sorted(os.listdir(CHATS))[:-20]:
            os.remove(f"{CHATS}/{old}")
    except OSError:  # no place to write: go on without saved chats
        pass

def new(_: str) -> None:
    global chat
    del pp.messages[1:]
    chat = f"{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}.json"
    folder = os.getcwd().replace(os.path.expanduser("~"), "~", 1)
    print(f"  \033[34m>_\033[0m \033[1mpp\033[0m \033[2m(50 lines)\n     {folder}\033[0m")

def resume(_: str) -> None:
    global chat
    older = [c for c in sorted(os.listdir(CHATS) if os.path.isdir(CHATS) else []) if c < chat]
    if not older:
        return note("No older chat in this folder.")
    chat = older[-1]
    with open(f"{CHATS}/{chat}") as f:
        pp.messages[1:] = json.load(f)
    asked = [m["content"] for m in pp.messages if m["role"] == "user" and not m["content"].startswith("Stopped.")]
    note(f"Back to {chat[:16]}. /resume again for the one before it.\033[0m\n\n> {asked[-1][:300]}\033[0m\n")
    print(pp.messages[-1]["content"])

def compact(focus: str) -> None:
    if sum(m["role"] == "assistant" for m in pp.messages) < 2:
        return note("Nothing to compact yet.")
    try:
        pp.compact(focus)
    except KeyboardInterrupt:
        print("\n\033[31mInterrupted\033[0m")

def pick(title: str, rows: list[str]) -> int:
    """Let the user choose a row: type to filter, arrows, enter. Esc gives -1."""
    find, at, found = "", 0, list(range(len(rows)))
    keys(busy=False)
    tty.setcbreak(0)
    try:
        while True:
            at = max(0, min(at, len(found) - 1))
            top, wide = max(0, at - 9), os.get_terminal_size().columns - 5
            lines = [f"  \033[1m{title}\033[0m {find}"]
            for n, i in list(enumerate(found))[top:top + 10]:
                lines.append(f"  > {rows[i][:wide]}" if n == at else f"    \033[2m{rows[i][:wide]}\033[0m")
            lines.append(f"  \033[2m{len(found)} of {len(rows)}   type to search   up, down   enter   esc\033[0m")
            print("\r\033[J" + "\n".join(lines) + f"\033[{len(lines) - 1}A\r", end="", flush=True)
            for key in re.findall(r"\x1b[O\[].|.|\n", os.read(0, 999).decode(errors="ignore")):
                if key in "\r\n" and found:
                    return found[at]
                if key == "\033":
                    return -1
                at += (key[1:] in ("[B", "OB")) - (key[1:] in ("[A", "OA"))
                if key in "\177\b" or key.isprintable():
                    find, at = find[:-1] if key in "\177\b" else find + key, 0
                    found = [i for i, row in enumerate(rows) if all(w in row.lower() for w in find.lower().split())]
    except KeyboardInterrupt:
        return -1
    finally:
        print("\r\033[J", end="", flush=True)
        keys(busy=True)

def get(url: str, headers: dict, seconds: int):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=seconds) as r:
        return json.loads(gzip.decompress(r.read()) if r.headers["Content-Encoding"] == "gzip" else r.read())

@functools.lru_cache(None)
def catalog() -> dict:
    """What models.dev knows: {api: {name, base, env, models: {id: [context, $ in, $ out, thinking levels]}}}."""
    try:
        if time.time() - os.path.getmtime(f"{HOME}/models.json") < 7 * 86400:
            return json.load(open(f"{HOME}/models.json"))
    except (OSError, ValueError):
        pass
    note("Getting the list of APIs and models from models.dev ...")
    known = {}
    try:
        for api, p in get("https://models.dev/api.json", {"User-Agent": "pp", "Accept-Encoding": "gzip"}, 20).items():
            base = BASES.get(api) or p.get("api") or ""
            if "$" in base or not base.startswith(("https:", "http://127", "http://localhost")) or (
                    api not in BASES and "anthropic" in p["npm"]):
                continue  # pp only speaks the OpenAI format
            known[api] = {"name": p["name"], "base": base.rstrip("/"), "env": p["env"][:1], "models": {
                i: [m["limit"]["context"], *(m.get("cost", {}).get(k, 0) for k in ("input", "output")),
                    [v for o in m.get("reasoning_options") or [] for v in o.get("values") or [] if v]]
                for i, m in p["models"].items() if m.get("tool_call")}}
        write("models.json", known)
    except Exception as e:  # offline: your own address still works
        note(f"models.dev does not answer: {e!r}")
    return known

def write(name: str, data: dict) -> None:
    os.makedirs(HOME, 0o700, exist_ok=True)
    with open(os.open(f"{HOME}/{name}.{os.getpid()}", os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600), "w") as f:
        json.dump(data, f, indent=1)  # only you can read it: it holds your keys
    os.replace(f"{HOME}/{name}.{os.getpid()}", f"{HOME}/{name}")

def settings() -> dict:
    """{apis: {name: {base, key}}, use: {api, model, effort, context, env}}"""
    try:
        return json.load(open(f"{HOME}/apis.json"))
    except (OSError, ValueError):
        return {"apis": {}, "use": {}}

def apis() -> dict:
    return {**({ENV: FROM_ENV} if FROM_ENV else {}), **settings()["apis"]}

def headers(api: dict) -> dict:
    key = api["key"]  # the key itself, $NAME of a variable, or !COMMAND that prints it
    if key[:1] == "$":
        key = os.getenv(key[1:], "")
    elif key[:1] == "!":
        key = subprocess.run(key[1:], shell=True, stdout=subprocess.PIPE, text=True).stdout.strip()
    return {**pp.H, "Authorization": f"Bearer {key}"}

@functools.lru_cache(None)
def offers(name: str) -> dict:
    """The models of one API: ask the server, look up what it does not say."""
    api, known = apis()[name], catalog().get(name, {}).get("models", {})
    try:
        said = [m for m in get(api["base"] + "/models", headers(api), 8)["data"] if m.get("mode", "chat") == "chat"]
    except Exception as e:
        note(f"{name}: {e!r}" + ", so here is what models.dev knows" * bool(known))
        return known
    others = {i.split("/")[-1]: m for p in catalog().values() for i, m in p["models"].items()}
    found = {}
    for m in said:
        size, _, _, levels = others.get(m["id"].split("/")[-1], [0, 0, 0, []])
        size = m.get("context_length") or m.get("max_input_tokens") or size
        found[m["id"]] = known.get(m["id"]) or [size, 0, 0, levels]
    return found or known

def use(name: str, model: str, effort: str = "auto", context: int = 0, keep: bool = True) -> None:
    """Talk to this model from now on, and next time."""
    api = apis()[name]
    if (pp.BASE, pp.options["model"]) != (api["base"], model):
        for m in pp.messages:
            m.pop("reasoning_content", None)  # the thoughts of one model are of no use to another
    pp.BASE, pp.options["model"] = api["base"], model
    pp.H.update(headers(api))
    pp.options.pop("reasoning_effort", None)
    if effort != "auto":
        pp.options["reasoning_effort"] = effort
    if not OWN_LIMIT:  # half the window, because pp only estimates
        os.environ["PP_COMPACT"] = str(min(367_000, (context or 128_000) // 2))
    now.update(api=name, model=model, effort=effort, context=context, env=ENV_SAYS)
    if keep:
        write("apis.json", {**settings(), "use": now})

def model(name: str) -> None:
    if name:
        use(now["api"], name, context=offers(now["api"]).get(name, [0])[0])
        return note(f"Model: {name}")
    names = list(apis())
    with ThreadPoolExecutor(8) as pool:
        lists = dict(zip(names, pool.map(offers, names)))
    all_of_them = [(n, i, m) for n in names for i, m in lists[n].items()]
    all_of_them.sort(key=lambda x: (x[0] != now["api"], x[1] != now["model"]))
    size = [f"{m[0] // 1000}K" if m[0] else "?" for _, _, m in all_of_them]
    rows = [f"{i:42} {n:16} {k:>6}" + f"   ${m[1]:g} in, ${m[2]:g} out" * bool(m[1])
            for (n, i, m), k in zip(all_of_them, size)]
    if not rows:
        return login("")
    row = pick("Model:", rows + ["Connect another API ..."])
    if row == len(rows):
        return login("")
    if row >= 0:
        use(*all_of_them[row][:2], context=all_of_them[row][2][0])
    note(f"Model: {now['model']}" if now["api"] in names else "No model yet. /model picks one, /login connects an API.")

def login(_: str) -> None:
    """Connect an API: choose it, give the key, choose a model."""
    known, mine = catalog(), settings()["apis"]
    ready = {n for n, p in known.items() if os.getenv("".join(p["env"]))}
    order = sorted(known, key=lambda n: (n not in mine, n not in ready, (FIRST + [n]).index(n), n))
    rows = [f"{known[n]['name'][:30]:32}{n:26}" + ("connected" if n in mine else "has a key" if n in ready else "")
            for n in order]
    row = pick("API:", ["My own address: LiteLLM, Ollama, vLLM, anything that speaks the OpenAI format", *rows])
    if row < 0:
        return note("Nothing changed. /login connects an API, /model picks a model.")
    keys(busy=False)
    try:
        if row:
            name = order[row - 1]
            base, env = known[name]["base"], "".join(known[name]["env"])
        else:
            base, env = input("  Address, such as http://localhost:11434/v1: ").strip().rstrip("/"), ""
            name = base.split("//")[-1].split("/")[0]
        hint = f", or enter to use ${env}" if os.getenv(env) else ", or enter if it needs none"
        key = getpass.getpass(f"  Key for {base} (hidden{hint}): ").strip() or (f"${env}" if os.getenv(env) else "")
    except (KeyboardInterrupt, EOFError):
        return note("\n  Nothing changed.")
    finally:
        keys(busy=True)
    try:
        get(base + "/models", headers({"key": key}), 8)
    except Exception as e:
        if getattr(e, "code", 0) in (400, 401, 403) or not hasattr(e, "code"):
            return note(f"That did not work, so nothing is saved: {e!r}")
    write("apis.json", {**settings(), "apis": {**mine, name: {"base": base, "key": key}}})
    offers.cache_clear()
    now["api"] = name  # its models come first
    model("")

def effort(level: str) -> None:
    levels = offers(now["api"]).get(now["model"], [[]])[-1] if not level else []
    levels = ["auto", *levels] if levels else LEVELS
    row = levels.index(level) if level in levels else pick("Thinking:", levels)
    if row >= 0:
        use(now["api"], now["model"], levels[row], now["context"])
    note(f"Thinking: {pp.options.get('reasoning_effort', 'auto')}")

def usage(_: str) -> None:
    if not pp.usage:
        return note("Nothing to count yet, or this server does not report it.")
    def total(key: str, group: str = "") -> float:
        return sum((u.get(group) or {} if group else u).get(key) or 0 for u in pp.usage)
    sent, out, cost = total("prompt_tokens"), total("completion_tokens"), total("cost")
    cached = total("cached_tokens", "prompt_tokens_details")
    thought = total("reasoning_tokens", "completion_tokens_details")
    note(f"Context   {full()} full, pp compacts at 100%. Last request: {pp.usage[-1].get('total_tokens', 0):,} tokens")
    note(f"Sent      {sent:,} tokens, {cached / (sent or 1):.0%} from the cache. Requests: {len(pp.usage)}")
    note(f"Written   {out:,} tokens, {thought:,} of them thinking")
    if cost:
        note(f"Cost      ${cost:.4f}")

def full() -> str:  # counted like pp.py does it, so 100% is where it compacts
    return f"{len(str(pp.messages[2:]).encode()) / 3 / int(os.getenv('PP_COMPACT', 367_000)):.0%}"

def copy(_: str) -> None:
    tool = next(filter(shutil.which, ("pbcopy", "wl-copy", "xclip")), None)
    said = [m["content"] for m in pp.messages if m["role"] == "assistant" and m["content"]]
    if not (tool and said):
        return note("Nothing to copy." if tool else "Install wl-copy or xclip first.")
    subprocess.run([tool] + ["-selection", "clipboard"] * (tool == "xclip"), input=said[-1].encode())
    note(f"Copied {len(said[-1])} characters.")

def shell(command: str) -> str:
    """Run a command of yours, show it live and return what pp gets to see."""
    out = ""
    with subprocess.Popen(["bash", "-c", command], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors="replace") as p:
        try:
            for line in p.stdout:
                print("\033[0m" + line, end="", flush=True)
                out += line
        except KeyboardInterrupt:
            out += "[I stopped it]"
    return f"\n\nI ran `{command}` myself:\n{out[-16000:]}"

def complete(word: str, n: int):
    line = readline.get_line_buffer()[:readline.get_begidx()]
    if not word and not line or select.select([0], [], [], 0)[0]:  # a tab in a paste is just a tab
        return None if n else readline.insert_text("\t")
    if not line:
        found = [c + " " for c in COMMANDS if c.startswith(word)]
    elif line.split()[0] in ("/model", "/effort"):
        found = [c for c in (LEVELS if line[1] == "e" else offers(now["api"])) if c.startswith(word)]
    else:
        found = []
    paths = glob.glob(glob.escape(os.path.expanduser(word)) + "*")
    return dict(enumerate(found or [p + "/" * os.path.isdir(p) for p in sorted(paths)])).get(n)

COMMANDS = {"/new": new, "/clear": new, "/resume": resume, "/compact": compact, "/model": model, "/login": login,
            "/effort": effort, "/usage": usage, "/cost": usage, "/copy": copy,
            "/help": lambda _: note(HELP), "?": lambda _: note(HELP)}
pp.options["stream_options"] = {"include_usage": True}
readline.set_completer_delims(" \t\n@!")
readline.set_completer(complete)
readline.parse_and_bind("bind ^I rl_complete" if "libedit" in (readline.__doc__ or "") else "tab: complete")

last = settings()["use"]
if last.get("api") in apis() and last["env"] == ENV_SAYS:  # until you set another PP_BASE or PP_MODEL
    use(last["api"], last["model"], last["effort"], last["context"], keep=False)
elif not FROM_ENV and sys.stdout.isatty():
    model("")

def key_waiting(*seconds: float) -> bool:
    before = termios.tcgetattr(0)
    try:
        tty.setcbreak(0, termios.TCSADRAIN)
        return bool(select.select([0], [], [], *seconds)[0])
    finally:
        termios.tcsetattr(0, termios.TCSADRAIN, before)

def box() -> str:
    if len(pp.messages) > 1:
        save()
    text, ran = "/new" if len(pp.messages) == 1 else "", ""
    print()
    while text in ("", QUIT) or text[0] == "!" or text.split(" ")[0] in COMMANDS:
        name, _, rest = text.partition(" ")
        if text[:1] == "!":
            ran += shell(text[1:].strip())
        elif name in COMMANDS:
            COMMANDS[name](rest.strip())
            ran = "" if name in ("/new", "/clear", "/resume") else ran
        spent = sum(u.get("cost") or 0 for u in pp.usage)
        foot = [MODE, " ".join([pp.options["model"], pp.options.get("reasoning_effort", "")]).strip() +
                f" on {now['api']}" * (now["api"] != ENV), full() + " context"]
        foot = QUIT if text == QUIT else "   ".join(foot + [f"${spent:.3f}"] * bool(spent) + ["? for help"])
        foot = foot[:os.get_terminal_size().columns - 3]
        print(f"\n{BAND}\033[K\n> \033[2mAsk pp to do anything\033[22m\033[K\n\033[K\033[0m")
        print(f"  \033[2m{foot}\033[0m\r\033[2A\033[2C", end="", flush=True)
        keys(busy=False)
        typed = False
        try:
            typed = key_waiting()  # the placeholder stays until you type
            print(f"\r{BAND}\033[K", end="", flush=True)
            text = input("> ").strip()
            while key_waiting(0.05):  # a paste with several lines is one message
                print(f"{BAND}\033[K", end="", flush=True)
                text += "\n" + input("  ")
        except (KeyboardInterrupt, EOFError) as e:  # like Claude Code: once clears the box, twice exits
            if text == QUIT and not (typed and isinstance(e, KeyboardInterrupt)):
                raise EOFError
            text = QUIT
            print()  # as if you had pressed enter
        finally:
            print("\033[0m\n\033[J", end="", flush=True)
            keys(busy=True)
        if text in ("/exit", "/quit", "exit", "quit"):
            raise EOFError
        if text in ("", "?", QUIT):  # nothing to send: draw the next box over this one
            print("\033[4A\033[J", end="")
    return text + ran
