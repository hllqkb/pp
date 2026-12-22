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
- **Only one line of prompt!** `You are pp, coding in <folder> on <system>. Verify your work.`
- **Zero dependencies!** Nothing but the Python standard library.
- **Streaming and context compaction? Included!** Yes, in the same 50 lines!

## Maximum model! Minimum harness!

Models got smart. So stop telling them how to work!

`pp` has no planner, no router, no rulebook, no step limit and no permission prompts. The model gets a shell and your task, and decides the rest!

![Lines of code and packages installed, pp against eight other agent projects](assets/compare.svg)

<sub>Counted on 2026-12-22 from PyPI: mini-swe-agent 3.1.0, smolagents 1.26.1, AutoGen 0.7.5 (agentchat + core), Aider 0.86.2,
LangGraph 1.3.5, OpenHands SDK 1.73.1, CrewAI 1.15.54, OpenAI Agents SDK 0.29.0. `pp` is `pp.py`, without the optional 40 line input box. They also do far more than `pp`.</sub>

## Let's get started!

```bash
curl -fsSLO "https://raw.githubusercontent.com/hllqkb/pp/main/{pp,pp_ui}.py"
export PP_KEY=sk-...              # your DeepSeek key

python3 pp.py                     # chat
python3 pp.py "fix the tests"     # do one thing, then exit
```

![pp waiting for a task in its input box](assets/box.svg)

The box, `?` and `/new` live in [`pp_ui.py`](pp_ui.py), 40 more lines. Optional! Delete it and `pp` still works!

> [!WARNING]
> **Bypass permissions is on by default!** `pp` runs every command at once, with all the rights you have, and there is no sandbox.
> Use a container, or start it with `--ask` to confirm each command.

Another model? Set `PP_BASE` (such as `http://localhost:4000/v1` for LiteLLM) and `PP_MODEL`. macOS and Linux.

## The fine print

- A command stops after 5 minutes, and very long output is cut in the middle.
- Past 200,000 characters of history, the model writes a summary and goes on from there. Your task stays word for word.
- There is no SWE-bench score yet.

## 中文

**整个 code agent，仅仅只有 50 行！** 一个文件！一个工具！一行提示词！零依赖！流式输出和上下文压缩也都在这 50 行里！

**模型能力拉到最满，给模型的限制降到最少！** 没有规划器，没有路由，没有规则手册，没有步数上限，也不弹权限确认。给它一个 shell 和你的任务，剩下的让模型自己决定！

**默认就是 bypass permissions！** 命令直接执行，用的是你自己的全部权限，没有沙箱，请在容器里用。想逐条确认就加 `--ask`。

输入框、`?` 和 `/new` 在 `pp_ui.py` 里，另外 40 行，可有可无，删掉也照样能用。

MIT licensed.
