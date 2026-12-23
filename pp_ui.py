"""Optional looks for pp.py: keep this file next to it for an input box, menus, Markdown and diffs."""
from __future__ import annotations
import asyncio, atexit, base64, contextlib, difflib, functools, glob, gzip, io, itertools, json, os, random, re
import select, shlex, shutil, signal, subprocess, sys, tempfile, termios, threading, time, types
import urllib.error, urllib.request
import __main__ as pp
from concurrent.futures import ThreadPoolExecutor
from typing import NamedTuple
from pp_start import gist, prompts, spell_out

NORMAL = termios.tcgetattr(0)

def keys(busy: bool) -> None:
    """While there is no box, nothing you type is shown, but it is not lost. And esc sends SIGQUIT."""
    mode = termios.tcgetattr(0)
    mode[0] = NORMAL[0] & ~(termios.ICRNL if busy else 0)
    mode[3] = NORMAL[3] & ~(termios.ICANON | termios.ECHO | termios.IEXTEN if busy else 0)  # IEXTEN: ctrl-o, ctrl-v
    mode[6][termios.VQUIT] = b"\033" if busy else NORMAL[6][termios.VQUIT]
    termios.tcsetattr(0, termios.TCSADRAIN, mode)
    if os.isatty(1):  # pastes come with marks around them all the time, so no line of one is ever taken for a message
        os.write(1, b"\033[?2004" + b"lh"[busy:][:1])

signal.pthread_sigmask(signal.SIG_BLOCK, [signal.SIGQUIT])  # commands inherit this, so only the thread sees esc
atexit.register(keys, busy=False)
keys(busy=True)  # first of all, so that nothing you type is lost while the rest loads
try:
    from prompt_toolkit import ANSI, Application
    from prompt_toolkit.buffer import Buffer
    from prompt_toolkit.document import Document
    from prompt_toolkit.filters import Condition
    from prompt_toolkit.history import InMemoryHistory
    from prompt_toolkit.input.ansi_escape_sequences import ANSI_SEQUENCES
    from prompt_toolkit.key_binding import KeyBindings
    from prompt_toolkit.keys import Keys
    from prompt_toolkit.layout import BufferControl, ConditionalContainer, FormattedTextControl, HSplit, Layout, Window
    from prompt_toolkit.layout.processors import AfterInput, ConditionalProcessor, PasswordProcessor
    from rich.cells import cell_len, set_cell_size
    from rich.console import Console
    from rich.markdown import Markdown
    from rich.segment import Segment
    from rich.table import Column, Table
    from rich.text import Text
    from rich.theme import Theme
except ImportError:
    sys.exit("pp_ui.py needs two packages: python3 -m pip install rich prompt_toolkit\n"
             "Or delete pp_ui.py, pp.py works alone.")

os.environ["PROMPT_TOOLKIT_NO_CPR"] = "1"  # do not ask the terminal where the cursor is, late answers look like typing
ANSI_SEQUENCES.update({"\033[27;2;13~": Keys.ControlJ, "\033[13;2u": Keys.ControlJ})  # shift-enter, if yours sends it
LEVELS = {"auto": ("◌", "whatever the server does by itself"), "none": ("○", "do not think, just answer"),
          "minimal": ("◔", "a moment"), "low": ("◔", "a little"), "medium": ("◑", "some"),
          "high": ("◕", "a lot"), "xhigh": ("●", "even more"), "max": ("●", "all it can")}
RED, GREEN, OFF, BOLD, DIM = "\033[38;5;167m", "\033[38;5;71m", "\033[0m", "\033[1m", "\033[2m"
FACE = ["█▀█▀█ " * 2, "█████ " * 2, "██    " * 2]  # two letters p with eyes
TRY = ["fix the failing tests", "what does this project do?", "find the slowest part of this code", "write a README"]
SETTINGS = {  # name: what it is about, then the choices. The first one is what you get
    "thinking": ["what the model thinks", "hidden", "shown"],
    "diffs": ["what a command changed in your files", "shown", "hidden"],
    "bash": ["the commands that pp runs. hidden: their output too", "shown", "one line", "hidden"],
    "output": ["what a command printed", "5 lines", "20 lines", "all", "hidden"],
    "commands": ["before pp runs one", "no questions", "ask me"],
    "ready": ["when pp is done or asks you", "quiet", "beep", "notify"],
    "rules": ["your own, from ~/.pp, Claude Code or Codex", "read", "ignored"],
    "status": ["the lines below the box", "full", "one line", "hidden"],
    "title": ["the chat in the tab of the terminal", "shown", "hidden"],
    "colors": ["for a dark or a light terminal", "auto", "dark", "light"],
    "intro": ["the two p walk in when pp starts", "first time", "always", "never"]}
SKIP = {"node_modules", "venv", "env", "__pycache__", "dist", "build", "target", "vendor"}
HOME = os.path.expanduser("~/.pp")
CHATS = f"{HOME}/" + os.getcwd().replace("/", "-")[-200:]
a_name = lambda: f"{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}.json"
chat = a_name()
aside, born = "", time.time()  # aside goes along with your next message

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

def paint(what, wide: int = 0) -> str:
    """What rich makes of it, as text with color codes."""
    console = Console(file=io.StringIO(), force_terminal=True, width=wide or shutil.get_terminal_size().columns,
                      theme=Theme({"markdown.code": "bold cyan"}))  # rich puts it on black
    console.print(what)
    return console.file.getvalue()

@functools.lru_cache(4)
def markdown(text: str, wide: int, theme: str) -> str:
    return paint(Block(text, code_theme=theme, hyperlinks=False), wide)

def dim(text: str) -> str:
    return re.sub("[^\n]+", lambda line: f"{DIM}{line[0]}{OFF}", text)

class Page:
    """Stands in for stdout. What is done goes above the box, what still grows is drawn right on top of it."""
    def __init__(self, out) -> None:
        self.out, self.lock = out, threading.RLock()
        self.ready = ""  # done, on its way to the terminal
        self.text = ""  # Markdown that still grows. The model's words have no color codes, rich draws those
        self.what, self.start, self.thoughts = "", 0.0, ""  # what pp is busy with, and since when
        self.log, self.said = "", ""  # where the running command writes to, and what the model said in this step
        self.model = self.open = False  # it is the model that talks, and you see what it thinks

    def __getattr__(self, name: str):
        return getattr(self.out, name)

    def busy(self, what: str) -> None:
        self.end()
        if sys.stdout is self:
            talk.measure()
            self.what, self.start, self.open = what, time.time(), setting("thinking") == "shown"
            talk.start()

    def write(self, words: str) -> None:
        words = words.replace("\033[31mKeyboardInterrupt() ", "\033[31mInterrupted")
        if self.model and words[:1] == "\n" and words[1:]:  # pp.py starts a new line, then the model speaks
            self.write("\n")
            words = words[1:]
        thought = re.fullmatch("\033\\[2m(.*)\033\\[0m", words, re.S) if self.model else None
        if thought:  # pp.py prints them dim
            if not self.what:  # it said something in between
                self.busy("Thinking")
            with self.lock:
                self.thoughts += thought[1]
                if self.open:
                    self.put("\n" * (self.thoughts == thought[1]) + dim(thought[1]))
            return
        if self.what and not words.strip():
            return
        if self.model:
            self.said += words
        start, _, command = words.partition("\033[2m$ ")
        if command and not start.strip():
            self.end()
            return self.command(command[:-4])
        if self.what:
            self.end()
            self.put("\n")
            words = words.lstrip("\n")
        if "\033" in words or not (self.text + words).strip() or words.startswith("[retry: "):
            self.end()
            self.put(words)
        else:
            for letter in words:
                if self.text.endswith("\n\n") and not letter.isspace() and self.text.count("```") % 2 == 0:
                    self.end("\n")
                self.text += letter
            talk.refresh()

    def command(self, command: str) -> None:
        lines, asked = command.split("\n"), "--ask" in sys.argv  # what you say yes to is there as a whole
        most = len(lines) if asked else {"shown": 4, "one line": 1}.get(setting("bash"), 0)
        if most > 1:
            lines[most:] = [f"… {len(lines) - most} more lines"] if len(lines) > most + 1 else lines[most:]
        elif most:
            room = self.wide() - 12
            lines = [lines[0][:room] + " …" * (len(lines) > 1 or len(lines[0]) > room)]
        if most:
            self.put(f"\n{GREEN}●{OFF} {BOLD}Bash{OFF} {DIM}" + "\n  ".join(lines) + f"{OFF}\n")
        if not asked:
            self.busy("Running")

    def wide(self) -> int:
        return shutil.get_terminal_size().columns

    def look(self, text: str) -> str:
        return markdown(text, self.wide(), "ansi_light" if light() else "ansi_dark")

    def end(self, gap: str = "") -> None:
        with self.lock:
            if self.text:
                self.ready += self.look(self.text) + gap
            if self.thoughts:
                last_thoughts[:] = [self.thoughts]
                if self.open:
                    self.ready += "\n"
                elif (seconds := time.time() - self.start) > 1:
                    self.ready += f"\n{DIM}✻ Thought for {seconds:.0f}s (ctrl-o to see it){OFF}\n"
            self.text = self.what = self.thoughts = ""
        self.put("")

    def think_aloud(self) -> None:
        """Show or hide what the model thinks, also what it thinks right now, or thought last."""
        change("thinking", "hidden" if setting("thinking") == "shown" else "shown")
        with self.lock:
            old, self.open = self.open, setting("thinking") == "shown"
            if self.thoughts and self.open != old:
                self.put("\n" + dim(self.thoughts) * self.open)
            elif self.open and talk.idle and last_thoughts:
                self.put("\n" + dim(last_thoughts.pop().strip()) + "\n")

    def put(self, words: str) -> None:
        with self.lock:
            self.ready += words
        if not talk.refresh():
            self.spill(whole_lines=False)

    def spill(self, whole_lines: bool = True) -> None:
        with self.lock:
            end = self.ready.rfind("\n") + 1 if whole_lines else len(self.ready)
            done, rest = self.ready[:end], self.ready[end:]
            colors = "".join(re.findall(r"\033\[[0-9;]*m", done.rpartition(OFF)[2])) if rest else ""
            self.out.write(done + OFF * bool(colors))  # the box in between would lose them
            self.out.flush()
            self.ready = colors + rest

    def frame(self, rows: int) -> str:
        """The last rows of what is not above the box yet."""
        with self.lock:
            ready, text, what = self.ready, self.text, self.what
        lines = text.split("\n")
        if len(lines) > 2 * rows:  # drawing it all, many times a second, would take too long
            fences = [line for line in lines[:-2 * rows] if line.lstrip().startswith("```")]
            text = "\n".join(fences[-1:] * (len(fences) % 2) + lines[-2 * rows:])
        seen = "\n".join(ready.rsplit("\n", rows)[1 if ready.count("\n") >= rows else 0:])
        seen += self.look(text) if text.strip() else ""
        if what:
            spent = time.time() - self.start
            seen += "\n" * (what != "Running" or setting("bash") == "hidden")
            seen += "".join(f"  {DIM}{line}{OFF}\n" for line in self.tail(5)) if what == "Running" else ""
            whole = time.time() - talk.since
            whole = f", {clock(whole)} in all" * (whole > spent + 5)
            turning = "◐◓◑◒"[int(spent * 6) % 4]
            seen += f"{RED}{turning} {what}…{OFF} {DIM}{clock(spent)}{whole} (esc to stop){OFF}"
        return "\n".join(seen.rstrip("\n").split("\n")[-rows:])

    def tail(self, most: int) -> list[str]:
        """What the running command wrote last."""
        if not self.log or "hidden" in (setting("bash"), setting("output")):
            return []
        try:
            with open(self.log, "rb") as f:
                f.seek(max(0, os.path.getsize(self.log) - 4000))
                lines = plain(f.read().decode(errors="replace")).split("\n")
        except OSError:  # it is done
            return []
        lines = [line.rstrip("\r").rpartition("\r")[2].expandtabs(4) for line in lines]
        return [set_cell_size(line, min(self.wide() - 3, cell_len(line))) for line in lines if line.strip()][-most:]

def plain(text: str) -> str:
    """Without color codes and other things that a terminal would obey."""
    return re.sub(r"\033\][^\a\033]*(\a|\033\\)|\033\[[0-9;?]*[a-zA-Z]|[\0-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text)

def clock(seconds: float) -> str:
    minutes, seconds = divmod(int(seconds), 60)
    if minutes > 59:
        return f"{minutes // 60}h {minutes % 60}m"
    return f"{minutes}m {seconds}s" if minutes else f"{seconds}s"

class Talk:
    """The box at the bottom. It has a thread of its own, so you can type at any time, also while pp works."""
    def __init__(self) -> None:
        self.typed = 0.0  # when you touched a key
        self.text, self.said, self.news = "", [], threading.Condition()  # said: what waits for pp to hear it
        self.app = self.loop = self.thread = None
        self.idle, self.stopped, self.since = False, 0.0, time.time()  # since: when you sent the last message
        self.working, self.wish = True, False  # may esc stop it right now, or as soon as it can be stopped?
        self.hint, self.where, self.full = "", "", "0%"

    def measure(self) -> None:
        weigh()
        self.full = full()

    def start(self) -> None:
        if not self.thread:
            self.leave = False
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()

    def run(self) -> None:
        try:
            while not self.leave:
                key = entry("", self.grey, lambda: status(self.where), suggest, text=self.text, chat=True)
                if key in ASIDE:  # not a message, only another way to write one
                    self.text = ASIDE[key](self.text)
        except BaseException as e:  # without a box there is nothing to wait for
            self.say(SystemExit(f"The box broke: {e!r}"))

    def stop(self) -> None:
        """Take the box away, for a menu or a command of yours. What you typed comes back with it."""
        if self.thread and self.thread is not threading.current_thread():
            self.leave = True
            while self.thread.is_alive():
                self.call(self.quit)
                self.thread.join(0.02)
            self.thread = None
            page.spill(whole_lines=False)

    def quit(self) -> None:
        if self.app and self.app.is_running and not self.app.is_done and self.leave:
            self.app.exit()

    def call(self, what) -> None:
        try:
            if self.loop:
                self.loop.call_soon_threadsafe(what)
        except RuntimeError:  # it is closing down
            pass

    def up(self, app: Application) -> None:
        """The box is there: from now on others can reach it."""
        self.app, self.loop = app, asyncio.get_running_loop()
        async def tick() -> None:
            while True:
                await asyncio.sleep(0.12)
                if page.what:
                    app.invalidate()
        app.create_background_task(tick())
        self.loop.call_soon(self.above)

    def refresh(self) -> bool:
        """Something changed. False if there is no box, so that it can go straight to the terminal."""
        if self.thread:
            self.call(self.above)
        return bool(self.thread)

    def above(self) -> None:
        """Move what is done above the box. The terminal stays as it is, so no key gets lost on the way."""
        app = self.app
        if not (app and app.is_running) or app.is_done or app._running_in_terminal:
            return
        if "\n" not in page.ready:
            return app.invalidate()
        page.out.write("\033[?2026h")  # show it all at once
        page.out.flush()
        app.renderer.erase()
        page.spill()
        app._redraw()
        page.out.write("\033[?2026l")
        page.out.flush()

    def grey(self) -> str:
        return self.hint if self.idle else "pp hears you at its next step"

    def frame(self) -> str:
        rows, columns = self.app.output.get_size() if self.app else (24, 80)
        taken = sum(1 + len(line) // columns for line in self.text.split("\n")) + len(self.said)
        return page.frame(max(1, rows - 8 - min(taken, rows - 9)))

    def waiting(self) -> str:
        room, rows, later = max(10, page.wide() - 30), [""], False
        for text in [text for text in self.said if isinstance(text, str)]:
            later = later or is_order(text)  # what you typed after a command waits with it
            rows.append(f"{BOLD}❯{OFF} {' '.join(text.split())[:room]}  {DIM}"
                        f"{'when pp is done' if later else 'goes in at the next step'}{OFF}")
        rows.append(f"  {DIM}up takes it back, esc sends it now{OFF}")
        return "" if self.idle or len(rows) < 3 else "\n".join(rows)

    def take_back(self) -> str:
        """What you said last, if pp has not heard it yet."""
        with self.news:
            return self.said.pop() if self.said and isinstance(self.said[-1], str) else ""

    def say(self, text) -> None:
        with self.news:
            self.said.append(text)
            self.news.notify()

    def hear(self) -> str:
        """Wait for what you say next."""
        self.working = False
        self.start()
        with self.news:
            self.idle, self.wish = not self.said, False
            self.refresh()
            while not self.said:
                self.news.wait(1)  # and look whether the window is still there
            self.idle, text = False, self.said.pop(0)
        if isinstance(text, BaseException):
            raise text
        return text

    def steer(self) -> str:
        """What you said while pp works, if it is for the model."""
        with self.news:
            text = self.said[0] if self.said else ""
            return self.said.pop(0) if isinstance(text, str) and text and not is_order(text) else ""

    def interrupt(self) -> None:
        """Esc or ctrl-c. The second one of two in a row must not stop what comes next."""
        if not self.idle and time.time() - self.stopped > 0.4:
            self.stopped = time.time()
            signal.pthread_kill(threading.main_thread().ident, signal.SIGINT)

    @contextlib.contextmanager
    def work(self):
        """Only in here esc and ctrl-c raise a KeyboardInterrupt. Anywhere else it could end pp."""
        before, self.working = self.working, True
        try:
            if self.wish:
                self.wish = False
                raise KeyboardInterrupt
            yield
        finally:
            self.working = before

    def stop_it(self, *_) -> None:
        if self.working:
            raise KeyboardInterrupt
        self.wish = True

def key_waiting() -> bool:
    return bool(select.select([0], [], [], 0)[0])

def wait_for_esc() -> None:
    while signal.sigwait([signal.SIGQUIT]):
        time.sleep(0.03)
        if key_waiting():  # more than esc: an arrow key
            termios.tcflush(0, termios.TCIFLUSH)
        else:
            os.killpg(0, signal.SIGINT)  # the same as ctrl-c

threading.Thread(target=wait_for_esc, daemon=True).start()
sys.stdout.reconfigure(errors="replace")  # half an emoji must not stop pp
page, last_thoughts, talk = Page(sys.stdout), [], Talk()
signal.signal(signal.SIGINT, talk.stop_it)
groups = []  # commands that still run, also servers in the background

def hit(group: int, how: int) -> bool:
    """Send a signal to a command and all it started. False if nothing of it is left."""
    try:
        os.killpg(group, how)
        return True
    except OSError:
        return False

def gone(*_) -> None:
    """The window closed: stop the commands too. Nobody sees what we write, and the box can not end by itself."""
    page.out, talk.thread = open(os.devnull, "w"), None
    end = threading.Timer(2, os._exit, [1])  # whatever happens
    end.daemon = True
    end.start()
    for group in groups:
        hit(group, signal.SIGHUP)
    sys.exit(1)

signal.signal(signal.SIGHUP, gone)
signal.signal(signal.SIGTERM, gone)

def bye() -> None:
    page.end()
    talk.stop()
    for text in filter(None, [*talk.said, talk.text]):
        note(f"Not sent: {text}")
    if len(pp.messages) > 1:
        note("pp -c goes on with this chat")
    untitle()

def last_things() -> None:
    do_later()
    if len(pp.messages) > 1:
        save()

if sys.stdout.isatty():
    sys.stdout = page
    atexit.register(bye)
atexit.register(lambda: last_things())

def is_order(text: str) -> bool:
    """A command of pp or of yours, not something to tell the model."""
    name = text.split()[0]
    return text[0] == "!" or ALIAS.get(name, name) in COMMANDS

def ask(messages: list[dict], tool_choice: str = "auto", run=pp.ask) -> dict:
    global chat, edited
    edited = []
    if tool_choice == "auto":
        while text := talk.steer():  # the model hears you now, not when all is done
            sent(text)
            messages.append({"role": "user", "content": attach(text)})
        step.clear()
    save()  # if the window closes now, nothing is lost
    title("◐")
    page.busy("Thinking" if tool_choice == "auto" else "Summing up")
    page.model, page.said = True, ""
    try:
        requests = len(pp.usage)
        with talk.work():
            reply = send(messages, tool_choice, run)
        if tool_choice == "none":  # /resume still has the whole chat, the short one goes on under a new name
            chat = a_name()
        elif len(pp.usage) > requests:
            weigh(pp.usage[-1].get("prompt_tokens") or 0)
        return reply
    finally:
        page.model = False
        page.end()

def send(messages: list[dict], tool_choice: str, run) -> dict:
    given = messages
    messages = [signed(m) for m in messages]
    look = [with_pictures(m) for m in messages] if pp.options["model"] not in blind else messages
    try:
        return run(look, tool_choice)
    except urllib.error.HTTPError as e:
        why = e.read()
        e.read = lambda *_: why  # pp.py shows it
        page.model = False
        if e.code in (400, 413) and re.search(rb"context|too (long|large)|maximum|max_tokens|token limit", why, re.I):
            print()
            note("Too long for this model, so pp makes it shorter.")
            for m in given:  # old output is what takes the space
                if m["role"] == "tool" and len(m["content"]) > 2000:
                    m["content"] = m["content"][:1000] + "\n... cut ...\n" + m["content"][-1000:]
            if tool_choice == "auto" and sum(m["role"] == "assistant" for m in given) > 1:
                pp.compact()
                page.busy("Thinking")
            page.model = True
            return run([signed(m) for m in given], tool_choice)
        if look == messages or not 399 < e.code < 429:
            raise
        reply = run(messages, tool_choice)  # it works without the pictures
        blind.add(pp.options["model"])
        print()
        note(f"{pp.options['model']} takes no pictures, so it only knows where the file is.")
        return reply

def signed(message: dict) -> dict:
    """Google signs the calls of its models and wants that back. No other API knows the field."""
    if "tool_calls" not in message or "//generativelanguage.googleapis.com" in pp.BASE:
        return message
    calls = [{k: v for k, v in call.items() if k != "extra_content"} for call in message["tool_calls"]]
    return {**message, "tool_calls": calls}

step = []  # what pp did since the last answer of the model, in case you stop it

def stopped() -> None:
    """pp.py forgets the step that you stopped. Tell the model what it had said and done, you have seen it too."""
    said = [f"You had said:\n{page.said.strip()}"] if page.said.strip() else []
    if said or step:
        pp.messages[-1]["content"] += "\n\nThis is how far you got. " + "\n\n".join(said + step)
    page.said = ""
    step.clear()

def nap(seconds: float) -> None:
    if not talk.thread and page.out.name == os.devnull:  # Python can lose the exit of gone(), so try again
        sys.exit(1)
    if seconds:
        with talk.work():
            time.sleep(seconds)

METER, EXIT = re.compile(r"\[exit (-?\d+)\] turn \d+, \[.*\]\Z"), re.compile(r"(\[exit -?\d+)[,\]]")

def meter(end: re.Match) -> str:
    """What the model hears after each command: how it went, how full the chat is, and what it cost so far."""
    used, says = pp.usage[-1:], [f"[exit {end[1]}"]
    if end[1] == "-14":
        says.append("stopped, the time was up: timeout_s sets a longer one")
    if used and used[0].get("total_tokens"):
        says.append(f"context {used[0]['total_tokens']:,} tokens, summed up at {limit():,}")
        says.append(f"{sum(u.get('total_tokens') or 0 for u in pp.usage):,} used in {len(pp.usage)} requests")
    if cost := sum(u.get("cost") or 0 for u in pp.usage):
        says.append(f"${cost:.4f}")
    says.append(f"{(time.time() - talk.since) / 60:.1f} min")
    return ", ".join(filter(None, [*says, own_edit()])) + "]"

edited, tidied = [], ""  # the chat as the model edited it in this step, and what to tell you about it

def own_edit() -> str:
    """The chat is a file that the model may edit. Say if that worked, or put the file back as it was."""
    global edited, tidied
    try:
        with open(pp.CHAT.name + "/chat") as f:
            chat = json.load(f)
        if chat == (edited or pp.messages[1:]):
            return ""
        chat, calls = with_words(chat), []
        for m in chat:  # an API takes no result without its call, and no call without its result
            if m["role"] == "tool" and m["tool_call_id"] in calls:
                calls.remove(m["tool_call_id"])
            elif m["role"] == "tool":
                raise ValueError(f"no call for the result {m['tool_call_id']}")
            elif calls or m["role"] not in ("user", "assistant"):
                raise ValueError(f"no result for the call {calls[0]}" if calls else f"role {m['role']}")
            else:
                calls = [c["id"] for c in m.get("tool_calls", [])]
        if calls or not chat:
            raise ValueError(f"no result for the call {calls[0]}" if calls else "nothing left")
        less = (len(str(edited or pp.messages[1:])) - len(str(chat))) // 3000
        tidied = f"pp made its own memory {less}K tokens shorter" if less > 0 else "pp edited its own memory"
        edited = chat
        says = f"your edit of the chat is in, {len(chat)} messages"
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
        chat, says = edited or pp.messages[1:], f"your edit of the chat did not work and is undone: {e!r}"
    with open(pp.CHAT.name + "/chat", "w") as f:
        json.dump(chat, f, indent=1)
    return says

def with_words(chat: list[dict]) -> list[dict]:
    """Pictures the model put into its chat become like yours: a file, and words that say where it is."""
    found = []
    for m in chat:
        parts = m.get("content") or ""
        if isinstance(parts, list):
            m["content"] = "\n\n".join(p["text"] for p in parts if p["type"] == "text")
            for url in [p["image_url"]["url"] for p in parts if p["type"] != "text"]:
                kind, _, data = url.partition(";base64,")
                with tempfile.NamedTemporaryFile(suffix="." + kind.rpartition("/")[2]) as f:
                    f.write(base64.b64decode(data, validate=True))
                    f.flush()
                    mark = picture(f.name) if data else ""
                if not mark:
                    raise ValueError("a picture is image_url: {url: data:image/png;base64,...}")
                found.append(attach(mark))
        elif not isinstance(parts, str):
            raise ValueError("content is text or a list of parts")
        else:
            m["content"] = parts
    chat = [m for m in chat if m["content"] or m["role"] != "user"]  # nothing but a picture was in it
    return chat + [{"role": "user", "content": "\n\n".join(found)}] * bool(found)

def bash(call: dict, run=pp.bash) -> dict:
    command = str(json.loads(call["function"]["arguments"]).get("command"))
    global tidied
    (before, whole), start, result, tidied = snapshot(command), time.time(), {}, ""
    if turns:
        turns[-1]["heard"] = True
    step.append(f"You ran this, and I stopped it:\n{command}")
    try:
        with talk.work():
            result = run(call)
        result["content"] = METER.sub(meter, result["content"])
        step[-1] = f"You ran:\n{command}\nIt printed:\n{result['content'][-3000:]}"
        return result
    finally:
        changes = [c for c in compare(before, snapshot(command)[0], start, whole)
                   if os.path.basename(pp.CHAT.name) not in c.path]  # its own memory is not a file of yours
        page.end()
        lines = [line for line in plain(result.get("content", "")).split("\n") if line.strip()]
        if lines and (end := EXIT.match(lines[-1])):  # how full the chat is, is for the model
            lines[-1:] = [end[1] + ", the time was up" * (end[1] == "[exit -14") + "]"] * (end[1] != "[exit 0")
        most = {"5 lines": 5, "20 lines": 20, "all": len(lines)}.get(setting("output"), 0)
        most = 0 if setting("bash") == "hidden" and "--ask" not in sys.argv else most
        most += most and len(lines) == most + 1  # one more line is no longer than saying so
        if lines and most:
            more = [f"… {len(lines) - most} more lines (ctrl-t)"] if len(lines) > most else []
            note("⎿  " + "\n     ".join(more + [line[:200] for line in lines[-most:]]))
        remember(changes)
        if setting("diffs") == "shown":
            show_changes(changes)
        if tidied:
            note(tidied)

def watch_window(done: threading.Event) -> None:
    """On Linux input() spins forever when the window closes, and then no signal reaches pp. So look from outside."""
    window = select.poll()
    window.register(0, 0)
    while not done.wait(0.5):
        if any(how & select.POLLHUP for _, how in window.poll(0)):
            for group in groups:
                hit(group, signal.SIGHUP)
            os._exit(1)

def yes_or_no(question: str) -> str:
    time.sleep(0.2)
    while time.time() - talk.typed < 1 and talk.text:  # do not take what you are typing for the answer
        time.sleep(0.1)
    talk.stop()
    title("❯")
    ring("run it?")
    answered_it = threading.Event()
    threading.Thread(target=watch_window, args=[answered_it], daemon=True).start()
    try:
        said = input(question).strip()
        if said.lower() in ("", "y", "yes", "n", "no"):
            return said[:1].lower()
        talk.say(said)  # more than an answer: no, and pp hears why
        return "n"
    finally:
        answered_it.set()
        keys(busy=True)
        title("◐")
        page.busy("Running")

def apart(command: list[str], **more) -> subprocess.Popen:
    """Run a command without a terminal: it can not take what you type, and a password prompt fails at once."""
    *bash, words = command
    with subprocess.Popen([*bash, answered(words)], **more, start_new_session=True) as p:
        groups.append(p.pid)
        page.log = more["stdout"].name
        try:
            if p.wait() == -signal.SIGALRM:  # the time is up, also for what it started
                hit(p.pid, signal.SIGKILL)
        except BaseException:  # esc, or the window closed
            hit(p.pid, signal.SIGINT)
            with contextlib.suppress(subprocess.TimeoutExpired):
                p.wait(0.25)
            hit(p.pid, signal.SIGKILL)
            with open(page.log, errors="replace") as f:
                step[-1] += f"\nIt had printed:\n{f.read()[-3000:]}"
            raise
        finally:
            page.log = ""
            if not hit(p.pid, 0):  # no server stays behind
                groups.remove(p.pid)
    return p

NINE = ("In nine parts, with exact names and numbers: 1 goals 2 key ideas 3 files, code 4 errors, fixes "
        "5 solved, checked 6 all I said before, limits word for word 7 to do 8 work now 9 next step. ")

def shorter(focus: str = "", run=pp.compact) -> None:
    """Like Claude Code: the model also hears which files it changed last, and where the whole chat is."""
    whole = f"{CHATS}/{chat}"
    run(NINE + focus)
    pp.old, pp.new = [], []
    files = {path for turn in turns for path in turn["files"] if os.path.isfile(path)}
    if files:
        last = sorted(files, key=os.path.getmtime, reverse=True)[:5]
        pp.messages[1]["content"] += "\n\nFiles you changed last, read them again if you need them: " + ", ".join(last)
    if os.path.isfile(whole):
        pp.messages[1]["content"] += f"\n\nIf a detail is missing, the whole chat before this is in {whole} (JSON)."
    weigh()

pp.compact = shorter
pp.ask, pp.bash, pp.input = ask, bash, yes_or_no  # the same, but you see what is going on
pp.sp, pp.time = types.SimpleNamespace(run=apart, DEVNULL=subprocess.DEVNULL), types.SimpleNamespace(sleep=nap)

MINE = re.compile(r"(\s*(?:(?:;|&&)\s*)?)(?:\S*/)?pp\s+(/[a-z]+(?:(?!\s+(?:\d?[<>]|#)|\s*[;&|<>)\n]).)*)")
HINT = ('pp() { case $1 in /*) echo "Run pp $1 as a command of its own, with nothing before it."; return 1;; '
        '*) command pp "$@";; esac; }; ')

def answered(words: str) -> str:
    """Put the answers of pp itself where a command starts with pp /config ... The rest is left to bash."""
    done = re.match(r"\s*(?:cd\s+[^\s;&|]+\s*&&)?", words)[0]
    at = len(done)
    while m := MINE.match(words, at):
        done, at = done + m[1] + "printf '%s\\n' " + shlex.quote(itself(m[2])), m.end()
    return HINT * bool(re.search(r"\bpp\s+/", words[at:])) + done + words[at:]

def itself(words: str) -> str:
    """What pp can change about itself when you ask for it. For the model /config, /effort and /model are commands."""
    try:
        name, *rest = shlex.split(words)
    except ValueError as e:
        return repr(e)
    key, choice, rest = (rest + [""])[0], " ".join(rest[1:]), " ".join(rest)
    if name == "/config":
        if (key, choice) == ("commands", "no questions"):
            return "Only the user can do that, with shift-tab or /config."
        if choice in SETTINGS.get(key, [])[1:]:
            change(key, choice)
            return f"Done, from now on it is like this: {key}, {SETTINGS[key][0]}: {choice}"
        return "pp /config NAME CHOICE changes one of these:\n" + "\n".join(
            f"{n}, {about}: {', '.join(c + ' (now)' * (c == setting(n)) for c in choices)}"
            for n, (about, *choices) in SETTINGS.items())
    if now["api"] not in apis():
        return "No API is connected. Only the user can do that, with /login."
    known = offers(now["api"])
    if name == "/effort":
        levels = known.get(now["model"], [[]])[-1]
        if levels is None and rest != "auto":
            return f"{now['model']} does not think, says models.dev. Only the user can ask for it anyway, with /effort."
        levels = ["auto", *(levels or list(LEVELS)[1:])]
        if rest in levels:
            think(rest)
        return f"Thinking: {now['effort']}. Choices: {', '.join(levels)}"
    if name == "/model":
        found = [rest] if rest in known else [m for m in known if match(m, rest)]
        if rest == now["model"]:
            return f"{rest} it is already."
        if rest and len(found) == 1:
            later.append(lambda: switch(now["api"], found[0], known[found[0]]))
            return f"Done: {found[0]} answers from the next message of the user on."
        some = found if rest and found else list(known)
        return (f"Now {now['model']}. pp /model NAME takes another one, or a part of its name that no other has. "
                f"{len(some)} to choose from: " + ", ".join(some[:80]))
    return "Only the user can type that. For you there are pp /config, pp /effort and pp /model."

later = []  # to do before your next message

def do_later() -> None:
    while later:
        later.pop(0)()

def tell(code: str) -> None:
    """Something for the terminal, not for you."""
    if sys.stdout is page:
        page.out.write(code)
        page.out.flush()

def title(sign: str) -> None:
    """Name the tab after the chat. ◐ means that pp works, ❯ that it waits for you."""
    global named
    if setting("title") == "shown" and sys.stdout is page:
        about = yours(pp.messages)[0] if len(pp.messages) > 1 else tilde(os.getcwd())
        tell("\033[22;0t" * (not named) + f"\033]0;{sign} {re.sub('[^ -~¡-￿]+', ' ', about[:200])[:50]}\007")
        named = True
    else:
        untitle()

def untitle() -> None:
    global named
    if named:
        tell("\033]0;\007\033[23;0t")  # give the tab its old name back
    named = False

named = False

def ring(what: str) -> None:
    """Get your attention, if you want that."""
    if setting("ready") != "quiet":
        words = f"pp: {' '.join(plain(what).split())[:150]}"
        tell(f"\033]9;{words}\a" if setting("ready") == "notify" else "\a")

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
    global aside
    if not turns:
        return note("Nothing to take back since pp started or since /new.")
    turn, back, ways = turns[-1], [], ["your last message"]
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
    unsay()
    note("Done. Your message is in the box again.")

def unsay() -> None:
    """Your last message goes from the chat back into the box."""
    global aside
    turn = turns.pop()
    talk.stop()
    aside = turn["aside"]
    pp.messages[:], talk.text = turn["messages"], turn["text"] + ("\n" + talk.text if talk.text else "")

def note(text: str) -> None:
    words = f"  \033[2m{text}\033[0m\n"
    if threading.current_thread() is talk.thread:  # a command of yours, while pp works
        page.put(words)
    else:
        print(words, end="")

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
    chat = a_name()
    folder = tilde(os.getcwd())
    level = f" with {now['effort']} effort" * (now["effort"] != "auto")
    print(f"\n {RED}{FACE[0]}{OFF}  {BOLD}pp{OFF} {DIM}50 lines{OFF}\n {RED}{FACE[1]}{OFF}  {DIM}{now['model']}{level}"
          f" · {now['api']}{OFF}\n {RED}{FACE[2]}{OFF}  {DIM}{folder} · /help{OFF}")
    if names := rules():
        note("\n  Rules: " + ", ".join(names))

def sent(text: str) -> None:
    if threading.current_thread() is not talk.thread:
        page.end()
    look = "grey15 on grey89" if light() else "grey82 on grey19"
    row = Table.grid(Column(width=2), Column(ratio=1), expand=True)
    row.add_row("❯", Text(text.expandtabs(4)))
    row.style = look
    page.put("\n" + paint(row))

def yours(messages: list[dict]) -> list[str]:
    said = [m["content"] for m in messages if m["role"] == "user" and not m["content"].startswith("Stopped.")
            and m["content"] != "Undid your edit"]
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
    all_of_it = [" ".join([row, *(m["content"] or "" for m in chats[n])]) for n, row in zip(names, rows)]
    row = 0 if words == "last" else pick("Chat", rows, text=words, find=all_of_it)
    if row < 0:
        return note("Nothing changed.")
    chat, pp.messages[1:] = names[row], chats[names[row]]
    turns.clear()
    pictures.clear()  # new ones get other numbers than those in this chat
    pictures.update((int(n), file) for m in pp.messages if m["role"] == "user"
                    for n, file in PICTURE.findall(m["content"]))
    note(f"Back to {rows[row][:16]}.")
    sent(yours(pp.messages)[-1][:300])
    if said := [m["content"] for m in pp.messages if m["role"] == "assistant" and m["content"]]:
        print()
        print(said[-1])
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
    start, end, rest = SYSTEM.partition("see an image_url.")
    pp.messages[0]["content"] = start + end + KNOW_YOURSELF + texts + rest
    return found + in_here

SYSTEM = pp.messages[0]["content"]
KNOW_YOURSELF = ("\n\nYou can change how you look and work yourself, when I ask: what I see of your commands (bash), "
                 "their output, thinking, diffs, colors, the model ... `pp /config` lists it all, `pp /config NAME "
                 "CHOICE` changes it, and there are `pp /effort LEVEL` and `pp /model NAME`. Run them with bash, "
                 "each as a command of its own. I type the same without pp: /config. A prompt I want to keep as "
                 "/NAME goes into ~/.pp/prompts/NAME.md, $ARGUMENTS in it is what I type after the name. What is "
                 "hidden from me, you still see. Your commands have no terminal: if one needs a password, ask me "
                 "to type !COMMAND. "
                 f"Your own code is {os.path.abspath(__file__)}, read it when I ask about pp.")
PICTURE = re.compile(r"\n+\[Image #(\d+)\] is in (" + re.escape(HOME) + r"/pictures/.+)$", re.M)
pictures, blind = {}, set()  # {number: file}, and the models that refuse them

def picture(source: str = "") -> str:
    """Keep a copy of a picture, from a file or from the clipboard, and return what stands for it in a message."""
    folder, kind = f"{HOME}/pictures", os.path.splitext(source)[1].lower() or ".png"
    number = max(pictures, default=0) + 1
    file = f"{folder}/{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}-{number}{kind}"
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
    pictures[number] = file
    return f"[Image #{number}]"

def is_picture(path: str) -> bool:
    return path.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp")) and os.path.isfile(path)

def attach(text: str) -> str:
    """Say where the pictures of a message are. with_pictures turns that into pictures when it is sent."""
    text = spell_out(text)
    for path in re.findall(r"(?:^|\s)@(\S+)", text):
        if is_picture(os.path.expanduser(path)):
            text = text.replace("@" + path, f"{path} {picture(os.path.expanduser(path))}", 1)
    numbers = dict.fromkeys(int(n) for n in re.findall(r"\[Image #(\d+)\]", text))
    return unfold(text) + "".join(f"\n\n[Image #{n}] is in {pictures[n]}" for n in numbers if n in pictures)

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

pastes = {}  # {mark: text}
PASTE = re.compile(r"\[(?:Pasted text|Old paste) #\d+ \+\d+ lines?\]")

def fold(text: str, name: str = "Pasted text") -> str:
    """Keep a long text and return the mark that stands for it in the box."""
    same = [mark for mark in pastes if mark.startswith("[" + name)]
    lines = len(text.splitlines())
    mark = next((mark for mark in same if pastes[mark] == text),
                f"[{name} #{len(same) + 1} +{lines} line{'s' * (lines != 1)}]")
    pastes[mark] = text
    return mark

def unfold(text: str) -> str:
    return PASTE.sub(lambda mark: pastes.get(mark[0], mark[0]), text)

UNSEEN = re.compile("[\u200b\u2060-\u2064\u202a-\u202e\u2066-\u2069\ufeff\U000e0000-\U000e007f]")  # hidden orders?

def paste(text: str) -> str:
    """What the box shows when you paste this: a picture, a mark, or the text if it is short."""
    text = UNSEEN.sub("", plain(re.sub("\r\n?", "\n", text)))
    try:
        files = shlex.split(text) if "\n" not in text.strip() else []
    except ValueError:  # a quote without its partner
        files = []
    if files and all(map(is_picture, files)):  # a file dropped on the window
        return " ".join(map(picture, files)) + " "
    return fold(text) + " " if len(text) > 800 or text.count("\n") > 3 else text

SAID = f"{HOME}/history.jsonl"

def recall() -> list[tuple[str, str]]:
    """What you said before in any folder, the oldest first: (folder, text)."""
    said = []
    try:
        with open(SAID, errors="replace") as f:
            lines = f.readlines()
    except OSError:
        return said
    for line in lines:
        try:
            old = json.loads(line)
            said.append((old["folder"], PASTE.sub(
                lambda m: fold(old["pastes"][m[0]], "Old paste") if m[0] in old["pastes"] else m[0], old["text"])))
        except (ValueError, KeyError, TypeError):  # half a line
            pass
    if sum(map(len, lines)) > 2_000_000:
        sizes = itertools.accumulate(len(line) for line in reversed(lines))
        with open(os.open(f"{SAID}.{os.getpid()}", os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o600), "w") as f:
            f.writelines(lines[-sum(size < 1_000_000 for size in sizes):])
        os.replace(f"{SAID}.{os.getpid()}", SAID)
    return said

class History(InMemoryHistory):
    """What the up arrow goes through: what you said in this folder, also before pp started."""
    def append_string(self, text: str) -> None:
        if self._storage[-1:] == [text] or ALIAS.get(text, text) == "/exit":
            return
        super().append_string(text)
        small = {m: pastes[m] for m in PASTE.findall(text) if len(pastes.get(m, "")) < 100_000 and m in pastes}
        text = PASTE.sub(lambda m: m[0] if m[0] in small or m[0] not in pastes else
                         f"(here were {len(pastes[m[0]]):,} letters, too many to keep)", text)
        line = {"folder": os.getcwd(), "text": re.sub(r"\[Image #\d+\] ?", "", text).strip(), "pastes": small}
        if not line["text"]:
            return
        try:
            os.makedirs(HOME, 0o700, exist_ok=True)
            with open(os.open(SAID, os.O_CREAT | os.O_WRONLY | os.O_APPEND, 0o600), "a") as f:
                f.write(json.dumps(line) + "\n")
        except OSError:
            pass

history = History([text for folder, text in recall() if folder == os.getcwd()])

def search(text: str) -> str:
    """Let the user choose from all they ever said, this folder first."""
    said = {}
    for folder, old in recall():
        said.pop(old, None)
        said[old] = folder
    found = sorted(reversed(list(said.items())), key=lambda x: x[1] != os.getcwd())
    rows = [set_cell_size(" ".join(old.split()), 70) + (tilde(folder) if folder != os.getcwd() else "")
            for old, folder in found]
    row = pick("Search", rows, find=[unfold(old) for old, _ in found])
    return found[row][0] if row >= 0 else text

def edit(text: str) -> str:
    """Let the user write in their own editor."""
    tool = os.getenv("VISUAL") or os.getenv("EDITOR") or next(filter(shutil.which, ("nano", "vim", "vi")), "")
    if re.search(r"(^|/)(code|cursor|windsurf|zed|subl)$", tool):  # a window of its own
        tool += " --wait"
        page.out.write(f"  {DIM}Close the file when you are done. Waiting for {tool} ...{OFF}\n")
        page.out.flush()
    with tempfile.TemporaryDirectory() as folder:
        with open(f"{folder}/message.md", "w", errors="replace") as f:
            f.write(unfold(text))
        keys(busy=False)
        try:
            if not subprocess.run([*shlex.split(tool), f.name]).returncode:
                with open(f.name, errors="replace") as f:
                    new = f.read().rstrip()
                for mark in PASTE.findall(text):  # what you did not touch is short again
                    new = new.replace(pastes.get(mark, mark).rstrip(), mark)
                return new
        except (OSError, ValueError) as e:
            note(f"$EDITOR is {tool!r}: {e!r}")
        finally:
            keys(busy=True)
    return text

def look_back(text: str) -> str:
    """Show the whole chat, with all that the commands printed."""
    with tempfile.NamedTemporaryFile("w", suffix=".md", errors="replace") as f:
        f.write(transcript() + "\n\n".join(["", *step]))
        f.flush()
        keys(busy=False)
        with contextlib.suppress(OSError, ValueError):
            subprocess.run([*shlex.split(os.getenv("PAGER") or "less"), f.name], env={**os.environ, "LESS": "-R +G"})
        keys(busy=True)
    return text

ASIDE = {"\x12": search, "\x07": edit, "\x14": look_back}  # ctrl-r, ctrl-g and ctrl-t

def transcript() -> str:
    """The chat as Markdown: what you said, the commands, the answers. Not the rules."""
    def block(text: str, kind: str = "") -> str:
        fence = "`" * max(3, 1 + max(map(len, re.findall("`+", text)), default=0))
        return f"{fence}{kind}\n{text}\n{fence}"
    parts, who = [f"# pp, {chat[:10]}", f"{now['model']} in {tilde(os.getcwd())}"], ""
    for m in pp.messages[1:]:
        if m["role"] != "tool" and m["role"] != who:
            who = m["role"]
            parts.append("## You" if who == "user" else "## pp")
        text = m["content"] or ""
        if m["role"] == "tool":
            text = block(text)
        elif text.startswith("Stopped. Redo only if I ask."):
            text = "*Interrupted*" + text[28:]
        parts += [PICTURE.sub(r"\n\n![Image #\1](<\2>)", text)] * bool(text)
        parts += [block(json.loads(c["function"]["arguments"])["command"], "bash") for c in m.get("tool_calls", [])]
    return "\n\n".join(parts) + "\n"

def export(name: str) -> None:
    """Write the chat to a file."""
    if len(pp.messages) < 2:
        return note("Nothing to export yet.")
    path = os.path.abspath(os.path.expanduser(name or f"pp-{time.strftime('%Y-%m-%d-%H%M%S')}.md"))
    try:
        with open(path, "x", errors="replace") as f:
            f.write(transcript())
        note(f"The chat is in {short(path)}")
    except OSError as e:
        note(f"{short(path)}: {e.strerror}")

def compact(focus: str) -> None:
    if sum(m["role"] == "assistant" for m in pp.messages) < 2:
        return note("Nothing to compact yet.")
    pp.compact(focus)

def entry(prompt: str, hint: str, foot, menu, at: int = 0, text: str = "", chat: bool = False, secret: bool = False,
          more: str = ""):
    """The box you type in. menu(text) gives the rows below it: what you see, what you get. Esc gives None."""
    talk.stop()  # unless this is it
    shut, quits, back, say = False, False, False, ""
    menu = functools.lru_cache(4)(menu)
    box = Buffer(multiline=True, history=history if chat else None, document=Document(text))
    on, chatting = KeyBindings(), Condition(lambda: chat)
    mark = re.compile(rf"({PASTE.pattern}|\[Image #\d+\])$")
    after_mark = Condition(lambda: chat and bool(mark.search(box.document.text_before_cursor.rstrip(" "))))
    right_after = after_mark & Condition(lambda: box.document.text_before_cursor[-1:] == "]")

    def rows() -> list[tuple[str, str]]:
        nonlocal at
        found = [] if shut else menu(box.document.text_before_cursor)
        at = max(0, min(at, len(found) - 1))
        return found

    def typed(_) -> None:
        nonlocal at, shut, quits, back, say
        at, shut, quits, back, say = 0, False, False, False, ""
        if chat:
            talk.text, talk.typed = box.text, time.time()

    def fill(text: str) -> None:
        box.document = Document(text + box.document.text_after_cursor, len(text))

    def fill_all(text: str) -> None:
        box.document = Document(text)

    @on.add("enter")
    def _(event) -> None:
        found, text = rows(), box.text
        if found and found[at][1].endswith(" "):
            fill(found[at][1])
        elif text.endswith("\\") and chat:
            fill(text[:-1] + "\n")
        elif found or not chat and not menu("") or chat and text.strip():
            text = found[at][1] if found else text.strip()
            if chat:
                history.append_string(text)
                box.reset()
                talk.text = ""
                if talk.idle or not at_once(text):
                    talk.say(text)
            else:
                event.app.exit(text)

    @on.add("tab")
    def _(event) -> None:
        if rows() and chat:
            fill(rows()[at][1].strip() + " ")

    @on.add("up")
    @on.add("down")
    @on.add("c-r", filter=~chatting)
    def _(event) -> None:
        nonlocal at, shut
        step = -1 if event.key_sequence[0].key == "up" else 1
        if rows():
            at = (at + step) % len(rows())
        elif step < 0 and not talk.idle and box.document.on_first_line and (text := talk.take_back()):
            fill_all(text + ("\n" + box.text if box.text else ""))
        else:
            box.auto_down() if step > 0 else box.auto_up()
            shut = True  # an old message that starts with / opens no menu

    @on.add("escape")
    def _(event) -> None:
        nonlocal shut, back
        if not chat:
            event.app.exit(None)
        elif rows():  # only close the menu
            pass
        elif not talk.idle:
            talk.interrupt()
        elif not box.text and turns:
            if back:
                talk.say("/undo")
            back = not back
        shut = True

    @on.add("c-c")
    @on.add("c-d", filter=Condition(lambda: not box.text))
    def _(event) -> None:  # like Claude Code: it stops pp. Or else once clears the box, twice exits
        nonlocal quits
        if not chat:
            event.app.exit(None)
        elif not talk.idle:  # esc sends what waits, this one gives it back to you
            while text := talk.take_back():
                fill_all(text + ("\n" + box.text if box.text else ""))
            talk.interrupt()
        elif quits:
            talk.say(EOFError())
        else:
            box.reset(append_to_history=True)  # the up arrow brings it back
            talk.text, quits = "", True

    @on.add("c-r", filter=chatting)
    @on.add("c-g", filter=chatting)
    @on.add("c-t", filter=chatting)
    def _(event) -> None:
        event.app.exit(event.data)

    @on.add("backspace", filter=right_after)
    @on.add("c-w", filter=after_mark)
    @on.add("escape", "backspace", filter=after_mark)
    def _(event) -> None:  # half a mark would stand for nothing
        before = box.document.text_before_cursor
        box.delete_before_cursor(len(before) - mark.search(before.rstrip(" ")).start())

    @on.add("c-j")
    @on.add("escape", "enter")
    def _(event) -> None:
        box.insert_text("\n")

    @on.add("c-v", filter=chatting)
    def from_clipboard(event) -> None:
        nonlocal say
        name = picture()
        box.insert_text(name + " " if name else "")
        say = "" if name else "No picture in the clipboard"

    @on.add("<bracketed-paste>")
    def _(event) -> None:
        nonlocal say
        if chat and not event.data:  # some terminals send this when there is a picture in the clipboard
            return from_clipboard(event)
        box.insert_text(paste(event.data) if chat else event.data.strip())
        if gone := len(UNSEEN.findall(event.data)):
            say = f"Took out {gone} characters that you can not see"

    @on.add("s-tab", filter=chatting)
    def _(event) -> None:
        sys.argv.remove("--ask") if "--ask" in sys.argv else sys.argv.append("--ask")

    @on.add("c-o", filter=chatting)
    def _(event) -> None:
        nonlocal say
        page.think_aloud()
        say = f"Thinking is {setting('thinking')}"

    @on.add("c-z", filter=chatting)
    def _(event) -> None:
        page.out.write("\033[?2004l")
        page.out.flush()
        event.app.renderer._bracketed_paste_enabled = False  # it is on again when the box is back
        event.app.suspend_to_background()

    def below() -> ANSI:
        found, top = rows(), max(0, at - 10)
        lines = [f"{RED}❯ {row}{OFF}" if n == at else f"{DIM}  {row}{OFF}"
                 for n, (row, _) in list(enumerate(found))[top:top + 11]]
        if quits or back or say:
            again = "Press ctrl-c again to exit" if quits else "Press esc again to take back your last message"
            lines.append(f"{DIM}  {say or again}{OFF}")
        elif not chat:
            lines.append(f"{DIM}  {foot.replace('COUNT', str(len(found)))}{OFF}")
            if len(lines) + 4 + more.count("\n") < shutil.get_terminal_size().lines:
                lines.append(more)
        return ANSI("\n".join(lines or foot()))

    box.on_text_changed += typed
    grey = ConditionalProcessor(AfterInput(hint, "#8a8a8a"), Condition(lambda: not box.text))
    start = ANSI(f"{BOLD}{prompt}❯{OFF} ")
    words = Window(BufferControl(box, [PasswordProcessor()] * secret + [grey]), wrap_lines=True,
                   dont_extend_height=True, get_line_prefix=lambda n, wrap: "  " if n or wrap else start)
    lines = [Window(height=1, char="─", style="#8a8a8a"), words, Window(height=1, char="─", style="#8a8a8a"),
             Window(FormattedTextControl(below), dont_extend_height=True)]
    if chat:
        def part(what) -> ConditionalContainer:
            return ConditionalContainer(Window(FormattedTextControl(lambda: ANSI(what())), wrap_lines=True,
                                               dont_extend_height=True), Condition(lambda: bool(what())))
        lines = [part(talk.frame), part(talk.waiting), Window(height=1), *lines]
    app = Application(Layout(HSplit(lines), words), key_bindings=on, erase_when_done=True, min_redraw_interval=0.04)
    app.ttimeoutlen = app.timeoutlen = 0.05  # esc alone works at once
    app.output.disable_bracketed_paste = lambda: None  # see keys()
    app.output.erase_down = lambda: app.output.write_raw("\033[K\0337\033[B\033[J\0338")  # or tmux keeps old boxes
    return app.run(pre_run=(lambda: talk.up(app)) if chat else None, handle_sigint=False)

def match(row: str, text: str) -> bool:
    return all(word in row.lower() for word in text.lower().split())

def pick(title: str, rows: list[str], at: int = 0, text: str = "", foot: str = "COUNT found, enter, esc",
         find: list[str] | None = None, more: str = "") -> int:
    """Let the user choose a row. Esc gives -1. What they type is looked up in find, or else in the rows."""
    row = entry(title + " ", "type to search", foot,
                lambda text: [(rows[i], str(i)) for i, x in enumerate(find or rows) if match(x, text)], at, text,
                more=more)
    return -1 if row is None else int(row)

def setting(name: str) -> str:
    return config[name] if config.get(name) in SETTINGS[name] else SETTINGS[name][1]

def light() -> bool:  # some terminals say what they are
    say = {"light": True, "dark": False}
    return say.get(setting("colors"), os.getenv("COLORFGBG", "").endswith(("7", "15")))

def change(name: str, choice: str) -> None:
    config[name], saved = choice, settings()  # another pp may have changed other things
    write("apis.json", {**saved, "config": {**saved.get("config", {}), name: choice}})
    if name == "commands":
        sys.argv[1:] = [a for a in sys.argv[1:] if a != "--ask"] + ["--ask"] * (choice == "ask me")
    rules()

def sample() -> str:
    """A small piece of a chat, to see what the settings do."""
    ink, red, green = ("16", "224", "194") if light() else ("255", "52", "22")
    shown = {name: setting(name) != "hidden" for name in ("thinking", "bash", "diffs", "output")}
    lines = [f"{DIM}The discount is a share, so it has to be multiplied.{OFF}" if shown["thinking"] else
             f"{DIM}✻ Thought for 2s (ctrl-o to see it){OFF}"]
    if shown["bash"] or setting("commands") == "ask me":
        lines.append(f"{GREEN}●{OFF} {BOLD}Bash{OFF} {DIM}python3 fix.py && python3 test_cart.py{OFF}")
    if setting("commands") == "ask me":
        lines.append("run? [y/N] y")
    if shown["output"] and shown["bash"]:
        lines.append(f"  {DIM}⎿  8 tests, all ok{OFF}")
    if shown["diffs"]:
        lines += [f"  {BOLD}Edited cart.py{OFF} {DIM}+1 -1{OFF}",
                  f"  \033[48;5;{red};38;5;{ink}m    3 -     return sum(prices) - discount        {OFF}",
                  f"  \033[48;5;{green};38;5;{ink}m    3 +     return sum(prices) * (1 - discount)  {OFF}"]
    return "\n".join(["", *("  " + line for line in lines)])

def settle(words: str, welcome: bool = False) -> None:
    """/config opens the menu, /config NAME takes the next choice, /config NAME CHOICE takes that one."""
    name, _, choice = words.partition(" ")
    names, row = list(SETTINGS), 0
    while row >= 0:
        if not words:
            rows = [f"{n:10}{setting(n):14}{SETTINGS[n][0]}" for n in names]
            foot = "enter changes it, esc" + " starts pp. /config opens this again" * welcome
            row = pick("Make it yours" if welcome else "Settings", rows, row, foot=foot, more=sample())
            name, choice = names[row], ""
        if row < 0 or name not in SETTINGS or choice and choice not in SETTINGS[name][1:]:
            break
        choices = SETTINGS[name][1:]
        change(name, choice or choices[(choices.index(setting(name)) + 1) % len(choices)])
        if words:
            break
    for n in [name] if words and name in SETTINGS else [] if welcome else names:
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

def connected() -> bool:
    return apis().get(now["api"], {}).get("base") == pp.BASE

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
    now.update(api=name, model=model, effort=effort, context=context, env=ENV_SAYS)
    weigh()
    if keep:
        write("apis.json", {**settings(), "use": now})

def think(level: str) -> None:
    use(now["api"], now["model"], level, now["context"] or offers(now["api"]).get(now["model"], [0])[0])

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
        think(level)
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

counted = (0, 0)  # the last real count: size of the chat in bytes, tokens

def limit() -> int:
    """Like Claude Code: at 367K of a 1M window, 33K before the end of a smaller one. A tiny one gets half."""
    window = now.get("context") or 128_000
    return int(OWN_LIMIT or max(window // 2, min(400_000, window) - 33_000))

def size() -> int:
    return len(str(pp.messages[2:]).encode())

def tokens() -> int:
    """What the server counted, and a guess (bytes / 3) for all that came after."""
    then, real = counted if counted[0] <= size() else (0, 0)  # a shorter chat: the count is of no use
    return real + (size() - then) // 3

def weigh(real: int = 0) -> None:
    """pp.py only guesses. Move its limit by what the guess is off, so that it compacts at the real one."""
    global counted
    if real:
        counted = size(), real
    elif counted[0] > size():
        counted = 0, 0
    off = counted[1] - counted[0] // 3
    os.environ["PP_COMPACT"] = str(max(limit() // 4, limit() - off))

def full() -> str:
    return f"{tokens() / limit():.0%}"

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
    cells = min(10, -(-int(talk.full[:-1]) // 10))
    look = RED if cells > 7 else ""
    first = [f"{RED}[{now['model']} {LEVELS.get(level, ' ')[0]} {level}]{OFF}", where,
             f"{minutes // 60}h {minutes % 60}m" if minutes > 59 else f"{minutes}m", now["api"]]
    bar = f"{look}{'█' * cells}{DIM}{'░' * (10 - cells)}{OFF} {look}{talk.full}{OFF}"
    second = [f"{DIM}Context{OFF} {bar} {DIM}of {limit() // 1000}K{OFF}",
              f"{DIM}Tokens{OFF} {tokens / 1000:.1f}K" * bool(tokens), f"${spent:.3f}" * bool(spent)]
    mode = f"{GREEN}▸ ask before each command" if "--ask" in sys.argv else f"{RED}▸▸ bypass permissions on"
    lines = ["  " + f" {DIM}│{OFF} ".join(filter(None, line)) for line in (first, second)]
    lines.append(f"  {mode}{OFF} {DIM}(shift+tab to cycle) · / for commands{OFF}")
    return {"full": lines, "one line": lines[:1], "hidden": [""]}[setting("status")]

def copy(_: str) -> None:
    tool = next(filter(shutil.which, ("pbcopy", "wl-copy", "xclip")), None)
    said = [m["content"] for m in pp.messages if m["role"] == "assistant" and m["content"]]
    if not said:
        return note("Nothing to copy.")
    text = said[-1].encode(errors="replace")
    if tool and not os.getenv("SSH_TTY"):
        subprocess.run([tool] + ["-selection", "clipboard"] * (tool == "xclip"), input=text, start_new_session=True)
    else:  # most terminals copy it for you, also from far away
        tell(f"\033]52;c;{base64.b64encode(text).decode()}\a")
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

def at_once(text: str) -> bool:
    """Some commands need not wait until pp is done. True if this was one."""
    name, *rest = text.split()
    name = ALIAS.get(name, name)
    if not (name in ("/usage", "/help", "/copy", "/export") or name == "/effort" and rest and rest[0] in LEVELS or
            name == "/config" and rest and " ".join(rest[1:]) in SETTINGS.get(rest[0], [])[1:]):
        return False
    sent(text)
    COMMANDS[name][0](" ".join(rest))
    page.put("\n")
    return True

def mine() -> dict[str, str]:
    """Your own commands, without those that pp has already."""
    return {name: words for name, words in prompts().items() if name not in COMMANDS and name not in ALIAS}

def suggest(text: str) -> list[tuple[str, str]]:
    """The menu of the chat box: commands after /, files after @."""
    if text[:1] == "/" and not re.search(r"\s", text):
        found = sorted((c for c in COMMANDS if text[1:] in c), key=lambda c: not c.startswith(text))
        is_now = {"/model": f", now {now['model']}", "/effort": f", now {now['effort']}"}
        own = [(f"{c:11} {gist(words)}", c) for c, words in mine().items() if text[1:] in c]
        return [(f"{c:12}{COMMANDS[c][1]}{is_now.get(c, '')}", c) for c in found] + own
    word = re.search(r"(?:^|\s)@(\S*)$", text)
    files = sorted((f for f in here() if word[1].lower() in f.lower()), key=len) if word else []
    return [(f, text[:word.start(1)] + f + " ") for f in files[:200]]

def help_me(_: str) -> None:
    for name, (_, what) in COMMANDS.items():
        note(f"{name:12}{what}")
    for name, words in mine().items():
        note(f"{name:11} {gist(words)}")
    note("""
  /NAME       your own prompt, from ~/.pp/prompts/NAME.md or .pp/prompts/NAME.md
  @FILE       find a file
  !COMMAND    run it yourself, pp sees it with your next message. With !! never
  esc         stop, and send what waits. Twice when pp is idle: /undo
  enter       while pp works: it goes in at the next step. up takes it back
  up, ctrl-r  what you said before, also last time. ctrl-r searches it
  ctrl-g      write in your $EDITOR
  ctrl-t      the whole chat, with all that the commands printed
  ctrl-v      paste a picture. Or drop a file on the window, or write @FILE
  ctrl-j      a new line, or \\ and enter, or shift-enter in some terminals
  ctrl-o      show or hide what the model thinks
  shift-tab   ask before each command, or not
  ctrl-c      stop, and get back what waits. Twice to exit

  pp -c       go on with the last chat, pp -c "TASK" with a task
  pp -r       choose an older chat""")

COMMANDS = {"/model": (model, "pick a model"), "/login": (login, "connect another API"),
            "/effort": (effort, "how hard the model thinks"),
            "/config": (settle, "settings: show or hide thinking, diffs, output, status ..."),
            "/usage": (usage, "context, tokens and cost"), "/new": (new, "start over"),
            "/resume": (resume, "go on with an older chat in this folder"),
            "/undo": (undo, "take back your last message and what pp did to your files"),
            "/compact": (compact, "sum up a long chat, /compact KEEP says what matters"),
            "/copy": (copy, "copy the last answer"),
            "/export": (export, "write this chat to a file, /export NAME says which"),
            "/help": (help_me, "all of this and the keys"),
            "/exit": (None, "or ctrl-c twice")}
ALIAS = {"/clear": "/new", "/rewind": "/undo", "/cost": "/usage", "?": "/help", "/quit": "/exit", "exit": "/exit",
         "quit": "/exit"}
config = settings().get("config", {})
if setting("commands") == "ask me" and "--ask" not in sys.argv:
    sys.argv.append("--ask")
rules()

def walk_in(slowly: bool) -> None:
    """Two letters p hop in, bump into each other and blink. Any key ends it."""
    wide, high = shutil.get_terminal_size()
    if wide < 60 or high < 12 or os.getenv("TERM") == "dumb":
        return
    says = ["pp", "The whole code agent. Just 50 lines!", "Maximum model! Minimum harness!"]
    looks = [BOLD, "", DIM]
    def draw(left: int, right: int, seconds: float, up: tuple = (0, 0), eyes: str = "▀", said: int = 0) -> bool:
        rows = [[" "] * 58 for _ in range(4)]
        for x, lift in zip((left, right), up):
            for y, row in enumerate((f"█{eyes}█{eyes}█", "█████", "██")):
                for i, ink in enumerate(row):
                    if 0 <= x + i < 58:
                        rows[1 + y - lift][x + i] = ink
        lines = [f"{RED}{''.join(row).rstrip()}{OFF}" for row in rows]
        for y, (text, look) in enumerate(zip(says, looks)):
            if said:
                lines[1 + y] = f"{RED}{''.join(rows[1 + y][:14])}{OFF}{look}{text[:said]}{OFF}"
        page.out.write("\033[?2026h\r" + "\n".join(line + "\033[K" for line in lines) + "\033[3A\r\033[?2026l")
        page.out.flush()
        return bool(select.select([0], [], [], seconds)[0])
    def play():
        for n in range(15):
            yield draw(n // 2 - 6, 49 - 3 * n, 0.045, (n // 2 % 2, (n + 1) // 2 % 2))
        yield draw(1, 7, 0.06)
        yield draw(0, 9, 0.06, (0, 1))
        yield draw(1, 7, 0.25)
        for eyes in "█▀█▀":
            yield draw(1, 7, 0.1, eyes=eyes)
        for said in range(1, 38, 2 if slowly else 4):
            yield draw(1, 7, 0.03, said=said)
        yield draw(1, 7, 1.2 if slowly else 0.2, said=99)
    page.out.write("\033[?25l")
    try:
        if any(play()) and slowly:  # a menu comes next, and this key was not for it
            os.read(0, 1024)
    except KeyboardInterrupt:
        pass
    finally:
        page.out.write("\r\033[J\033[?25h")
        page.out.flush()

first, *others = [a for a in sys.argv[1:] if a != "--ask"] or [""]
going_on = {"-c": "last", "--continue": "last", "-r": "", "--resume": ""}.get(first)  # which chat to go on with
if going_on is not None:
    pp.ONCE = " ".join(others)
elif first in ("-h", "--help"):
    page.out.write("""pp         start a chat
pp TASK    do this and exit
pp -c      go on with the last chat in this folder, or pp -c TASK
pp -r      choose an older chat
--ask      ask before each command
--json     with a TASK, for scripts: the answer, tokens and cost as JSON
""")
    sys.exit()
pp.ONCE = spell_out(pp.ONCE)
chatting = going_on is None and not pp.ONCE and sys.stdout.isatty()
welcome = chatting and "welcomed" not in settings()
if chatting and (setting("intro") == "always" or welcome and setting("intro") != "never"):
    walk_in(slowly=welcome)
last = settings()["use"]
if last.get("api") in apis() and last["env"] == ENV_SAYS:  # until you set another PP_BASE or PP_MODEL
    use(last["api"], last["model"], last["effort"], last["context"], keep=False)
elif not FROM_ENV and sys.stdout.isatty():
    model("")
if welcome:
    settle("", welcome=True)
    with contextlib.suppress(OSError):
        write("apis.json", {**settings(), "welcomed": True})

def box() -> str:
    """Wait for your next message and give it to pp.py. What is for pp itself is done here."""
    global aside, going_on
    talk.working, pp.old, pp.new = False, [], []  # you may change the chat now, so there is no edit to undo
    page.end()
    do_later()
    if len(pp.messages) > 1:
        if pp.messages[-1]["content"] == "Stopped. Redo only if I ask." and turns:
            heard = bool(page.said.strip() or step) or "heard" in turns[-1]
            heard = heard or len(pp.messages) > len(turns[-1]["messages"]) + 2
            stopped()
            if not (heard or talk.said or talk.text):
                unsay()
                note("Nothing came back yet, so your message is in the box again.")
        elif (spent := time.time() - talk.since) > 10 and turns:
            note(f"\n  Worked for {clock(spent)}, done at {time.strftime('%H:%M')}")
        save()
        ring(yours(pp.messages)[-1])
    else:
        new("")
    if going_on is not None:
        print()
        with talk.work():
            resume(going_on)
    going_on = None
    here.cache_clear()
    while True:
        page.end()
        talk.measure()
        talk.where, talk.hint = branch(), f'Try "{random.choice(TRY)}"' if len(pp.messages) == 1 else ""
        title("❯")
        text = talk.hear()
        sent(text)
        name, _, rest = text.partition(" ")
        name = ALIAS.get(name, name)
        if name == "/exit" and not rest:
            raise EOFError
        try:
            with talk.work():
                if text[0] == "!":
                    talk.stop()
                    said = shell(unfold(text.lstrip("!")).strip())
                    aside += said * (text[:2] != "!!")
                elif name in COMMANDS:
                    COMMANDS[name][0](unfold(rest).strip())
                    aside = "" if name in ("/new", "/resume") else aside
                elif re.fullmatch("/[a-z-]+", name) and name not in mine() and not os.path.exists(name):
                    like = difflib.get_close_matches(name, [*COMMANDS, *mine()], 1, 0.5)
                    note(f"There is no {name}." + f" Did you mean {like[0]}?" * bool(like))
                    talk.stop()
                    talk.text = text + ("\n" + talk.text if talk.text else "")
                else:
                    if not connected():
                        note("No model is connected yet, so that comes first.")
                        model("")
                    if connected():
                        break
                    talk.text = text
        except KeyboardInterrupt:
            print(f"\n{RED}Interrupted{OFF}")
            if not is_order(text):  # esc came just before pp got your message
                talk.stop()
                talk.text = text + ("\n" + talk.text if talk.text else "")
    turns.append({"text": text, "messages": list(pp.messages), "files": {}, "aside": aside})
    del turns[:-50]
    text, aside, talk.since = attach(text) + aside, "", time.time()
    return text

if going_on is not None and pp.ONCE:  # pp.py does not ask for the box then
    resume(going_on)
    going_on = None
