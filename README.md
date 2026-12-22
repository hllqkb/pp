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

### There is a paper for that!

Microsoft and three universities tested this idea in [Freehand](https://arxiv.org/abs/2612.02442): give the model a shell and let it decide!
**With the strongest models, it beat Codex, Claude Code and Gemini CLI in all 11 settings! 5.1 points higher on average, at 45% lower cost!**

`pp` believes in the same thing, and does it in 50 lines!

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

<sub>Those scores are Freehand's, not `pp`'s, and `pp` is not connected to Freehand. With weaker models the paper found the opposite: there, the harness of the model's own maker won. **So give `pp` the strongest model you have!**
Tools and tokens of Claude Code and Freehand are from the paper, those of `pp` are for `pp.py` on its own. Freehand is version 0.1.6 from PyPI, all `.py` lines, its interfaces included.</sub>

### Our own first test!

[Terminal-Bench 2](https://www.tbench.ai), the same DeepSeek Flash model in all three, one try per task:

| 21 tasks | Solved | Cost | Tokens in | Tokens out |
|---|---|---|---|---|
| **pp** | **17** | $1.07 | 24.5M | 574K |
| Claude Code | **17** | **$0.88** | **15.7M** | **485K** |
| Codex | 16 | $1.54 | 24.4M | 972K |

**50 lines, level with Claude Code!**

<sub>Small print, because it matters: these are the 21 of 89 tasks that all three could finish before our budget ran out, from the start of the alphabet, and only 4 of them are rated hard. With one try each, a difference of one task means nothing. `pp` cost more than Claude Code here. Run on 2026-12-22 with Harbor 0.31.0, the newest Claude Code and Codex of that day, the same limits for all, and a `pp` from before the model could set its own time limit. Cost is counted from the tokens at one price for all: $0.30 per million in, $0.006 from the cache, $1.20 out. The full run comes later.</sub>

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
- The only benchmark so far is a small one, [21 tasks](#our-own-first-test).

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

**这套理念有论文撑腰！** 微软和三所高校的 [Freehand](https://arxiv.org/abs/2612.02442) 也是只给模型一个 shell，其余全放手：用最强的几个模型，11 组对比全部赢过 Codex、Claude Code、Gemini CLI，平均高 5.1 分，还便宜 45%！`pp` 信的是同一件事，只用 50 行！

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

<sub>上面的成绩是 Freehand 的，不是 `pp` 的，两者也没有关系。论文里换成弱一些的模型，结果正好反过来，是模型自家的框架赢，所以**请给 `pp` 配你手上最强的模型！**</sub>

**我们自己也先测了一轮！** [Terminal-Bench 2](https://www.tbench.ai)，三家用同一个 DeepSeek Flash 模型，每题只跑一次：

| 21 道题 | 做对 | 花费 | 输入 token | 输出 token |
|---|---|---|---|---|
| **pp** | **17** | $1.07 | 24.5M | 574K |
| Claude Code | **17** | **$0.88** | **15.7M** | **485K** |
| Codex | 16 | $1.54 | 24.4M | 972K |

**50 行，和 Claude Code 打平！**

<sub>说清楚：全部 89 题里，预算用完前三家都跑完的只有这 21 题，其中难题只有 4 道；每题只跑一次，差一题不说明问题；`pp` 这次比 Claude Code 花得多。2026-12-22 跑的，用的是模型还不能自己定时限的旧版 `pp`，花费按同一套单价从 token 算出来。完整的以后再跑。</sub>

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
