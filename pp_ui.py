"""Optional looks for pp.py: keep this file next to it and you get an input box."""
import os, readline, select, sys, termios, tty

LIGHT = os.getenv("COLORFGBG", "").endswith(("7", "15"))  # some terminals say if they are light or dark
BAND = "\033[48;5;254;38;5;235m" if LIGHT else "\033[48;5;236;38;5;252m"
MODE = "ask before each command" if "--ask" in sys.argv else "bypass permissions on"
HELP = "/new start over   up last message   ctrl-c stop   ctrl-d quit"

def key_waiting(*seconds: float) -> bool:
    before = termios.tcgetattr(0)
    try:
        tty.setcbreak(0, termios.TCSADRAIN)
        return bool(select.select([0], [], [], *seconds)[0])
    finally:
        termios.tcsetattr(0, termios.TCSADRAIN, before)

def box(messages: list[dict], model: str) -> str:
    text = "/new" if len(messages) == 1 else ""
    print()
    while text in ("", "?", "/new"):
        if text == "/new":
            del messages[1:]
            folder = os.getcwd().replace(os.path.expanduser("~"), "~", 1)
            print(f"  \033[34m>_\033[0m \033[1mpp\033[0m \033[2m(50 lines)\n     {folder}\033[0m")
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
