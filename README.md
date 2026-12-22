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

`pp` has no planner, no router, no rulebook and no step limit. The model gets a shell and your task, and decides the rest!

![Lines of code and packages installed, pp against eight other agent projects](assets/compare.svg)

<sub>Counted on 2026-12-22 from PyPI: mini-swe-agent 3.1.0, smolagents 1.26.1, AutoGen 0.7.5 (agentchat + core), Aider 0.86.2,
LangGraph 1.3.5, OpenHands SDK 1.73.1, CrewAI 1.15.54, OpenAI Agents SDK 0.29.0. They also do far more than `pp`.</sub>

## Let's get started!

```bash
curl -fsSL https://raw.githubusercontent.com/hllqkb/pp/main/pp.py -o pp && chmod +x pp
export PP_KEY=sk-...      # your DeepSeek key

./pp                      # chat
./pp "fix the tests"      # do one thing, then exit
./pp -y "fix the tests"   # do not even ask!
```

Another model? Set `PP_BASE` (such as `http://localhost:4000/v1` for LiteLLM) and `PP_MODEL`. macOS and Linux.

## The fine print

- `pp` shows every command and waits for your `y`. With `-y` it can do anything you can, and there is no sandbox. Use a container!
- A command stops after 5 minutes, and very long output is cut in the middle.
- Past 200,000 characters of history, the model writes a summary and goes on from there. Your task stays word for word.
- There is no SWE-bench score yet.

## 中文

**整个 code agent，仅仅只有 50 行！** 一个文件！一个工具！一行提示词！零依赖！流式输出和上下文压缩也都在这 50 行里！

**模型能力拉到最满，给模型的限制降到最少！** 没有规划器，没有路由，没有规则手册，也没有步数上限。给它一个 shell 和你的任务，剩下的让模型自己决定！

每条命令默认先给你看，按 `y` 才执行。加 `-y` 就全放开，但没有沙箱，请在容器里用。

MIT licensed.
