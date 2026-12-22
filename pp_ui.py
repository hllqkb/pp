"""Optional looks for pp.py: keep this file next to it for an input box, saved chats and (pip install rich) Markdown."""
import atexit, json, os, readline, select, sys, termios, time, tty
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
HELP = "/new   /resume   /compact   up last message   ctrl-c stop   ctrl-d quit"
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
            echo(False)
        self.live.update(Block(self.text, code_theme="ansi_light" if LIGHT else "ansi_dark", hyperlinks=False))

    def end(self, gap: str = "") -> None:
        if self.text:
            self.draw()
            self.live.stop()
            self.out.write(gap)
            echo(True)
        self.text, self.live = "", None

def echo(on: bool) -> None:  # keys typed while rich draws would tear the page: they show up in the next box instead
    mode = termios.tcgetattr(0)
    mode[3] = mode[3] | termios.ECHO if on else mode[3] & ~termios.ECHO
    termios.tcsetattr(0, termios.TCSADRAIN, mode)

if Console and sys.stdout.isatty():
    sys.stdout = Page(sys.stdout)
    atexit.register(sys.stdout.end)

def save(messages: list[dict]) -> None:
    try:
        os.makedirs(CHATS, 0o700, exist_ok=True)  # only you can look inside
        with open(f"{CHATS}/new", "w") as f:
            json.dump(messages[1:], f)
        os.replace(f"{CHATS}/new", f"{CHATS}/{chat}")
        for old in sorted(os.listdir(CHATS))[:-20]:
            os.remove(f"{CHATS}/{old}")
    except OSError:  # no place to write: go on without saved chats
        pass

def resume(messages: list[dict]) -> None:
    global chat
    older = [c for c in sorted(os.listdir(CHATS) if os.path.isdir(CHATS) else []) if c < chat]
    if not older:
        print("  \033[2mNo older chat in this folder.\033[0m")
        return
    chat = older[-1]
    with open(f"{CHATS}/{chat}") as f:
        messages[1:] = json.load(f)
    asked = [m["content"] for m in messages if m["role"] == "user" and not m["content"].startswith("Stopped.")]
    print(f"  \033[2mBack to {chat[:16]}. /resume again for the one before it.\033[0m\n\n> {asked[-1][:300]}\033[0m\n")
    print(messages[-1]["content"])

def key_waiting(*seconds: float) -> bool:
    before = termios.tcgetattr(0)
    try:
        tty.setcbreak(0, termios.TCSADRAIN)
        return bool(select.select([0], [], [], *seconds)[0])
    finally:
        termios.tcsetattr(0, termios.TCSADRAIN, before)

def box(messages: list[dict], model: str, compact) -> str:
    global chat
    if len(messages) > 1:
        save(messages)
    text = "/new" if len(messages) == 1 else ""
    print()
    while text in ("", "?", "/new", "/resume") or text.split()[0] == "/compact":
        if text == "/new":
            del messages[1:]
            chat = f"{time.strftime('%Y-%m-%d %H.%M.%S')} {os.getpid()}.json"
            folder = os.getcwd().replace(os.path.expanduser("~"), "~", 1)
            print(f"  \033[34m>_\033[0m \033[1mpp\033[0m \033[2m(50 lines)\n     {folder}\033[0m")
        elif text == "/resume":
            resume(messages)
        elif text and text != "?":
            compact(text[8:]) if len(messages) > 3 else print("  \033[2mNothing to compact yet.\033[0m")
        foot = HELP if text == "?" else f"? for shortcuts   {MODE}   {model}"
        foot = foot[:os.get_terminal_size().columns - 3]
        print(f"\n{BAND}\033[K\n> \033[2mAsk pp to do anything\033[22m\033[K\n\033[K\033[0m")
        print(f"  \033[2m{foot}\033[0m\r\033[2A\033[2C", end="", flush=True)
        try:
            key_waiting()  # the placeholder stays until you type
            print(f"\r{BAND}\033[K", end="", flush=True)
            text = input("> ").strip()
            while key_waiting(0.05):  # a paste with several lines is one message
                print(f"{BAND}\033[K", end="", flush=True)
                text += "\n" + input("  ")
        finally:
            print("\033[0m\n\033[J", end="", flush=True)
        if text in ("", "?"):  # nothing to send: draw the next box over this one
            print("\033[4A\033[J", end="")
    return text
