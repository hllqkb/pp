<div align="center">

<a href="https://github.com/hllqkb/pp/blob/main/pp.py"><img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/hero.svg" alt="pp: the whole code agent, just 50 lines! 1 tool, 0 dependencies, 0 rules for the model" width="100%"></a>

### Maximum model! Minimum harness!

[![PyPI](https://img.shields.io/pypi/v/pp50?style=flat-square&label=pypi&color=b5432f)](https://pypi.org/project/pp50/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-22201c?style=flat-square)](https://pypi.org/project/pp50/)
[![MIT](https://img.shields.io/badge/license-MIT-6b665c?style=flat-square)](https://github.com/hllqkb/pp/blob/main/LICENSE)

**English** · [中文](https://github.com/hllqkb/pp/blob/main/README.zh-CN.md)

</div>

```bash
uv tool install pp50    # or: pipx install pp50
pp
```

<div align="center">

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/demo.svg" alt="pp fixes a bug and runs the tests, while you already type what comes next" width="820">

<sub>A real run with deepseek-flash, played at 1.5x speed. It works, you type!</sub>

</div>

## Here it is. All of it!

<a href="https://github.com/hllqkb/pp/blob/main/pp.py"><img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/code.svg" alt="The complete source code of pp, 50 lines" width="100%"></a>

**That is not an excerpt. That is the whole agent!** Read it in two minutes, then change anything you like!

One file! One tool! Zero dependencies! Streaming, context compaction like Claude Code and retries when the network drops? **All in the same 50 lines!**

## Models got smart. Stop telling them how to work!

No planner! No router! No step limit! No permission prompts! The model gets four things, and decides the rest:

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/how.svg" alt="A shell: one tool, the model sets the time limit. Its own memory: the chat is a file that the model edits. A meter: after every command it knows how full the context is. No rules: the prompt never says how to work" width="100%">

## Less harness wins!

> Give the model a shell, its own memory, and a meter, and let it decide everything else.

That is [Freehand](https://arxiv.org/abs/2612.02442), a paper by Microsoft and three universities. **And that is how `pp` works, in 50 lines!**
With the strongest models it beat Codex, Claude Code and Gemini CLI **in all 11 settings! 5.1 points higher on average, at 45% lower cost!**

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/scores.svg" alt="Freehand, the design of pp, against Pi, Codex, Claude Code, DeepSeek Harness and OpenCode: the highest score at the lowest cost" width="100%">

- **Rules make it worse!** Put Codex's prompt and tools back in: 2.5 points lower on Terminal-Bench 4, for 52% more money!
- **Fixed time limits burn money!** Cut off every 30 seconds, an agent checked on its job 334 times in one run, and paid $42.60 on average. Set your own time and wait: $4.27!
- **Its own memory saves money!** Automatic summaries instead cost 5% to 18% more per task, for about the same score!

<details>
<summary><b>All the scores: each model, all 11 settings</b></summary>

| Harness | Tools | Tokens before your task | GPT-6-astra | Cost | Claude Opus 5.5 | Cost |
|:---|---:|---:|---:|---:|---:|---:|
| **Freehand, the design of `pp`** | **1** | **350** | **62.8%** | **$3.81** | **63.6%** | **$3.00** |
| Pi | 4 | 1,200 | 60.1% | $5.05 | 58.5% | $4.14 |
| Codex | 23 | 15,100 | 57.9% | $8.00 | | |
| Claude Code | 22 | 8,500 | | | 58.8% | $4.96 |
| DeepSeek Harness | 34 | 6,500 | 55.0% | $21.36 | 59.9% | $5.25 |
| OpenCode | 10 | 5,200 | 58.9% | $6.45 | 54.8% | $3.68 |

Against the harness of the model's own maker:

| Benchmark | Model | Its maker's harness | Score | Cost | Freehand | Cost |
|:---|:---|:---|---:|---:|---:|---:|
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

<details>
<summary><b>And when it does not work: weaker models</b></summary>

With weaker models it is the other way round. There the rules are a crutch, and the harness of the model's own maker wins. Terminal-Bench 4:

| Model | Its maker's harness | Freehand |
|---|---|---|
| GPT-6 Sol | **34.9%** (Codex) | 29.2% |
| Claude Sonnet 5.5 | **41.6%** (Claude Code) | 34.9% |
| DeepSeek V4.1 Flash | **28.9%** (DeepSeek Harness) | 23.8% |

**So give `pp` the strongest model you have!**

</details>

<sub>Scores and costs were measured by the paper with Freehand itself, not with `pp`: [arXiv 2612.02442](https://arxiv.org/abs/2612.02442), version 2, a preprint. `pp` is its own code, not a project of the authors.</sub>

## 50 lines! The others?

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/compare.svg" alt="Lines of code and packages installed, pp against eight other agent projects" width="100%">

<details>
<summary>How we counted</summary>

Counted on 2026-12-22 from PyPI: mini-swe-agent 3.1.0, smolagents 1.26.1, AutoGen 0.7.5 (agentchat + core), Aider 0.86.2, LangGraph 1.3.5, OpenHands SDK 1.73.1, CrewAI 1.15.54, OpenAI Agents SDK 0.29.0. `pp` is `pp.py` on its own. Installed as `pp50`, it comes with the optional `pp_ui.py` (2,016 lines) and 6 packages. The others also do far more than `pp`.

</details>

## Small agent, big box!

<table>
<tr>
<td width="50%" valign="top"><b>It works, you type!</b><br>The box never goes away. <code>pp</code> hears you at its next step, <code>esc</code> sends it right now, <code>up</code> takes it back!</td>
<td width="50%" valign="top"><b>Every edit is a diff!</b><br>With <code>sed</code>, Python or <code>cat</code>, however the model does it: you see the lines, red and green!</td>
</tr>
<tr>
<td width="50%" valign="top"><b>Changed your mind? /undo!</b><br>Your message and its edits are taken back, both or just one!</td>
<td width="50%" valign="top"><b>Just tell it!</b><br>“Hide your commands”, “think harder”, “one status line, please”: <code>pp</code> changes its own settings!</td>
</tr>
<tr>
<td width="50%" valign="top"><b>Your own commands!</b><br>“Keep this as /review”, and <code>/review src</code> is there from now on!</td>
<td width="50%" valign="top"><b>Paste anything!</b><br>A picture with <code>ctrl-v</code>. Or a long text, folded into one short mark!</td>
</tr>
<tr>
<td width="50%" valign="top"><b>Nothing gets lost!</b><br>Every step is saved. Window closed? <code>pp -c</code> goes on right there!</td>
<td width="50%" valign="top"><b>Always in sight!</b><br>Model, thinking, git branch, context, tokens and cost, right below the box! Type <code>/</code> for every command, <code>@</code> for any file!</td>
</tr>
</table>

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

All of this lives in [`pp_ui.py`](https://github.com/hllqkb/pp/blob/main/pp_ui.py), 2,016 more lines. Optional! `pp.py` works without it! [rich](https://github.com/Textualize/rich) draws the answers, [prompt_toolkit](https://github.com/prompt-toolkit/python-prompt-toolkit) the box.

## Any model! You choose!

**Some 300 APIs, thousands of models, one menu!** OpenAI, Anthropic, Google, DeepSeek, OpenRouter ... or your own LiteLLM, vLLM or Ollama!
Change your mind in the middle of a chat? `/model`, and the new one reads on where the old one stopped!

<div align="center">

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/start.svg" alt="The first start of pp: the two p walk in, then an API, a model and the settings" width="820">

<sub>The first start: the two p walk in, you choose an API and a model, done! The list comes from <a href="https://github.com/anomalyco/models.dev">models.dev</a>, like that of <a href="https://github.com/earendil-works/pi">Pi</a>.</sub>

</div>

## Let's go!

```bash
pp                    # start talking
pp "fix the tests"    # do one thing, then exit
pp -c                 # go on with the last chat in this folder
pp -r                 # choose an older chat
pp --json "TASK"      # for scripts: the answer, tokens and cost as JSON

uv tool upgrade pp50  # get the newest one
```

Only the 50 lines, with nothing to install? Save [`pp.py`](https://github.com/hllqkb/pp/blob/main/pp.py), and `PP_KEY=sk-... python3 pp.py` is all you need!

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

- A command stops after 5 minutes, unless the model gives it more or less time. Very long output is cut in the middle. After each command the model hears which turn it is and how many tokens the last request took; with `pp_ui.py` also the total, the cost if your server reports it, and the time. Servers started with `&` keep running.
- The chat is a JSON file in a temporary folder that only your user can open, and the model hears where. What it changes there is what goes to the API next. If the API refuses the change, `pp` takes it back and tells the model; with `pp_ui.py` a broken file is found before that, and you see when the model cleaned up. What it dropped is gone from the saved chat too. The folder is deleted when `pp` ends.
- If the chat still gets long, `pp` sums it up: near 367,000 tokens, where Claude Code does it on a 1M model. The summary covers the nine parts Claude Code asks for, your messages and limits word for word. Your last task and the last step stay as they are. With `pp_ui.py`, the size is what the server counted, and the model also hears which files it changed last and where the whole chat is saved. `pp.py` alone guesses the size. For smaller models it is 33,000 before the end of their window, or half of a tiny one. `PP_COMPACT` sets your own size.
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

<div align="center">

**50 lines! Read them, fork them, make them yours!**

[MIT license](https://github.com/hllqkb/pp/blob/main/LICENSE)

</div>
