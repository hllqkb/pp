"""Optional looks for pp.py: keep this file next to it for an input box, menus, Markdown and diffs."""
from __future__ import annotations
import atexit, base64, codecs, difflib, functools, glob, gzip, itertools, json, os, random, re, select, shlex, shutil
import signal, subprocess, sys, termios, threading, time, urllib.error, urllib.request
import __main__ as pp
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple

NORMAL = termios.tcgetattr(0)

def keys(busy: bool, esc: bool = True) -> None:
    """While pp works nothing you type is shown: it would tear the page. While a command runs, esc sends SIGQUIT."""
    mode = termios.tcgetattr(0)
    mode[0] = NORMAL[0] & ~(termios.ICRNL if busy else 0)
    mode[3] = NORMAL[3] & ~(termios.ICANON | termios.ECHO if busy else 0)
    mode[6][termios.VQUIT] = b"\033" if busy and esc else NORMAL[6][termios.VQUIT]
    termios.tcsetattr(0, termios.TCSADRAIN, mode)

signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGQUIT])  # commands inherit this, so only the thread sees esc
atexit.register(keys, busy=False)
keys(busy=True)  # first of all, so that nothing you type is lost while the rest loads
try:
    from prompt_toolkit import ANSI, Application
    from prompt_toolkit.application import get_app_session
    from prompt_toolkit.buffer import Buffer
    from prompt_toolkit.document import Document
    from prompt_toolkit.filters import Condition
    from prompt_toolkit.history import InMemoryHistory
    from prompt_toolkit.input.typeahead import get_typeahead
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.layout import BufferControl, FormattedTextControl, HSplit, Layout, Window
    from prompt_toolkit.layout.processors import AfterInput, ConditionalProcessor, PasswordProcessor
    from rich.cells import set_cell_size
    from rich.console import Console, Group
    from rich.live import Live
    from rich.markdown import Markdown
    from rich.segment import Segment
    from rich.table import Column, Table
    from rich.text import Text
    from rich.theme import Theme
except ImportError:
    sys.exit("pp_ui.py needs two packages: python3 -m pip install rich prompt_toolkit\n"
             "Or delete pp_ui.py, pp.py works alone.")

LEVELS = {"auto": ("◌", "whatever the server does by itself"), "none": ("○", "do not think, just answer"),
          "minimal": ("◔", "a moment"), "low": ("◔", "a little"), "medium": ("◑", "some"),
          "high": ("◕", "a lot"), "xhigh": ("●", "even more"), "max": ("●", "all it can")}
RED, GREEN, OFF, BOLD, DIM = "\033[38;5;167m", "\033[38;5;71m", "\033[0m", "\033[1m", "\033[2m"
FACE = ["█▀█▀█ " * 2, "█████ " * 2, "██    " * 2]  # two letters p with eyes
TRY = ["fix the failing tests", "what does this project do?", "find the slowest part of this code", "write a README"]
SETTINGS = {  # name: what it is about, then the choices. The first one is what you get
    "thinking": ["what the model thinks", "hidden", "shown"],
    "diffs": ["what a command changed in your files", "shown", "hidden"],
    "output": ["what a command printed", "5 lines", "20 lines", "all", "hidden"],
    "commands": ["before pp runs one", "no questions", "ask me"],
    "ready": ["when pp is done", "quiet", "beep"],
    "rules": ["your own, from ~/.pp, Claude Code or Codex", "read", "ignored"],
    "status": ["the lines below the box", "full", "one line", "hidden"],
    "colors": ["for a dark or a light terminal", "auto", "dark", "light"]}
SKIP = {"node_modules", "venv", "env", "__pycache__", "dist", "build", "target", "vendor"}
HOME = os.path.expanduser("~/.pp")
CHATS = f"{HOME}/" + os.getcwd().replace("/", "-")[-200:]
chat = f"{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}.json"
history, draft, aside, born = InMemoryHistory(), "", "", time.time()  # aside goes along with your next message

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

class Typing:
    """What you type while the model works, below everything else."""
    typed, queue, lock, on = "", [], threading.Lock(), False
    decode = codecs.getincrementaldecoder("utf-8")("ignore").decode

    def __rich__(self) -> Group:
        when = ["  goes in at the next step", "  when pp is done"]
        lines = [Text.assemble(("❯ ", "bold"), text, (when[is_order(text)], "dim")) for text in self.queue]
        lines += [Text.assemble(("❯ ", "bold"), self.typed, "▏")] if self.typed else []
        return Group(*[""] * bool(lines), *lines)

    def take(self, keys: bytes, at_once: bool) -> None:
        """Enter sends. But in what comes at once, a paste, only an enter at the very end does."""
        words = self.decode(re.sub(rb"\033[\[O][0-9;?]*.", b"", keys.replace(b"\033\r", b"\n"))).replace("\r\n", "\r")
        if at_once and "\r" in words[:-1]:
            words = words[:-1].replace("\r", "\n") + words[-1]
        for letter in words:
            if letter == "\r":
                if text := self.typed.strip():
                    self.queue.append(text)
                    history.append_string(text)
                self.typed = ""
            elif letter in "\177\b":
                self.typed = self.typed[:-1]
            elif letter == "\x15":  # ctrl-u
                self.typed = ""
            elif letter.isprintable() or letter in "\n\t":
                self.typed += letter

    def listen(self) -> None:
        while True:
            time.sleep(0.03)
            with self.lock:
                if self.on and key_waiting():
                    keys = os.read(0, 65536)
                    if keys.endswith(b"\033"):  # esc, or the start of an arrow key
                        time.sleep(0.03)
                        keys += os.read(0, 65536) if key_waiting() else b""
                    if re.search(rb"\033(?![\[O\r])", keys):
                        os.killpg(0, signal.SIGINT)  # the same as ctrl-c
                    else:
                        self.take(keys, at_once=True)

class Wait:
    """One line that moves while there is nothing else to see."""
    def __init__(self, what: str) -> None:
        self.what, self.start = what, time.time()

    def __rich__(self) -> Text:
        spent, more = time.time() - self.start, ""
        if self.what == "Running" and (typing.queue or key_waiting()):  # it may be a password, so nobody looks
            more = ", what you typed goes in after this"
        return Text.assemble((f"{'◐◓◑◒'[int(spent * 6) % 4]} {self.what}…", "color(167)"),
                             (f" {spent:.0f}s (esc to stop{more})", "dim"))

def key_waiting() -> bool:
    return bool(select.select([0], [], [], 0)[0])

class Page:
    """Stands in for stdout. The model's words have no color codes: rich draws those, one paragraph at a time."""
    def __init__(self, out) -> None:
        self.out, self.text, self.live, self.wait, self.thoughts = out, "", None, None, ""
        self.gap = False  # there is an empty line already

    def __getattr__(self, name: str):
        return getattr(self.out, name)

    def busy(self, what: str) -> None:
        self.end()
        if sys.stdout is self:
            self.out.write("\n" * (what != "Running"))
            self.wait = Wait(what)
            self.draw(self.wait)

    def write(self, words: str) -> None:
        if self.wait:
            thought = re.fullmatch("\033\\[2m(.*)\033\\[0m", words, re.S)  # pp.py prints them dim
            if thought and setting("thinking") == "hidden":
                self.thoughts += thought[1]
            if not words.strip() or thought and setting("thinking") == "hidden":
                return
            self.end()
            words = "\n" * (words[0] != "\n") + words
        words, self.gap = words[self.gap and words[:1] == "\n":], False
        start, _, command = words.partition("\033[2m$ ")
        if command and not start.strip():
            lines = command[:-4].split("\n")
            if "--ask" not in sys.argv:  # what it did is in the output and the diff
                lines[4:] = [f"… {len(lines) - 4} more lines"] if len(lines) > 5 else lines[4:]
            self.out.write(f"{start}{GREEN}●{OFF} {BOLD}Bash{OFF} {DIM}" + "\n  ".join(lines) + f"{OFF}\n")
            if "--ask" not in sys.argv:
                self.busy("Running")
        elif "\033" in words or not (self.text + words).strip():
            self.end()
            self.out.write(words)
        else:
            for letter in words:
                if self.text.endswith("\n\n") and not letter.isspace() and self.text.count("```") % 2 == 0:
                    self.end("\n")
                self.text += letter
            self.draw(self.markdown())

    def markdown(self) -> Block:
        return Block(self.text, code_theme="ansi_light" if light() else "ansi_dark", hyperlinks=False)

    def draw(self, what, last: bool = False) -> None:
        if not self.live:
            console = Console(file=self.out, theme=Theme({"markdown.code": "bold cyan"}))  # rich puts it on black
            self.live = Live(what, console=console, refresh_per_second=12, redirect_stdout=False)
            self.live.transient = bool(self.wait)  # the moving line leaves nothing behind
            self.live.start()
        self.live.update(what if last else Group(what, typing))

    def end(self, gap: str = "") -> None:
        if self.text:
            self.draw(self.markdown(), last=True)
        if self.live:
            self.live.stop()
            self.out.write(gap)
            self.gap = bool(self.wait) and self.wait.what != "Running"
            if self.thoughts:
                last_thoughts[:] = [self.thoughts]
                if (seconds := time.time() - self.wait.start) > 1:
                    self.gap = False
                    self.out.write(f"{DIM}✻ Thought for {seconds:.0f}s (ctrl-o to see it){OFF}\n")
        self.text, self.live, self.wait, self.thoughts = "", None, None, ""

def wait_for_esc() -> None:
    while signal.sigwait([signal.SIGQUIT]):
        time.sleep(0.03)
        if key_waiting():  # more than esc: an arrow key
            termios.tcflush(0, termios.TCIFLUSH)
        else:
            os.killpg(0, signal.SIGINT)  # the same as ctrl-c

threading.Thread(target=wait_for_esc, daemon=True).start()
typing = Typing()
threading.Thread(target=typing.listen, daemon=True).start()
page, last_thoughts = Page(sys.stdout), []
if sys.stdout.isatty():
    sys.stdout = page
    atexit.register(page.end)

def is_order(text: str) -> bool:
    """A command of pp or of yours, not something to tell the model."""
    name = text.split()[0]
    return text[0] == "!" or ALIAS.get(name, name) in COMMANDS

def ask(messages: list[dict], tool_choice: str = "auto", run=pp.ask) -> dict:
    if tool_choice == "auto":
        early = "".join(key.data for key in get_typeahead(get_app_session().input)).encode()  # the box had it already
        typing.take(early + (os.read(0, 65536) if key_waiting() else b""), at_once=False)  # typed during a command
        while typing.queue and not is_order(typing.queue[0]):  # the model hears you now, not when all is done
            text = typing.queue.pop(0)
            print()
            sent(text)
            messages.append({"role": "user", "content": attach(text)})
        save()  # if the window closes now, nothing is lost
    try:
        keys(busy=True, esc=False)
        typing.on = True
        page.busy("Thinking" if tool_choice == "auto" else "Summing up")
        look = [with_pictures(m) for m in messages] if pp.options["model"] not in blind else messages
        try:
            return run(look, tool_choice)
        except urllib.error.HTTPError as e:
            if look == messages or not 399 < e.code < 429:
                raise
            reply = run(messages, tool_choice)  # it works without the pictures
            blind.add(pp.options["model"])
            print()
            note(f"{pp.options['model']} takes no pictures, so it only knows where the file is.")
            return reply
    finally:
        with typing.lock:
            typing.on = False
        keys(busy=True)
        page.end()

def bash(call: dict, run=pp.bash) -> dict:
    command = str(json.loads(call["function"]["arguments"]).get("command"))
    (before, whole), start, result = snapshot(command), time.time(), {}
    try:
        result = run(call)
        return result
    finally:
        page.end()
        lines = [line for line in result.get("content", "").replace("\033", "").split("\n") if line.strip()]
        lines = lines[:-1] if lines[-1:] == ["[exit 0]"] else lines
        most = {"5 lines": 5, "20 lines": 20, "all": len(lines)}.get(setting("output"), 0)
        most += most and len(lines) == most + 1  # one more line is no longer than saying so
        if lines and most:
            more = [f"… {len(lines) - most} more lines"] if len(lines) > most else []
            note("⎿  " + "\n     ".join(more + [line[:200] for line in lines[-most:]]))
        changes = compare(before, snapshot(command)[0], start, whole)
        remember(changes)
        if setting("diffs") == "shown":
            show_changes(changes)

pp.ask, pp.bash = ask, bash  # the same, but you see what is going on

def walk():
    top = os.getcwd() in ("/", os.path.dirname(HOME))  # no project: do not look through all you have
    for folder, folders, names in os.walk("."):
        folders[:] = [] if top else sorted(f for f in folders if f[0] != "." and f not in SKIP)
        yield from (os.path.join(folder, name)[2:] for name in sorted(names))

here = functools.lru_cache(None)(lambda: list(itertools.islice(walk(), 5000)))

class File(NamedTuple):
    data: bytes | None  # None: too big to keep
    mode: int
    stamp: tuple

def look_at(path: str, seen: dict = {}) -> File | None:
    try:
        info = os.stat(path)
        stamp = (info.st_mtime_ns, info.st_size, info.st_ino)
        if not os.path.isfile(path):
            return None
        if path not in seen or seen[path].stamp != stamp:
            with open(path, "rb") as f:
                seen[path] = File(f.read() if info.st_size < 100_000 else None, info.st_mode, stamp)
        return seen[path]
    except OSError:
        return None

def snapshot(command: str) -> tuple[dict[str, File | None], bool]:
    """The files that a command may change: those it names, and the first 3000 below this folder. Was that all?"""
    folders = ["", *re.findall(r"\bcd\s+([^\s;&|]+)", command)]
    named = {os.path.join(f, w) for w in re.split(r"[\s'\"<>|;&()=]+", command)[:500] if w for f in folders}
    files = {}
    for word in itertools.islice(named, 1000):
        word = os.path.expandvars(os.path.expanduser(word))
        for path in itertools.islice(glob.iglob(word), 500) if glob.has_magic(word) else [word]:
            files[os.path.abspath(path)] = look_at(path)  # None: there is no such file
    below = list(itertools.islice(walk(), 3001))
    files.update((os.path.abspath(path), look_at(path)) for path in below[:3000])
    return files, len(below) <= 3000

class Change(NamedTuple):
    path: str
    old: File | None
    new: File | None
    sure: bool  # False: it may be older than the command, we only did not know it

def compare(before: dict, after: dict, start: float, whole: bool) -> list[Change]:
    found = []
    for path in sorted({**before, **after}):
        old, new = before.get(path), after[path] if path in after else look_at(path)
        if old == new or old and new and old.data == new.data is not None:
            continue
        sure = path in before or whole and path.startswith(os.getcwd() + "/")
        if old or sure or new.stamp[0] / 1e9 > start - 1:
            found.append(Change(path, old, new, sure))
    return found

def show_changes(changes: list[Change]) -> None:
    red, green = ("224", "194") if light() else ("52", "22")
    ink, wide, files = "16" if light() else "255", shutil.get_terminal_size().columns - 3, 0
    for path, old, new, _ in changes:
        both = [f.data if f else b"" for f in (old, new)]
        if None in both or b"\0" in both[0] + both[1]:
            continue  # too big, or not text
        texts = [data.decode(errors="replace").splitlines() for data in both]
        lines = [*difflib.unified_diff(*texts, n=2, lineterm="")][2:]
        what = "Deleted" if not new else "Edited" if old else "Created"
        files += 1
        if files > 5 or not lines:
            continue
        signs = [line[0] for line in lines]
        print(f"\n  {BOLD}{what} {short(path)}{OFF}", end=" ")
        print(f"{DIM}+{signs.count('+')} -{signs.count('-')}{OFF}")
        for line in lines[:40 if new else 0]:
            if line[0] == "@":
                a, b = (int(n) for n in re.findall(r"[-+](\d+)", line)[:2])
                if line != lines[0]:
                    note("     ...")
                continue
            text = re.sub(r"[\0-\x1f\x7f]", "?", line[1:].expandtabs(4))
            text = set_cell_size(f"{a if line[0] == '-' else b:5} {line[0]} {text}", wide)
            color = {"-": f"48;5;{red};38;5;{ink}", "+": f"48;5;{green};38;5;{ink}"}.get(line[0], "2")
            print(f"  \033[{color}m{text}{OFF}")
            a, b = a + (line[0] != "+"), b + (line[0] != "-")
        if len(lines) > 40 and new:
            note(f"     ... {len(lines) - 40} more lines")
    if files > 5:
        note(f"... and {files - 5} more files")

def short(path: str) -> str:
    return min(path, os.path.relpath(path), key=len)

turns = []  # one for each message of yours: {text, messages before it, files: {path: Change}}

def remember(changes: list[Change]) -> None:
    for path, old, new, sure in changes if turns else []:
        first = turns[-1]["files"].get(path)
        if first and first.new != old:  # someone else wrote to it in between
            sure = False
        turns[-1]["files"][path] = Change(path, first.old if first else old, new, sure and (not first or first.sure))

def undo(_: str) -> None:
    global draft, aside
    if not turns:
        return note("Nothing to take back since pp started or since /new.")
    turn, back = turns[-1], []
    for change in turn["files"].values():
        path, old, new, sure = change
        now_there = look_at(path)
        if (old and old.data) == (now_there and now_there.data) is not None or not old and not now_there:
            continue  # it is as it was
        why = ("too big to keep a copy" if old and old.data is None else
               "changed again since, not by pp" if (now_there and now_there.data) != (new and new.data) else
               "" if sure else "not sure that it was pp")
        note(f"{short(path):30} " + (f"stays: {why}" if why else "back to what it was" if old else "will be deleted"))
        back += [] if why else [change]
    row = 1
    if back:
        files = f"{len(back)} file" + "s" * (len(back) > 1)
        ways = [f"your last message and {files}", "only the message", f"only {files}"]
        row = pick("Take back", ways, foot="enter, esc")
    if row < 0:
        return note("Nothing changed.")
    for path, old, _, _ in back if row != 1 else []:
        try:
            if old:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(old.data)
                os.chmod(path, old.mode & 0o7777)
            else:
                os.remove(path)
            turn["files"].pop(path)
        except OSError as e:
            note(f"{short(path)}: {e!r}")
    if row == 2:
        aside += "\n\nI took back what you changed in " + ", ".join(short(c.path) for c in back) + "."
        return note(f"Done: {files}.")
    turns.pop()
    pp.messages[:], draft = turn["messages"], turn["text"]
    note("Done. Your message is in the box again.")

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
    turns.clear()
    chat = f"{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}.json"
    folder = tilde(os.getcwd())
    level = f" with {now['effort']} effort" * (now["effort"] != "auto")
    print(f"\n {RED}{FACE[0]}{OFF}  {BOLD}pp{OFF} {DIM}50 lines{OFF}\n {RED}{FACE[1]}{OFF}  {DIM}{now['model']}{level}"
          f" · {now['api']}{OFF}\n {RED}{FACE[2]}{OFF}  {DIM}{folder} · /help{OFF}")
    if names := rules():
        note("\n  Rules: " + ", ".join(names))

def sent(text: str) -> None:
    look = "grey15 on grey89" if light() else "grey82 on grey19"
    row = Table.grid(Column(width=2), Column(ratio=1), expand=True)
    row.add_row("❯", Text(text.expandtabs(4)))
    Console(file=page.out).print(row, style=look)

def yours(messages: list[dict]) -> list[str]:
    said = [m["content"] for m in messages if m["role"] == "user" and not m["content"].startswith("Stopped.")]
    return [PICTURE.sub("", text).strip() for text in said] or ["?"]

def resume(words: str) -> None:
    global chat
    chats = {}
    for name in sorted(os.listdir(CHATS) if os.path.isdir(CHATS) else [], reverse=True):
        try:
            if name != chat and name.endswith(".json"):
                with open(f"{CHATS}/{name}") as f:
                    chats[name] = json.load(f)
        except (OSError, ValueError):  # half a file
            pass
    if not chats:
        return note("No older chat in this folder.")
    names = list(chats)
    rows = [f"{n[:10]} {n[11:16].replace('.', ':')}   {' '.join(yours(chats[n])[0].split())[:90]}" for n in names]
    row = 0 if words == "last" else pick("Chat", rows, text=words)
    if row < 0:
        return note("Nothing changed.")
    chat, pp.messages[1:] = names[row], chats[names[row]]
    turns.clear()
    note(f"Back to {rows[row][:16]}.\n")
    sent(yours(pp.messages)[-1][:300])
    if said := [m["content"] for m in pp.messages if m["role"] == "assistant" and m["content"]]:
        print("\n" + said[-1])
    if pp.messages[-1]["role"] != "assistant":
        page.end()
        note("\n  pp was not done here. Say go on, and it does.")

def tilde(path: str) -> str:
    return re.sub(f"^{re.escape(os.path.dirname(HOME))}(?=/|$)", "~", path)

def rules() -> list[str]:
    """pp.py reads the rules in this folder. Add your own and those of the folders above."""
    home, folder, names = os.path.dirname(HOME), os.getcwd(), ("AGENTS.md", "CLAUDE.md")
    own = [f"{home}/{name}" for name in (".pp/AGENTS.md", ".claude/CLAUDE.md", ".codex/AGENTS.md")]
    files = [f for f in own if os.path.isfile(f)][:1] if setting("rules") == "read" else []
    for above in re.finditer("/", folder.rstrip("/")):
        files += [f"{folder[:above.start()]}/{name}" for name in names]
    in_here = [n for n in names if os.path.isfile(n)]
    seen, found, texts = set(map(os.path.realpath, in_here)), [], ""
    for file in files:
        if os.access(file, os.R_OK) and os.path.realpath(file) not in seen:
            seen.add(os.path.realpath(file))
            found.append(tilde(file))
            with open(file, errors="replace") as f:
                texts += f"\n\nFrom {file}:\n{f.read()}"
    start, end, rest = SYSTEM.partition("Verify your work.")
    pp.messages[0]["content"] = start + end + texts + rest
    return found + in_here

SYSTEM = pp.messages[0]["content"]
PICTURE = re.compile(r"\n+\[Image #(\d+)\] is in (" + re.escape(HOME) + r"/pictures/.+)$", re.M)
pictures, blind = {}, set()  # {number: file}, and the models that refuse them

def picture(source: str = "") -> str:
    """Keep a copy of a picture, from a file or from the clipboard, and return what stands for it in a message."""
    folder, kind = f"{HOME}/pictures", os.path.splitext(source)[1].lower() or ".png"
    file = f"{folder}/{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}-{len(pictures) + 1}{kind}"
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    try:
        os.makedirs(folder, 0o700, exist_ok=True)
        if source:
            shutil.copyfile(source, file)
        elif sys.platform == "darwin":
            script = f"""set f to open for access (POSIX file "{file}") with write permission
                         write (the clipboard as «class PNGf») to f"""
            subprocess.run(["osascript", "-e", script], **quiet)
        else:
            wayland = ["wl-paste", "-t", "image/png"]
            tool = wayland if shutil.which("wl-paste") else [*"xclip -selection clipboard -t image/png -o".split()]
            with open(file, "wb") as f:
                subprocess.run(tool, **{**quiet, "stdout": f})
        if not os.path.getsize(file):
            os.remove(file)
        if os.path.getsize(file) > 1_000_000 and shutil.which("sips"):  # it goes along with every step
            subprocess.run(["sips", "-Z", "2000", file], **quiet)
        for old in sorted(os.listdir(folder))[:-100]:
            os.remove(f"{folder}/{old}")
    except OSError:  # there was no picture
        return ""
    pictures[len(pictures) + 1] = file
    return f"[Image #{len(pictures)}]"

def is_picture(path: str) -> bool:
    return path.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")) and os.path.isfile(path)

def attach(text: str) -> str:
    """Say where the pictures of a message are. with_pictures turns that into pictures when it is sent."""
    for path in re.findall(r"(?:^|\s)@(\S+)", text):
        if is_picture(os.path.expanduser(path)):
            text = text.replace("@" + path, f"{path} {picture(os.path.expanduser(path))}", 1)
    numbers = dict.fromkeys(int(n) for n in re.findall(r"\[Image #(\d+)\]", text))
    return text + "".join(f"\n\n[Image #{n}] is in {pictures[n]}" for n in numbers if n in pictures)

@functools.lru_cache(20)
def as_url(file: str) -> str:
    kind = os.path.splitext(file)[1][1:].lower().replace("jpg", "jpeg")
    with open(file, "rb") as f:
        return f"data:image/{kind};base64,{base64.b64encode(f.read()).decode()}"

def with_pictures(message: dict) -> dict:
    text, parts = message["content"] or "", []
    for number, file in PICTURE.findall(text) if message["role"] == "user" else []:
        if os.path.isfile(file):  # said like this, a model looks at it instead of opening the file with bash
            text = text.replace(f"[Image #{number}] is in {file}", f"You can see [Image #{number}] below, so just "
                                f"look, no tool needed. Only to use it as a file: {file}")
            parts.append({"type": "text", "text": f"[Image #{number}]"})
            parts.append({"type": "image_url", "image_url": {"url": as_url(file)}})
    return {**message, "content": [{"type": "text", "text": text}, *parts]} if parts else message

def compact(focus: str) -> None:
    if sum(m["role"] == "assistant" for m in pp.messages) < 2:
        return note("Nothing to compact yet.")
    try:
        pp.compact(focus)
    except KeyboardInterrupt:
        print("\n\033[31mInterrupted\033[0m")

def entry(prompt: str, hint: str, foot, menu, at: int = 0, text: str = "", chat: bool = False, secret: bool = False):
    """The box you type in. menu(text) gives the rows below it: what you see, what you get. Esc gives None."""
    shut, quits, say = False, False, ""
    menu = functools.lru_cache(4)(menu)
    box = Buffer(multiline=True, history=history if chat else None, document=Document(text))
    on, chatting = KeyBindings(), Condition(lambda: chat)

    def rows() -> list[tuple[str, str]]:
        return [] if shut else menu(box.document.text_before_cursor)

    def typed(_) -> None:
        nonlocal at, shut, quits, say
        at, shut, quits, say = 0, False, False, ""

    def fill(text: str) -> None:
        box.document = Document(text + box.document.text_after_cursor, len(text))

    @on.add("enter")
    def _(event) -> None:
        found, text = rows(), box.text
        if found and found[at][1].endswith(" "):
            fill(found[at][1])
        elif text.endswith("\\") and chat:
            fill(text[:-1] + "\n")
        elif found or not chat and not menu("") or chat and text.strip():
            box.append_to_history()
            event.app.exit(found[at][1] if found else text.strip())

    @on.add("tab")
    def _(event) -> None:
        if rows() and chat:
            fill(rows()[at][1].strip() + " ")

    @on.add("up")
    @on.add("down")
    def _(event) -> None:
        nonlocal at, shut
        step = 1 if event.key_sequence[0].key == "down" else -1
        if rows():
            at = (at + step) % len(rows())
        else:
            box.auto_down() if step > 0 else box.auto_up()
            shut = True  # an old message that starts with / opens no menu

    @on.add("escape")
    def _(event) -> None:
        nonlocal shut
        shut = True
        if not chat:
            event.app.exit(None)

    @on.add("c-c")
    @on.add("c-d", filter=Condition(lambda: not box.text))
    def _(event) -> None:  # like Claude Code: once clears the box, twice exits
        nonlocal quits
        if not chat:
            event.app.exit(None)
        elif quits:
            event.app.exit(exception=EOFError)
        else:
            box.reset()
            quits = True

    @on.add("c-j")
    @on.add("escape", "enter")
    def _(event) -> None:
        box.insert_text("\n")

    @on.add("c-v", filter=chatting)
    def _(event) -> None:
        nonlocal say
        name = picture()
        box.insert_text(name + " " if name else "")
        say = "" if name else "No picture in the clipboard"

    @on.add("<bracketed-paste>")
    def _(event) -> None:
        text = event.data.replace("\r\n", "\n").replace("\r", "\n")
        try:
            files = shlex.split(text) if chat and "\n" not in text.strip() else []
        except ValueError:  # a quote without its partner
            files = []
        if files and all(map(is_picture, files)):  # a file dropped on the window
            text = " ".join(map(picture, files)) + " "
        box.insert_text(text)

    @on.add("s-tab", filter=chatting)
    def _(event) -> None:
        sys.argv.remove("--ask") if "--ask" in sys.argv else sys.argv.append("--ask")

    @on.add("c-o", filter=chatting)
    def _(event) -> None:
        global draft
        draft = box.text
        event.app.exit("/config thinking")

    def below() -> ANSI:
        found, top = rows(), max(0, at - 9)
        lines = [f"{RED}❯ {row}{OFF}" if n == at else f"{DIM}  {row}{OFF}"
                 for n, (row, _) in list(enumerate(found))[top:top + 10]]
        if quits or say:
            lines.append(f"{DIM}  {say or 'Press ctrl-c again to exit'}{OFF}")
        elif not chat:
            lines.append(f"{DIM}  {foot.replace('COUNT', str(len(found)))}{OFF}")
        return ANSI("\n".join(lines or foot()))

    box.on_text_changed += typed
    grey = ConditionalProcessor(AfterInput(hint, "#8a8a8a"), Condition(lambda: not box.text))
    start = ANSI(f"{BOLD}{prompt}❯{OFF} ")
    words = Window(BufferControl(box, [PasswordProcessor()] * secret + [grey]), wrap_lines=True,
                   dont_extend_height=True, get_line_prefix=lambda n, wrap: "  " if n or wrap else start)
    app = Application(Layout(HSplit([Window(height=1, char="─", style="#8a8a8a"), words,
                                     Window(height=1, char="─", style="#8a8a8a"),
                                     Window(FormattedTextControl(below), dont_extend_height=True)])),
                      key_bindings=on, erase_when_done=True)
    app.ttimeoutlen = app.timeoutlen = 0.05  # esc alone works at once
    return app.run()

def match(row: str, text: str) -> bool:
    return all(word in row.lower() for word in text.lower().split())

def pick(title: str, rows: list[str], at: int = 0, text: str = "", foot: str = "COUNT found, enter, esc") -> int:
    """Let the user choose a row. Esc gives -1."""
    row = entry(title + " ", "type to search", foot,
                lambda text: [(row, str(i)) for i, row in enumerate(rows) if match(row, text)], at, text)
    return -1 if row is None else int(row)

def setting(name: str) -> str:
    return config.get(name, SETTINGS[name][1])

def light() -> bool:  # some terminals say what they are
    say = {"light": True, "dark": False}
    return say.get(setting("colors"), os.getenv("COLORFGBG", "").endswith(("7", "15")))

def settle(words: str) -> None:
    """/config opens the menu, /config NAME takes the next choice, /config NAME CHOICE takes that one."""
    name, _, choice = words.partition(" ")
    names, row = list(SETTINGS), 0
    while row >= 0:
        if not words:
            rows = [f"{n:10}{setting(n):14}{SETTINGS[n][0]}" for n in names]
            row = pick("Settings", rows, row, foot="enter changes it, esc")
            name, choice = names[row], ""
        if row < 0 or name not in SETTINGS or choice and choice not in SETTINGS[name][1:]:
            break
        choices = SETTINGS[name][1:]
        config[name] = choice or choices[(choices.index(setting(name)) + 1) % len(choices)]
        write("apis.json", {**settings(), "config": config})
        rules()
        sys.argv[1:] = [a for a in sys.argv[1:] if a != "--ask"] + ["--ask"] * (setting("commands") == "ask me")
        if words:
            break
    if words and name == "thinking" and setting(name) == "shown" and last_thoughts:
        note(last_thoughts.pop().strip().replace("\n", "\n  "))
    for n in [name] if words and name in SETTINGS else names:
        note(f"{n:10}{setting(n):14}{SETTINGS[n][0]}")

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
            def levels(m: dict) -> list[str] | None:  # None: it can not think
                ways = m.get("reasoning_options") or []
                said = [v for way in ways for v in way.get("values") or [] if v]
                off = any(way["type"] == "toggle" for way in ways) and "none" not in said
                return ["none"] * off + said if m.get("reasoning") else None
            known[api] = {"name": p["name"], "base": base.rstrip("/"), "env": p["env"][:1], "models": {
                i: [m["limit"]["context"], *(m.get("cost", {}).get(k, 0) for k in ("input", "output")), levels(m)]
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
    if name not in apis():  # nothing is connected yet
        return {}
    api, known = apis()[name], catalog().get(name, {}).get("models", {})
    try:
        said = [m for m in get(api["base"] + "/models", headers(api), 8)["data"] if m.get("mode", "chat") == "chat"]
    except Exception as e:
        note(f"{name}: {e!r}" + ", so here is what models.dev knows" * bool(known))
        return known
    def bare(i: str) -> str:  # litellm/DeepSeek-V4-Pro and claude-opus-5[1m] have a plain name too
        return i.split("/")[-1].split("[")[0].lower()
    makers_last = sorted(catalog(), key=lambda n: n in FIRST and n != "openrouter")  # they know best
    others = {bare(i): m for n in makers_last for i, m in catalog()[n]["models"].items()}
    found = {}
    for m in said:
        size, _, _, levels = others.get(bare(m["id"]), [0, 0, 0, []])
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
    for old in ("reasoning_effort", "thinking"):
        pp.options.pop(old, None)
    if effort == "none" and "//api.deepseek.com" in api["base"]:  # its own way to say it
        pp.options["thinking"] = {"type": "disabled"}
    elif effort != "auto":
        pp.options["reasoning_effort"] = effort
    if not OWN_LIMIT:  # half the window, because pp only estimates
        os.environ["PP_COMPACT"] = str(min(367_000, (context or 128_000) // 2))
    now.update(api=name, model=model, effort=effort, context=context, env=ENV_SAYS)
    if keep:
        write("apis.json", {**settings(), "use": now})

def switch(api: str, name: str, about: list) -> None:
    """Take a model and keep the thinking level, if the new one knows it."""
    levels = about[3]
    keep = now["effort"] in ("auto", *(LEVELS if levels == [] else levels or []))
    use(api, name, now["effort"] if keep else "auto", about[0])

def model(name: str) -> None:
    names = list(apis())
    with ThreadPoolExecutor(8) as pool:
        lists = dict(zip(names, pool.map(offers, names)))
    all_of_them = [(n, i, m) for n in names for i, m in lists[n].items()]
    all_of_them.sort(key=lambda x: (x[0] != now["api"], x[1] != now["model"]))
    size = [f"{m[0] // 1000}K" if m[0] else "?" for _, _, m in all_of_them]
    rows = [f"{i:42} {n:16} {k:>6}" + f"   ${m[1]:g} in, ${m[2]:g} out" * bool(m[1])
            for (n, i, m), k in zip(all_of_them, size)]
    exact = [m for n, i, m in all_of_them if (n, i) == (now["api"], name)]
    if name and (exact or not any(match(row, name) for row in rows)) and now["api"] in names:
        switch(now["api"], name, (exact or [[0, 0, 0, []]])[0])
    elif not rows:
        return login("")
    else:
        row = pick("Model", rows + ["Connect another API ..."], text=name and name + " ")
        if row == len(rows):
            return login("")
        if row >= 0:
            switch(*all_of_them[row])
            if all_of_them[row][2][3] is not None:
                return effort("")
    note(f"Model: {now['model']}" if now["api"] in names else "No model yet. /model picks one, /login connects an API.")

def login(_: str) -> None:
    """Connect an API: choose it, give the key, choose a model."""
    known, mine = catalog(), settings()["apis"]
    ready = {n for n, p in known.items() if os.getenv("".join(p["env"]))}
    order = sorted(known, key=lambda n: (n not in mine, n not in ready, (FIRST + [n]).index(n), n))
    rows = [f"{known[n]['name'][:30]:32}{n:26}" + ("connected" if n in mine else "has a key" if n in ready else "")
            for n in order]
    row = pick("API", ["My own address: LiteLLM, Ollama, vLLM, anything that speaks the OpenAI format", *rows])
    if row < 0:
        return note("Nothing changed. /login connects an API, /model picks a model.")
    foot = "enter, esc"
    if row:
        name = order[row - 1]
        base, env = known[name]["base"], "".join(known[name]["env"])
    else:
        base, env = entry("Address ", "such as http://localhost:11434/v1", foot, lambda _: []) or "", ""
        base = base.rstrip("/")
        name = base.split("//")[-1].split("/")[0]
    found = os.getenv(env)
    hint = f"for {base}, or enter " + (f"to use ${env}" if found else "if it needs none")
    key = entry("Key ", hint, foot, lambda _: [], secret=True) if base else None
    if key is None:
        return note("Nothing changed.")
    key = key or (f"${env}" if found else "")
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
    if now["api"] not in apis():
        return note("No model yet. /model picks one, /login connects an API.")
    if level not in LEVELS:
        levels = offers(now["api"]).get(now["model"], [[]])[-1]
        if levels is None:
            return note(f"{now['model']} does not think, says models.dev. /effort high asks for it anyway.")
        levels = ["auto", *(levels or list(LEVELS)[1:])]
        rows = [f"{name:10}{LEVELS.get(name, ('', ''))[1]}" for name in levels]
        row = pick("Thinking", rows, levels.index(now["effort"]) if now["effort"] in levels else 0)
        level = levels[row] if row >= 0 else now["effort"]
    if level != now["effort"]:
        use(now["api"], now["model"], level, now["context"])
    note(f"Model: {now['model']}, thinking: {level}")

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

def limit() -> int:
    return int(os.getenv("PP_COMPACT", 367_000))

def full() -> str:  # counted like pp.py does it, so 100% is where it compacts
    return f"{len(str(pp.messages[2:]).encode()) / 3 / limit():.0%}"

def branch() -> str:
    try:
        said = subprocess.run(["git", "--no-optional-locks", "status", "--porcelain=v2", "--branch"], timeout=1,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace").stdout
    except (OSError, subprocess.TimeoutExpired):  # no git, or a very big project
        return ""
    head = re.search("^# branch.head (.*)", said, re.M)
    return f"git:({head[1]}{'*' * bool(re.search('^[^#]', said, re.M))})" if head else ""

def status(where: str) -> list[str]:
    """The lines below the box: the model and the project, how full it is, the mode."""
    spent, tokens = (sum(u.get(key) or 0 for u in pp.usage) for key in ("cost", "total_tokens"))
    minutes, level = int(time.time() - born) // 60, now["effort"]
    cells = min(10, -(-int(full()[:-1]) // 10))
    look = RED if cells > 7 else ""
    first = [f"{RED}[{now['model']} {LEVELS.get(level, ' ')[0]} {level}]{OFF}", where,
             f"{minutes // 60}h {minutes % 60}m" if minutes > 59 else f"{minutes}m", now["api"]]
    bar = f"{look}{'█' * cells}{DIM}{'░' * (10 - cells)}{OFF} {look}{full()}{OFF}"
    second = [f"{DIM}Context{OFF} {bar} {DIM}of {limit() // 1000}K{OFF}",
              f"{DIM}Tokens{OFF} {tokens / 1000:.1f}K" * bool(tokens), f"${spent:.3f}" * bool(spent)]
    mode = f"{GREEN}▸ ask before each command" if "--ask" in sys.argv else f"{RED}▸▸ bypass permissions on"
    lines = ["  " + f" {DIM}│{OFF} ".join(filter(None, line)) for line in (first, second)]
    lines.append(f"  {mode}{OFF} {DIM}(shift+tab to cycle) · / for commands{OFF}")
    return {"full": lines, "one line": lines[:1], "hidden": [""]}[setting("status")]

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

def suggest(text: str) -> list[tuple[str, str]]:
    """The menu of the chat box: commands after /, files after @."""
    if text[:1] == "/" and not re.search(r"\s", text):
        found = sorted((c for c in COMMANDS if text[1:] in c), key=lambda c: not c.startswith(text))
        is_now = {"/model": f", now {now['model']}", "/effort": f", now {now['effort']}"}
        return [(f"{c:12}{COMMANDS[c][1]}{is_now.get(c, '')}", c) for c in found]
    word = re.search(r"(?:^|\s)@(\S*)$", text)
    files = sorted((f for f in here() if word[1].lower() in f.lower()), key=len) if word else []
    return [(f, text[:word.start(1)] + f + " ") for f in files[:200]]

def help_me(_: str) -> None:
    for name, (_, about) in COMMANDS.items():
        note(f"{name:12}{about}")
    note("""
  @FILE       find a file
  !COMMAND    run it yourself, the output goes along with your next message
  esc         stop. What you type while pp works goes in at its next step
  ctrl-v      paste a picture. Or drop a file on the window, or write @FILE
  ctrl-j      a new line, or \\ and enter
  ctrl-o      show or hide what the model thinks
  shift-tab   ask before each command, or not
  ctrl-c      twice to exit""")

COMMANDS = {"/model": (model, "pick a model"), "/login": (login, "connect another API"),
            "/effort": (effort, "how hard the model thinks"),
            "/config": (settle, "settings: show or hide thinking, diffs, output, status ..."),
            "/usage": (usage, "context, tokens and cost"), "/new": (new, "start over"),
            "/resume": (resume, "go on with an older chat in this folder"),
            "/undo": (undo, "take back your last message and what pp did to your files"),
            "/compact": (compact, "sum up a long chat, /compact KEEP says what matters"),
            "/copy": (copy, "copy the last answer"), "/help": (help_me, "all of this and the keys"),
            "/exit": (None, "or ctrl-c twice")}
ALIAS = {"/clear": "/new", "/rewind": "/undo", "/cost": "/usage", "?": "/help", "/quit": "/exit", "exit": "/exit",
         "quit": "/exit"}
pp.options["stream_options"] = {"include_usage": True}
config = settings().get("config", {})
if setting("commands") == "ask me" and "--ask" not in sys.argv:
    sys.argv.append("--ask")
rules()

going_on = pp.ONCE == "-c"  # pp -c goes on with the last chat
if going_on:
    pp.ONCE = ""
last = settings()["use"]
if last.get("api") in apis() and last["env"] == ENV_SAYS:  # until you set another PP_BASE or PP_MODEL
    use(last["api"], last["model"], last["effort"], last["context"], keep=False)
elif not FROM_ENV and sys.stdout.isatty():
    model("")

def box() -> str:
    global draft, aside, going_on
    if len(pp.messages) > 1:
        save()
        page.out.write("\a" * (setting("ready") == "beep"))
    else:
        new("")
    if going_on:
        print()
        resume("last")
    going_on = False
    here.cache_clear()
    where, hint = branch(), f'Try "{random.choice(TRY)}"' if len(pp.messages) == 1 else ""
    while True:
        page.end()
        print()
        start, draft, typing.typed = draft or typing.typed, "", ""
        text = typing.queue.pop(0) if typing.queue else entry(
            "", hint, lambda: status(where), suggest, text=start, chat=True)
        sent(text)
        name, _, rest = text.partition(" ")
        name = ALIAS.get(name, name)
        if name == "/exit" and not rest:
            raise EOFError
        if text[0] == "!":
            aside += shell(text[1:].strip())
        elif name in COMMANDS:
            COMMANDS[name][0](rest.strip())
            aside = "" if name in ("/new", "/resume") else aside
        else:
            turns.append({"text": text, "messages": list(pp.messages), "files": {}})
            del turns[:-50]
            text, aside = attach(text) + aside, ""
            return text
