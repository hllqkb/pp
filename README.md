<div align="center">

# pp

### The whole code agent. Just 50 lines!

**Maximum model! Minimum harness!**

![lines](https://img.shields.io/badge/lines-just%2050!-b5432f?style=for-the-badge)
![dependencies](https://img.shields.io/badge/dependencies-zero!-4f6b2a?style=for-the-badge)
![tools](https://img.shields.io/badge/tools-only%20bash!-2f5d7c?style=for-the-badge)
![python](https://img.shields.io/badge/python-3.9+-6b665c?style=for-the-badge)

<a href="pp.py"><img src="assets/code.svg" alt="The complete source code of pp, 50 lines" width="860"></a>

**That picture is not an excerpt. That is all of it!**

</div>

## Just 50 lines!

[mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) is proud of an agent class of some 100 lines. We love it!
**We fit the whole agent in 50!** Blank lines included!

- **Only one file!** Read it in two minutes, then change anything you like.
- **Only one tool!** Bash already reads, searches, edits, tests and commits.
- **Only one line of prompt!** `You are pp, coding in <folder> on <system>. Verify your work.` Your own `AGENTS.md` or `CLAUDE.md` is added, if you have one.
- **Zero dependencies!** Nothing but the Python standard library.
- **Streaming? Context compaction like Claude Code? Retries when the network drops? Included!** Yes, in the same 50 lines!

## Maximum model! Minimum harness!

Models got smart. So stop telling them how to work!

`pp` has no planner, no router, no rulebook, no step limit and no permission prompts. The model gets a shell and your task, and decides the rest!

![Lines of code and packages installed, pp against eight other agent projects](assets/compare.svg)

<sub>Counted on 2026-12-22 from PyPI: mini-swe-agent 3.1.0, smolagents 1.26.1, AutoGen 0.7.5 (agentchat + core), Aider 0.86.2,
LangGraph 1.3.5, OpenHands SDK 1.73.1, CrewAI 1.15.54, OpenAI Agents SDK 0.29.0. `pp` is `pp.py`, without the optional `pp_ui.py` (266 lines). They also do far more than `pp`.</sub>

## Let's get started!

```bash
curl -fsSLO "https://raw.githubusercontent.com/hllqkb/pp/main/{pp,pp_ui}.py"
alias pp="python3 $PWD/pp.py"     # now it works in any folder
export PP_KEY=sk-...              # your DeepSeek key
python3 -m pip install rich       # optional: answers in Markdown

pp                                # chat
pp "fix the tests"                # do one thing, then exit
```

![An answer of pp in Markdown, and its input box](assets/box.svg)

The line under the box always shows the model, how hard it thinks, how full the context is, and the cost if your server reports it!

| In the box | |
|---|---|
| `/model NAME` | use another model, `tab` completes the name |
| `/effort LEVEL` | how hard it thinks, from `none` to `max` |
| `/usage` | context, tokens, cache hits and cost |
| `/copy` | copy the last answer |
| `!COMMAND` | run it yourself, the output goes along with your next message |
| `/resume` | go on with the last chat in this folder, again for the one before it |
| `/compact` | sum up a long chat now, `/compact the API changes` says what to keep |
| `/new` | start over |
| `tab` | complete a command, a file or a model |
| `esc` | stop, `ctrl-c` does it too |
| `ctrl-c` twice | exit, `ctrl-d` twice and `/exit` do it too |
| `?` | all of this |

Type while it works, and your message is sent next!

The box, the commands, the saved chats and the Markdown live in [`pp_ui.py`](pp_ui.py), 266 more lines. Optional! Delete it and `pp` still works!
The drawing is done by [rich](https://github.com/Textualize/rich).

> [!WARNING]
> **Bypass permissions is on by default!** `pp` runs every command at once, with all the rights you have, and there is no sandbox.
> Use a container, or start it with `--ask` to confirm each command.

Another server? Set `PP_BASE`, such as `http://localhost:4000/v1` for LiteLLM. Another model from the start? `PP_MODEL=deepseek-v4-pro`, or `PP_MODEL="deepseek-v4-pro high"` with a thinking level. macOS and Linux.

## The fine print

- A command stops after 5 minutes, and very long output is cut in the middle. Servers started with `&` keep running.
- Near 367,000 tokens, where Claude Code does it on a 1M model, the model writes a summary and goes on from there. Your task and the last step stay word for word. The size is an estimate, and so is the percentage under the box. For a model with a 200K window set `PP_COMPACT=100000`.
- When the connection drops or the server is busy, `pp` tries again for about two minutes.
- Which thinking levels work depends on the model and the server. If yours does not know a level, it says so, and `/effort auto` takes it back.
- Chats are saved as plain text in `~/.pp`, the last 20 per folder. Only your user can open them.
- There is no SWE-bench score yet.

## 中文

**整个 code agent，仅仅只有 50 行！** 一个文件！一个工具！一行提示词！零依赖！流式输出、照着 Claude Code 做的上下文压缩、断线自动重试，也都在这 50 行里！

**模型能力拉到最满，给模型的限制降到最少！** 没有规划器，没有路由，没有规则手册，没有步数上限，也不弹权限确认。给它一个 shell 和你的任务，剩下的让模型自己决定！

**默认就是 bypass permissions！** 命令直接执行，用的是你自己的全部权限，没有沙箱，请在容器里用。想逐条确认就加 `--ask`。

输入框下面一直显示模型、思考强度、上下文用了多少！`/model` 换模型，`/effort` 调思考强度，`/usage` 看用量，`/copy` 复制回答，`!命令` 自己跑一条，`/resume` 接着上次聊，`/compact` 手动压缩，Tab 补全！

这些和 Markdown 显示都在 `pp_ui.py` 里，另外 266 行，可有可无，删掉也照样能用。Markdown 要先 `pip install rich`。

MIT licensed.
