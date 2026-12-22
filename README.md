# The 50 line code agent

[mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) showed that about 100 lines are enough for an agent class.

We now ask: **what if the whole agent was 50 lines?** Prompt, model call, tool, confirmation, chat loop, blank lines, everything.

`pp` is

- **Minimal**: 50 lines in one file, [`pp.py`](pp.py). Read it in two minutes.
- **Dependency-free**: only the Python standard library, 3.9 or newer, on macOS and Linux.
- **Compatible**: any OpenAI-compatible API with tool calling. DeepSeek by default, LiteLLM and others with one variable.
- **Careful**: it shows every command and waits for your `y`, unless you pass `-y`.
- **Tested**: `python3 test_pp.py` runs the real program against a fake API.

```console
$ pp -y "test_cart.py fails, fix cart.py"
I'll start by looking at the files.
$ ls -la && cat cart.py && cat test_cart.py
Two bugs: the loop skips `prices[0]`, and `discount` is used as a multiplier instead of being subtracted.
$ cat > cart.py <<'EOF' ... EOF
python3 test_cart.py
Fixed `cart.py`. Verified: `python3 test_cart.py` prints `ok` (exit 0).
```

<sub>A real run with `deepseek-flash`, shortened.</sub>

## Let's get started!

```bash
curl -fsSL https://raw.githubusercontent.com/hllqkb/pp/main/pp.py -o pp && chmod +x pp
export PP_KEY=sk-...      # your DeepSeek key

./pp                      # chat
./pp "fix the tests"      # do one thing, then exit
./pp -y "fix the tests"   # same, without asking
```

For another provider, set `PP_BASE` (such as `http://localhost:4000/v1`) and `PP_MODEL`.

## How it works

```python
while messages[-1]["role"] != "assistant":  # the agent loop: ask, run what it wants, ask again
    reply = ask(messages)
    print(reply.get("content") or "")
    messages += [reply, *(bash(call, yes) for call in reply.get("tool_calls") or [])]
```

- **Bash is the only tool.** The model already knows how to read, search, edit and test with it.
- **Every command is a fresh `subprocess.run`.** No shell session to keep alive or to break.
- **The history is a plain list** that only grows. A step is added all or nothing, so Ctrl-C never corrupts it.

## What it does not do

No sandbox: `-y` gives the model everything your user can do, so use it in a container or a directory you can lose.
No streaming, no context compaction, no saved sessions, and no SWE-bench score. If you need those, use mini-swe-agent.

## 中文

50 行的 code agent：一个文件，只用标准库，只有 bash 一个工具，默认接 DeepSeek。每条命令先给你看，按 `y` 才执行。

MIT licensed.
