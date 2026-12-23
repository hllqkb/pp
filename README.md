<div align="center">

# pp

### The whole code agent. Just 50 lines!

**Maximum model! Minimum harness!**

[Install](#lets-get-started) · [Any model](#any-model-you-choose) · [In the box](#in-the-box) · [The fine print](#the-fine-print) · [中文](#中文)

![lines](https://img.shields.io/badge/lines-just%2050!-b5432f?style=for-the-badge)
![dependencies](https://img.shields.io/badge/dependencies-zero!-4f6b2a?style=for-the-badge)
![tools](https://img.shields.io/badge/tools-only%20bash!-2f5d7c?style=for-the-badge)
![python](https://img.shields.io/badge/python-3.9+-6b665c?style=for-the-badge)
[![pypi](https://img.shields.io/pypi/v/pp50?style=for-the-badge&label=pp50&color=8a3f7a)](https://pypi.org/project/pp50/)

<a href="https://github.com/hllqkb/pp/blob/main/pp.py"><img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/code.svg" alt="The complete source code of pp, 50 lines" width="860"></a>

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

`pp` has no planner, no router, no rulebook, no step limit and no permission prompts. The model gets a shell, a meter and your task, and decides the rest!

![Lines of code and packages installed, pp against eight other agent projects](https://raw.githubusercontent.com/hllqkb/pp/main/assets/compare.svg)

<sub>Counted on 2026-12-22 from PyPI: mini-swe-agent 3.1.0, smolagents 1.26.1, AutoGen 0.7.5 (agentchat + core), Aider 0.86.2,
LangGraph 1.3.5, OpenHands SDK 1.73.1, CrewAI 1.15.54, OpenAI Agents SDK 0.29.0. `pp` is `pp.py` on its own. Installed as `pp50`, it comes with the optional `pp_ui.py` (1,944 lines) and 6 packages. The others also do far more than `pp`.</sub>

### pp is Freehand, in 50 lines!

A shell, a meter, and the model decides everything else. Microsoft and three universities call that [Freehand](https://arxiv.org/abs/2612.02442), and put it to the test.
**With the strongest models, it beat Codex, Claude Code and Gemini CLI in all 11 settings! 5.1 points higher on average, at 45% lower cost!**

`pp` is built the same way:

| | Claude Code | Freehand | **pp** |
|---|---|---|---|
| Tools | 22 | 1, bash | **1, bash!** |
| Tokens before your task | about 8,500 | about 350 | **about 100!** |
| Rules on how to work | many | none | **three words: `Verify your work.`** |
| Asks before a command | yes, by default | no | **no, or `--ask`** |
| Time limit of a command | the model picks, up to a maximum | the model picks | **the model picks!** |
| The model sees its own token use | not in the paper's list | after every turn | **after every command!** |
| When the chat gets long | sums it up by itself | the model edits its own history | sums it up by itself |
| Code | closed | 23,168 lines | **50! Or 2,085 with the looks** |

<sub>Tools and tokens of Claude Code and Freehand are from the paper, those of `pp` are for `pp.py` on its own. Freehand is version 0.1.6 from PyPI, all `.py` lines, its interfaces included.</sub>

### What this design scores!

The paper's own scores, averaged over five benchmarks with GPT-6-astra and Claude Opus 5.5:

| | Score | Cost per task |
|---|---|---|
| **Freehand, built like `pp`** | **63.2%** | **$3.41** |
| Pi | 59.3% | $4.59 |
| Codex and Claude Code, each with its own model | 58.4% | $6.48 |
| DeepSeek Harness | 57.4% | $13.31 |
| OpenCode | 56.8% | $5.06 |

**The main difference in `pp`, summing up a long chat by itself, was tested too:** Freehand with automatic summaries scored about the same, for 5% to 18% more money!

<details>
<summary><b>All 11 settings, against the harness of the model's own maker</b></summary>

| Benchmark | Model | Its maker's harness | Score | Cost | Freehand | Cost |
|---|---|---|---|---|---|---|
| Terminal-Bench 4 | GPT-6-astra | Codex | 54.6 | $6.13 | **57.1** | **$3.34** |
| Terminal-Bench 4 | Claude Opus 5.5 | Claude Code | 54.9 | $4.91 | **61.9** | **$3.38** |
| Terminal-Bench 4 | Gemini 4 Carbon | Gemini CLI | 49.5 | $13.72 | **57.1** | **$8.76** |
| Terminal-Bench Science | GPT-6-astra | Codex | 58.1 | $12.99 | **63.8** | **$8.54** |
| Terminal-Bench Science | Claude Opus 5.5 | Claude Code | 54.3 | $12.86 | **55.2** | **$8.16** |
| Agents' Last Exam | GPT-6-astra | Codex | 63.6 | $4.64 | **67.5** | **$2.06** |
| Agents' Last Exam | Claude Opus 5.5 | Claude Code | 62.2 | $2.29 | **66.5** | **$1.20** |
| OSWorld 2.1 | GPT-6-astra | Codex | 68.3 | $15.33 | **76.2** | **$4.51** |
| OSWorld 2.1 | Claude Opus 5.5 | Claude Code | 74.9 | $4.47 | **80.1** | **$2.09** |
| AutomationBench | GPT-6-astra | Codex | 44.8 | $0.89 | **49.5** | **$0.61** |
| AutomationBench | Claude Opus 5.5 | Claude Code | 47.9 | $0.27 | **54.4** | **$0.19** |

</details>

<sub>**These scores are Freehand's, not `pp`'s:** `pp` has not run these benchmarks, and is a project of its own, not connected to the authors. Source: [arXiv 2612.02442](https://arxiv.org/abs/2612.02442), tables 2 and 7, figure 3. The summaries were tested on two of the benchmarks, with GPT-6-astra.
With weaker models the paper found the opposite: there, the harness of the model's own maker won. **So give `pp` the strongest model you have!**</sub>

## Let's get started!

```bash
uv tool install pp50    # or pipx instead of uv tool
pp
```

**That's it!** The two p walk in, you choose an API and a model, and set up the rest with a live preview!

![The first start of pp: the two p walk in, then an API, a model and the settings](https://raw.githubusercontent.com/hllqkb/pp/main/assets/start.svg)

```bash
pp "fix the tests"    # do one thing, then exit
pp -c                 # go on with the last chat in this folder
pp -r                 # choose an older chat
pp --json "TASK"      # for scripts: the answer, tokens and cost as JSON

uv tool upgrade pp50  # get the newest one
```

Only the 50 lines, with nothing to install? Save [`pp.py`](https://github.com/hllqkb/pp/blob/main/pp.py), and `PP_KEY=sk-... python3 pp.py` is all you need!
The package brings the same 50 lines, plus the looks and the libraries that draw them.

## Any model! You choose!

**Some 300 APIs, thousands of models, one menu!** OpenAI, Anthropic, Google, DeepSeek, OpenRouter ... or your own LiteLLM, vLLM or Ollama! `pp` remembers what you chose.
Change your mind in the middle of a chat? `/model`, and the new model reads on where the old one stopped!

The list comes from [models.dev](https://github.com/anomalyco/models.dev), an open database that [Pi](https://github.com/earendil-works/pi) builds its list from too.

## In the box!

![pp fixes a bug and runs the tests, while you already type what comes next](https://raw.githubusercontent.com/hllqkb/pp/main/assets/demo.svg)

<sub>A real run with deepseek-flash, played at 1.5x speed.</sub>

**It works, you type!** The box never goes away. `pp` hears you at its next step, `esc` sends it right now, `up` takes it back!

- **Type `/`, see every command!** Type `@`, find any file!
- **Every edit is a diff!** With `sed`, Python or `cat`, however the model does it: you see the lines, red and green.
- **Changed your mind? `/undo`!** Your message and its edits are taken back, both or just one!
- **Just tell it!** "Hide your commands", "think harder", "one status line, please": `pp` changes its own settings!
- **Your own commands!** "Keep this as /review", and `/review src` is there from now on!
- **Paste anything!** A picture with `ctrl-v`. Or a long text, one short mark in the box: `[Pasted text #1 +120 lines]`.
- **Nothing gets lost!** Every step is saved. `pp -c` goes on after a closed window, and `esc` halfway leaves it knowing how far it got.
- **Always in sight!** The model, how hard it thinks, your git branch, how full the context is, tokens, and the cost if your server reports it.

<details>
<summary><b>Every command and key</b></summary>

| Type or press | |
|---|---|
| `/model` | pick a model from all your APIs, then how hard it thinks. `/model NAME` finds it faster |
| `/login` | connect another API |
| `/effort` | how hard it thinks, `/effort high` sets it directly |
| `/config` | your settings, see below |
| `/usage` | context, tokens, cache hits and cost |
| `/copy` | copy the last answer |
| `/undo` | take back your last message and what `pp` did to your files, or only one of the two |
| `/resume` | choose an older chat in this folder, or search in all they said. Every step is saved, so a closed window loses nothing |
| `/export` | write the chat to a Markdown file, `/export NAME` says which |
| `/compact` | sum up a long chat now, `/compact the API changes` says what to keep |
| `/new` | start over |
| `/NAME` | your own prompt, from `~/.pp/prompts/NAME.md`, or `.pp/prompts/NAME.md` in this folder. `$ARGUMENTS` in it is what you type after the name |
| `!COMMAND` | run it yourself, the output goes along with your next message. `!!COMMAND` keeps it from the model |
| `up`, `ctrl-r` | what you said before, also last week. `ctrl-r` searches it, in all folders |
| `ctrl-g` | write in your own `$EDITOR` |
| `ctrl-v` | paste a picture |
| `esc` | stop, and send what waits. Twice when `pp` is idle: `/undo` |
| `ctrl-c` | stop, and get back what waits. Twice: exit, `ctrl-d` twice and `/exit` do it too |
| `shift-tab` | ask before each command, or not |
| `ctrl-o` | show or hide the thinking |
| `ctrl-t` | the whole chat, with all that the commands printed |
| `ctrl-j` | a new line, `\` and enter does it too, and `shift-enter` in some terminals |

</details>

<details>
<summary><b>Your taste, your settings!</b> <code>/config</code> remembers them</summary>

| Setting | Choices, the first is what you get |
|---|---|
| `thinking` | hidden, shown |
| `diffs` | shown, hidden |
| `bash`, the commands themselves | shown, one line, hidden |
| `output` of commands | 5 lines, 20 lines, all, hidden |
| `commands` | no questions, ask me |
| `status` below the box | full, one line, hidden |
| `title` of the terminal tab: ◐ works, ❯ waits for you | shown, hidden |
| `ready`, when `pp` is done or asks you | quiet, beep, notify (if your terminal can) |
| `rules` of your own | read, ignored |
| `colors` | auto, dark, light |
| `intro`, the two p walk in at the start | first time, always, never |

</details>

All of this lives in [`pp_ui.py`](https://github.com/hllqkb/pp/blob/main/pp_ui.py), 1,944 more lines. Optional! `pp.py` works without it!
[rich](https://github.com/Textualize/rich) draws the answers, [prompt_toolkit](https://github.com/prompt-toolkit/python-prompt-toolkit) the box.

> [!WARNING]
> **Bypass permissions is on by default!** `pp` runs every command at once, with all the rights you have, and there is no sandbox.
> Use a container, or start it with `--ask` to confirm each command.

## The fine print

- `pp` speaks the OpenAI chat format, nothing else, so subscriptions, Bedrock and Vertex do not work. Tried with models of DeepSeek, OpenAI, Anthropic, Google, Moonshot, Zhipu and Alibaba through LiteLLM, and directly with Google, Zhipu and ModelScope. Something else breaks? Tell us!
- For macOS and Linux, and on Windows inside WSL. Not for Windows itself.
- Your keys, your chats and what you type are plain text in `~/.pp`, for your user only.
- Your rules go to the model you chose. The start shows which files.
- `pp` itself has only had a small test: 21 tasks of Terminal-Bench 2 with DeepSeek Flash, one try each, an older `pp`. It solved 17, like Claude Code, but cost more: $1.07 against $0.88. Codex solved 16 for $1.54.

<details>
<summary><b>All the details</b></summary>

- A command stops after 5 minutes, unless the model gives it more or less time. Very long output is cut in the middle. After each command the model hears how many tokens the last request took; with `pp_ui.py` also the total, the cost if your server reports it, and the time. Servers started with `&` keep running.
- Near 367,000 tokens, where Claude Code does it on a 1M model, the model writes a summary in the nine parts Claude Code asks for, your messages and limits word for word, and goes on from there. Your last task and the last step stay as they are. With `pp_ui.py`, the size is what the server counted, and the model also hears which files it changed last and where the whole chat is saved. `pp.py` alone guesses the size. For smaller models it is 33,000 before the end of their window, or half of a tiny one. `PP_COMPACT` sets your own size.
- When the connection drops or the server is busy, `pp` tries again for about two minutes.
- `/effort` offers the levels that models.dev lists for your model. The server has the last word: some ignore a level, some refuse it, and `/effort auto` takes it back.
- Diffs and `/undo` cover the files a command names and the first 3,000 below your folder, up to 100 KB each. In your home folder it is only the files right there. `/undo` leaves a file alone if somebody else changed it since, and it can not take back a commit, a push or an installed package.
- With `pp_ui.py`, commands get no terminal, so one that asks for a password fails at once. Run it yourself: `!sudo ...`
- With `pp_ui.py`, the prompt has a few more lines: that `pp` can change its own settings, and how. What it can not do is turn off your questions before each command.
- What you type is kept in `~/.pp/history.jsonl`, with long pastes, as plain text that only your user can read.
- Rules come from `AGENTS.md` and `CLAUDE.md` in this folder and all folders above it, and from the first of `~/.pp/AGENTS.md`, `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`. They go to the model you chose. The start shows which ones.
- Pictures need a model that can see. Copies are in `~/.pp/pictures`, the last 100. After a `/compact`, the model has the older ones only in words. On Linux, `ctrl-v` needs `wl-paste` or `xclip`.
- Your keys are in `~/.pp/apis.json`, as plain text that only your user can read. Prefer a password manager? Type `$NAME` for a variable or `!command` for a command that prints the key.
- Chats are saved as plain text in `~/.pp`, the last 20 per folder. Only your user can open them.
- Without the menus: `PP_KEY=sk-...` talks to DeepSeek at once, `PP_BASE` is for another address and `PP_MODEL` for another model, `PP_MODEL="deepseek-v4-pro high"` with a thinking level. Scripts without a terminal take these three, or else the API and model you chose last.
- `pp --json "TASK"` prints one line: `ok`, `result`, `model`, `seconds`, `requests`, `tokens` and `cost`. All the rest goes to stderr, and the exit code is 1 if it failed. `cost` is `null` if your server does not report it. It needs the installed `pp`, or `python3 pp_start.py`.

</details>

## 中文

**整个 code agent，仅仅只有 50 行！** 一个文件！一个工具！一行提示词！零依赖！流式输出、照着 Claude Code 做的上下文压缩、断线自动重试，也都在这 50 行里！

**模型能力拉到最满，给模型的限制降到最少！** 没有规划器，没有路由，没有规则手册，没有步数上限，也不弹权限确认。给它一个 shell 和你的任务，剩下的让模型自己决定！

**`pp` 就是 50 行的 Freehand！** 给模型一个 shell、一块用量表，其余全让它自己定：微软和三所高校把这套做法叫 [Freehand](https://arxiv.org/abs/2612.02442)，还认真测了一遍。用最强的几个模型，11 组对比全部赢过 Codex、Claude Code、Gemini CLI，平均高 5.1 分，还便宜 45%！`pp` 也是这么做的：

| | Claude Code | Freehand | **pp** |
|---|---|---|---|
| 工具 | 22 个 | 1 个，bash | **1 个，bash！** |
| 你开口之前先占掉 | 约 8,500 token | 约 350 token | **约 100 token！** |
| 教模型怎么干活的规矩 | 很多 | 没有 | **就一句：`Verify your work.`** |
| 执行命令前要你确认 | 默认要 | 不要 | **不要，想要就加 `--ask`** |
| 单条命令的时限 | 模型定，有上限 | 模型定 | **模型定！** |
| 模型看得到自己用了多少 | 论文没列 | 每轮都看得到 | **每条命令后都看得到！** |
| 聊长了 | 自动总结 | 模型自己删改历史 | 自动总结 |
| 代码 | 不开源 | 23,168 行 | **50 行！带界面 2,085 行** |

**这套做法能跑多少分？** 论文里的成绩，GPT-6-astra 和 Claude Opus 5.5 跑五个测评的平均：

| | 得分 | 每题花费 |
|---|---|---|
| **Freehand，和 `pp` 同一套做法** | **63.2%** | **$3.41** |
| Pi | 59.3% | $4.59 |
| Codex 和 Claude Code，各配自家模型 | 58.4% | $6.48 |
| DeepSeek Harness | 57.4% | $13.31 |
| OpenCode | 56.8% | $5.06 |

**`pp` 主要的不同是聊长了自动总结，这个论文也测了：** Freehand 换成自动总结，得分基本不变，只多花 5% 到 18%！

<sub>**这些成绩是 Freehand 的，不是 `pp` 跑出来的：** `pp` 还没跑过这几个测评，和论文作者也没有关系。数字来自 [arXiv 2612.02442](https://arxiv.org/abs/2612.02442) 的表 2、表 7 和图 3，11 组明细在上面英文部分；自动总结只在其中两个测评上用 GPT-6-astra 测过。论文里换成弱一些的模型，结果正好反过来，是模型自家的框架赢，所以**请给 `pp` 配你手上最强的模型！**
`pp` 自己只小测过一轮：Terminal-Bench 2 里的 21 题，DeepSeek Flash，每题一次，旧版 `pp`，做对 17 题，和 Claude Code 一样多，但花得多一些（$1.07 比 $0.88）；Codex 做对 16 题，花 $1.54。</sub>

- **模型随便挑！** 三百来家 API，自己的 LiteLLM、Ollama 也行！第一次打开选好就记住，聊到一半也能 `/model` 换！
- **它干活，你打字！** 输入框一直在，随时插话，下一步就听到！等不及按 `esc` 马上送出，说错了按上键收回！
- **敲 `/` 列出所有命令**，`@` 找文件！
- **改了什么一眼看清！** 每次改文件都有红绿 diff，改坏了就 `/undo`，对话和文件一起退回去！
- **想改设置直接说！** 「把命令藏起来」「想得深一点」，它自己改！
- **自己的命令！** 说一句「把这个存成 /review」，以后敲 `/review src` 就行！
- **随便贴！** `ctrl-v` 贴截图，长文本贴进来只占一行！
- **丢不了！** 每一步都存盘，关了窗口用 `pp -c` 接着来！

> [!WARNING]
> **默认就是 bypass permissions！** 命令直接执行，用的是你自己的全部权限，没有沙箱，请在容器里用。想逐条确认就加 `--ask`。

**一行装好！** `uv tool install pp50`，再敲 `pp`！没有 uv 就把 `uv tool` 换成 `pipx`！第一次打开有入场动画，选好 API 和模型，再过一遍设置，边改边看效果！以后 `uv tool upgrade pp50` 就能升级！写脚本用 `pp --json "任务"`，回答、用量、花费一行 JSON 全给你！

界面都在 `pp_ui.py` 里，另外 1,944 行，用到 `rich` 和 `prompt_toolkit` 两个包。可有可无，只拿 `pp.py` 一个文件也照样能用！

MIT licensed.
