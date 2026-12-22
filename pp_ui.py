"""Optional looks for pp.py: keep this file next to it for an input box, commands and (pip install rich) Markdown."""
import atexit, functools, glob, json, os, readline, select, shutil, signal, subprocess, sys, termios, threading, time
import tty, urllib.request
import __main__ as pp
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
HELP = """/model NAME    use another model        /new           start over
  /effort LEVEL  how hard it thinks       /resume        back to the last chat
  /usage         context, tokens, cost    /compact KEEP  sum up a long chat
  /copy          copy the last answer     /exit          or ctrl-c twice
  !COMMAND       run it yourself, the output goes along with your next message
  tab            complete a command, a file or a model name
  esc            stop. What you type while pp works is sent next"""
LEVELS = ["auto", "none", "minimal", "low", "medium", "high", "xhigh", "max"]
QUIT = "Press ctrl-c again to exit"
LIMIT = int(os.getenv("PP_COMPACT", 367_000))
NORMAL = termios.tcgetattr(0)
CHATS = os.path.expanduser("~/.pp/") + os.getcwd().replace("/", "-")[-200:]
chat = f"{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}.json"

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

def model(name: str) -> None:
    pp.options["model"] = name or pp.options["model"]
    note(f"Model: {pp.options['model']}   (/model NAME changes it, tab completes the name)")

def effort(level: str) -> None:
    if level in LEVELS:
        pp.options["reasoning_effort"] = level
    if pp.options.get("reasoning_effort") == "auto":
        del pp.options["reasoning_effort"]
    note(f"Thinking: {pp.options.get('reasoning_effort', 'auto')}   (/effort {' '.join(LEVELS)})")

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
    return f"{len(str(pp.messages[2:]).encode()) / 3 / LIMIT:.0%}"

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

@functools.lru_cache(None)
def models() -> list[str]:
    with urllib.request.urlopen(urllib.request.Request(f"{pp.BASE}/models", headers=pp.H), timeout=5) as r:
        return sorted(m["id"] for m in json.load(r)["data"])

def complete(word: str, n: int):
    line = readline.get_line_buffer()[:readline.get_begidx()]
    if not word and not line or select.select([0], [], [], 0)[0]:  # a tab in a paste is just a tab
        return None if n else readline.insert_text("\t")
    if not line:
        found = [c + " " for c in COMMANDS if c.startswith(word)]
    elif line.split()[0] in ("/model", "/effort"):
        found = [c for c in (LEVELS if line[1] == "e" else models()) if c.startswith(word)]
    else:
        found = []
    paths = glob.glob(glob.escape(os.path.expanduser(word)) + "*")
    return dict(enumerate(found or [p + "/" * os.path.isdir(p) for p in sorted(paths)])).get(n)

COMMANDS = {"/new": new, "/clear": new, "/resume": resume, "/compact": compact, "/model": model, "/effort": effort,
            "/usage": usage, "/cost": usage, "/copy": copy, "/help": lambda _: note(HELP), "?": lambda _: note(HELP)}
pp.options["stream_options"] = {"include_usage": True}
readline.set_completer_delims(" \t\n@!")
readline.set_completer(complete)
readline.parse_and_bind("bind ^I rl_complete" if "libedit" in (readline.__doc__ or "") else "tab: complete")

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
        foot = [MODE, pp.options["model"] + " " + pp.options.get("reasoning_effort", ""), full() + " context"]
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
