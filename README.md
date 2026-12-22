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
LangGraph 1.3.5, OpenHands SDK 1.73.1, CrewAI 1.15.54, OpenAI Agents SDK 0.29.0. `pp` is `pp.py`, without the optional `pp_ui.py` (1,771 lines). They also do far more than `pp`.</sub>

## Let's get started!

```bash
curl -fsSLO "https://raw.githubusercontent.com/hllqkb/pp/main/{pp,pp_ui}.py"
python3 -m venv ~/.pp/venv && ~/.pp/venv/bin/pip install rich prompt_toolkit
alias pp="~/.pp/venv/bin/python $PWD/pp.py"     # now it works in any folder

pp                    # choose an API and a model, then chat
pp "fix the tests"    # do one thing, then exit
pp -c                 # go on with the last chat in this folder, pp -c "and now the docs" does one thing more
pp -r                 # choose an older chat
```

Only the 50 lines, with nothing to install? Leave out `pp_ui.py`, and `PP_KEY=sk-... python3 pp.py` is all you need!

## Any model! You choose!

![The first start of pp: a list of APIs to choose from](assets/pick.svg)

**Some 300 APIs, thousands of models, one menu!** The first start asks for an API and its key, then for a model. `pp` remembers both!
Your own LiteLLM, vLLM or Ollama works too. Change your mind in the middle of a chat? `/model`, and the new model reads on where the old one stopped!

The list comes from [models.dev](https://github.com/anomalyco/models.dev), an open database that [Pi](https://github.com/earendil-works/pi) builds its list from too.

## In the box!

![pp fixes a bug: the command, the diff, the answer, and the box to type in](assets/box.svg)

**Type `/` and every command shows up!** The arrows and enter choose one. `@` finds a file.

- **Every edit is a diff!** However the model changes a file, with `sed`, Python or `cat`, you see the lines, red and green.
- **The box never goes away!** Type while it works, and it hears you at its next step, not when all is done. `esc` sends it right now, `up` takes it back!
- **Stopped it halfway?** It remembers how far it got!
- **Just tell it!** "Hide your commands", "think harder", "one status line, please": `pp` changes its own settings!
- **Changed your mind? `/undo`!** Your message and its edits are taken back, both or just one!
- **A long paste is one short mark!** `[Pasted text #1 +120 lines]` in the box, every line for the model.
- **Show it a picture!** `ctrl-v` pastes one. Or drop a file on the window, or write `@shot.png`.
- **Thinking stays out of your way!** You see how long it takes. `ctrl-o` shows it, and `ctrl-t` shows the whole chat with every line of output!
- **Always in sight!** The model, how hard it thinks, your git branch, how full the context is, tokens, and the cost if your server reports it.

| In the box | |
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

**Your taste, your settings!** `/config` remembers them:

| | |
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

All of this lives in [`pp_ui.py`](pp_ui.py), 1,771 more lines. Optional! Delete it and `pp` still works!
[rich](https://github.com/Textualize/rich) draws the answers, [prompt_toolkit](https://github.com/prompt-toolkit/python-prompt-toolkit) the box.

> [!WARNING]
> **Bypass permissions is on by default!** `pp` runs every command at once, with all the rights you have, and there is no sandbox.
> Use a container, or start it with `--ask` to confirm each command.

Rather no questions? `PP_KEY=sk-...` talks to DeepSeek at once, `PP_BASE` is for another address and `PP_MODEL` for another model, `PP_MODEL="deepseek-v4-pro high"` with a thinking level. Scripts without a terminal only know these three. macOS and Linux.

## The fine print

- A command stops after 5 minutes, and very long output is cut in the middle. Servers started with `&` keep running.
- Near 367,000 tokens, where Claude Code does it on a 1M model, the model writes a summary and goes on from there. Your task and the last step stay word for word. The size is an estimate, and so is the percentage under the box. For smaller models it is half their window, `PP_COMPACT` sets your own size.
- When the connection drops or the server is busy, `pp` tries again for about two minutes.
- `/effort` offers the levels that models.dev lists for your model. The server has the last word: some ignore a level, some refuse it, and `/effort auto` takes it back.
- Diffs and `/undo` cover the files a command names and the first 3,000 below your folder, up to 100 KB each. In your home folder it is only the files right there. `/undo` leaves a file alone if somebody else changed it since, and it can not take back a commit, a push or an installed package.
- With `pp_ui.py`, commands get no terminal, so one that asks for a password fails at once. Run it yourself: `!sudo ...`
- With `pp_ui.py`, the prompt has a few more lines: that `pp` can change its own settings, and how. What it can not do is turn off your questions before each command.
- What you type is kept in `~/.pp/history.jsonl`, with long pastes, as plain text that only your user can read.
- Rules come from `AGENTS.md` and `CLAUDE.md` in this folder and all folders above it, and from the first of `~/.pp/AGENTS.md`, `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`. They go to the model you chose. The start shows which ones.
- Pictures need a model that can see. Copies are in `~/.pp/pictures`, the last 100. After a `/compact`, the model has the older ones only in words. On Linux, `ctrl-v` needs `wl-paste` or `xclip`.
- `pp` speaks the OpenAI chat format, nothing else, so subscriptions, Bedrock and Vertex do not work. Tried with models of DeepSeek, OpenAI, Anthropic, Google, Moonshot, Zhipu and Alibaba, all through LiteLLM. Something else breaks? Tell us!
- Your keys are in `~/.pp/apis.json`, as plain text that only your user can read. Prefer a password manager? Type `$NAME` for a variable or `!command` for a command that prints the key.
- Chats are saved as plain text in `~/.pp`, the last 20 per folder. Only your user can open them.
- There is no SWE-bench score yet.

## 中文

**整个 code agent，仅仅只有 50 行！** 一个文件！一个工具！一行提示词！零依赖！流式输出、照着 Claude Code 做的上下文压缩、断线自动重试，也都在这 50 行里！

**模型能力拉到最满，给模型的限制降到最少！** 没有规划器，没有路由，没有规则手册，没有步数上限，也不弹权限确认。给它一个 shell 和你的任务，剩下的让模型自己决定！

**默认就是 bypass permissions！** 命令直接执行，用的是你自己的全部权限，没有沙箱，请在容器里用。想逐条确认就加 `--ask`。

第一次打开先选 API 再选模型，三百来家随便挑，自己的 LiteLLM、Ollama 也行！**敲 `/` 就列出所有命令**，`@` 找文件！改了哪个文件，就用红绿 diff 给你看！思考过程默认收起来，`ctrl-o` 展开！

**它干活的时候输入框一直在**，随时插话，下一步就听到！等不及就按 `esc` 马上送出，说错了按上键收回！想改设置直接说，比如「把命令藏起来」「想得深一点」，它自己改！改坏了就 `/undo`，对话和文件一起退回去！`ctrl-v` 直接贴截图！长文本贴进来只占一行！上键和 `ctrl-r` 翻以前说过的话，`ctrl-g` 用编辑器写，`ctrl-t` 看完整记录，`/export` 导出聊天！每一步都存盘，关了窗口用 `pp -c` 接着来！

输入框下面一直显示模型、思考强度、git 分支、上下文用了多少！`/model` 换模型，`/effort` 调思考强度，`/usage` 看用量，`/resume` 挑一个旧对话接着聊，`!命令` 自己跑一条，`shift-tab` 切换要不要逐条确认！思考、diff、命令输出、状态栏显示多少，都在 `/config` 里改！

这些都在 `pp_ui.py` 里，另外 1,771 行，可有可无，删掉也照样能用。它要装 `rich` 和 `prompt_toolkit` 两个包，装法见上面。

MIT licensed.
