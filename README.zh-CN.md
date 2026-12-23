<div align="center">

<a href="https://github.com/hllqkb/pp/blob/main/pp.py"><img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/hero.zh.svg" alt="pp：整个 code agent，仅仅 50 行！1 个工具，0 个依赖，0 条规矩" width="100%"></a>

### 模型能力拉到最满！框架限制降到最少！

[![PyPI](https://img.shields.io/pypi/v/pp50?style=flat-square&label=pypi&color=b5432f)](https://pypi.org/project/pp50/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-22201c?style=flat-square)](https://pypi.org/project/pp50/)
[![MIT](https://img.shields.io/badge/license-MIT-6b665c?style=flat-square)](https://github.com/hllqkb/pp/blob/main/LICENSE)

[English](https://github.com/hllqkb/pp#readme) · **中文**

</div>

```bash
uv tool install pp50    # 或者 pipx install pp50
pp
```

<div align="center">

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/demo.svg" alt="pp 一边修 bug、跑测试，你一边打下一句话" width="820">

<sub>真实录屏，模型是 deepseek-flash，1.5 倍速播放。它干活，你打字！</sub>

</div>

## 就这些，全在这儿了！

<a href="https://github.com/hllqkb/pp/blob/main/pp.py"><img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/code.svg" alt="pp 的全部源码，50 行" width="100%"></a>

**这不是节选，这就是整个 agent！** 两分钟读完，想改哪里改哪里！

一个文件！一个工具！零依赖！流式输出、照着 Claude Code 做的上下文压缩、断线自动重试？**全在这 50 行里！**

## 模型已经够聪明了，别再教它干活！

没有规划器！没有路由！没有步数上限！不弹权限确认！只给模型四样东西，剩下的全让它自己定：

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/how.zh.svg" alt="一个 shell：时限由模型定。它自己的记忆：聊天是个文件，模型自己删改。一块用量表：每条命令后都知道上下文多满。没有规矩：提示词不教它怎么干活" width="100%">

## 框架越少，赢得越多！

> 给模型一个 shell、它自己的记忆、一块用量表，其余全让它自己决定。

这是 [Freehand](https://arxiv.org/abs/2612.02442)，微软和三所高校的论文。**`pp` 就是这么做的，只用 50 行！**
用最强的几个模型，**11 组对比全部赢过 Codex、Claude Code、Gemini CLI！平均高 5.1 分，还便宜 45%！**

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/scores.zh.svg" alt="Freehand，pp 的同款做法，对比 Pi、Codex、Claude Code、DeepSeek Harness、OpenCode：得分最高，花费最低" width="100%">

- **规矩越多越拖后腿！** 把 Codex 的提示词和工具装回去，Terminal-Bench 4 掉 2.5 分，还多花 52%！
- **写死时限就是烧钱！** 每 30 秒掐断一次，一轮里光是看「好了没」就看了 334 次，平均花 $42.60；自己定好时间等着，只要 $4.27！
- **自己管记忆更省钱！** 换成自动总结，得分差不多，每题多花 5% 到 18%！

<details>
<summary><b>全部成绩：每个模型、11 组对比</b></summary>

| 框架 | 工具数 | 开口前先占的 token | GPT-6-astra | 花费 | Claude Opus 5.5 | 花费 |
|:---|---:|---:|---:|---:|---:|---:|
| **Freehand，`pp` 的同款做法** | **1** | **350** | **62.8%** | **$3.81** | **63.6%** | **$3.00** |
| Pi | 4 | 1,200 | 60.1% | $5.05 | 58.5% | $4.14 |
| Codex | 23 | 15,100 | 57.9% | $8.00 | | |
| Claude Code | 22 | 8,500 | | | 58.8% | $4.96 |
| DeepSeek Harness | 34 | 6,500 | 55.0% | $21.36 | 59.9% | $5.25 |
| OpenCode | 10 | 5,200 | 58.9% | $6.45 | 54.8% | $3.68 |

和模型自家的框架一对一：

| 测评 | 模型 | 自家框架 | 得分 | 花费 | Freehand | 花费 |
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
<summary><b>什么时候不灵：弱一些的模型</b></summary>

换成弱一些的模型，结果正好反过来：规矩成了拐杖，模型自家的框架赢。Terminal-Bench 4：

| 模型 | 自家框架 | Freehand |
|:---|---:|---:|
| GPT-6 Sol | **34.9%**（Codex） | 29.2% |
| Claude Sonnet 5.5 | **41.6%**（Claude Code） | 34.9% |
| DeepSeek V4.1 Flash | **28.9%**（DeepSeek Harness） | 23.8% |

**所以请给 `pp` 配你手上最强的模型！**

</details>

<sub>得分和花费是论文拿 Freehand 实测的，不是拿 `pp` 跑的：[arXiv 2612.02442](https://arxiv.org/abs/2612.02442) 第 2 版，预印本。`pp` 的代码是自己写的，不是论文作者的项目。</sub>

## 我们 50 行！别人呢？

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/compare.zh.svg" alt="代码行数和要装的包，pp 对比另外八个 agent 项目" width="100%">

<sub>2026-12-22 从 PyPI 数的，`pp` 只算 `pp.py`。装 `pp50` 会带上可有可无的界面 `pp_ui.py`（2,016 行）和 6 个包。别人的功能也比 `pp` 多得多。</sub>

## 个头小，本事全！

<table>
<tr>
<td width="50%" valign="top"><b>它干活，你打字！</b><br>输入框一直在，随时插话，下一步就听到！等不及按 <code>esc</code> 马上送出，说错了按上键收回！</td>
<td width="50%" valign="top"><b>改了什么，一眼看清！</b><br>不管模型用 <code>sed</code>、Python 还是 <code>cat</code> 改文件，都有红绿 diff！</td>
</tr>
<tr>
<td width="50%" valign="top"><b>反悔了？/undo！</b><br>对话和文件一起退回去，只退一样也行！</td>
<td width="50%" valign="top"><b>想改设置，直接说！</b><br>「把命令藏起来」「想得深一点」「状态栏一行就好」，它自己改！</td>
</tr>
<tr>
<td width="50%" valign="top"><b>自己的命令！</b><br>说一句「把这个存成 /review」，以后敲 <code>/review src</code> 就行！</td>
<td width="50%" valign="top"><b>随便贴！</b><br><code>ctrl-v</code> 贴截图，长文本贴进来只占一小格！</td>
</tr>
<tr>
<td width="50%" valign="top"><b>丢不了！</b><br>每一步都存盘，关了窗口用 <code>pp -c</code> 接着来！</td>
<td width="50%" valign="top"><b>全都看得见！</b><br>模型、思考强度、git 分支、上下文、token、花费，都在输入框下面！敲 <code>/</code> 列出命令，敲 <code>@</code> 找文件！</td>
</tr>
</table>

<details>
<summary><b>全部命令和按键</b></summary>

| 输入或按键 | |
|---|---|
| `/model` | 从你所有的接口里挑模型，再挑思考强度。`/model 名字` 找得更快 |
| `/login` | 再接一个接口 |
| `/effort` | 思考强度，`/effort high` 直接设 |
| `/config` | 你的设置 |
| `/usage` | 上下文、token、缓存命中、花费 |
| `/copy` | 复制上一条回答 |
| `/undo` | 收回上一句话和它改的文件，也可以只收一样 |
| `/resume` | 挑这个目录里以前的聊天，也能按内容搜 |
| `/export` | 把聊天写成 Markdown 文件，`/export 名字` 指定文件名 |
| `/compact` | 现在就总结长聊天，`/compact 接口的改动` 说明要留什么 |
| `/new` | 重新开始 |
| `/名字` | 你自己的提示词，放在 `~/.pp/prompts/名字.md` 或项目里的 `.pp/prompts/名字.md`，里面的 `$ARGUMENTS` 换成你在后面打的字 |
| `!命令` | 自己跑一条命令，输出跟着下一句话一起给模型。`!!命令` 不给模型看 |
| `up`、`ctrl-r` | 以前说过的话，`ctrl-r` 能搜，所有目录都算 |
| `ctrl-g` | 用你自己的 `$EDITOR` 写 |
| `ctrl-v` | 贴图片 |
| `esc` | 停下，并送出排队的话。空闲时按两次就是 `/undo` |
| `ctrl-c` | 停下，并收回排队的话。按两次退出，`ctrl-d` 两次和 `/exit` 也行 |
| `shift-tab` | 每条命令前要不要问你 |
| `ctrl-o` | 显示或隐藏思考过程 |
| `ctrl-t` | 看完整聊天，包括命令的全部输出 |
| `ctrl-j` | 换行，`\` 加回车也行，有些终端里 `shift-enter` 也行 |

</details>

界面都在 [`pp_ui.py`](https://github.com/hllqkb/pp/blob/main/pp_ui.py) 里，另外 2,016 行，用到 `rich` 和 `prompt_toolkit`。可有可无，只拿 `pp.py` 一个文件也照样能用！

## 模型随便挑！

**三百来家 API，几千个模型，一个菜单！** OpenAI、Anthropic、Google、DeepSeek、OpenRouter，还有你自己的 LiteLLM、vLLM、Ollama！聊到一半想换？`/model`，新模型接着往下聊！

<div align="center">

<img src="https://raw.githubusercontent.com/hllqkb/pp/main/assets/start.svg" alt="第一次打开 pp：两个 p 走进来，选接口、选模型、看设置" width="820">

<sub>第一次打开：两个 p 走进来，选好 API 和模型，搞定！名单来自 <a href="https://github.com/anomalyco/models.dev">models.dev</a>。</sub>

</div>

## 开始吧！

```bash
pp                    # 打开就聊
pp "把测试修好"        # 干完一件事就退出
pp -c                 # 接着这个目录里上一次的聊天
pp -r                 # 挑一个以前的聊天
pp --json "任务"       # 写脚本用：回答、token、花费，一行 JSON

uv tool upgrade pp50  # 升级
```

什么都不想装，只要那 50 行？存下 [`pp.py`](https://github.com/hllqkb/pp/blob/main/pp.py)，`PP_KEY=sk-... python3 pp.py` 就能跑！

> [!WARNING]
> **默认就是 bypass permissions！** 命令直接执行，用的是你自己的全部权限，没有沙箱。
> 请在容器里用，或者加 `--ask` 逐条确认。

## 说清楚几件事

- 只认 OpenAI 聊天格式，所以订阅账号、Bedrock、Vertex 用不了。
- 支持 macOS 和 Linux，Windows 要在 WSL 里用。
- key、聊天记录、你打的字，都以明文存在 `~/.pp`，只有你的系统用户能读。
- 你的规则文件会发给你选的模型，启动时会列出是哪些。
- 模型从自己记忆里删掉的内容，存盘的聊天里也就没有了。
- `pp` 自己只小测过一轮：Terminal-Bench 2 里的 21 题，DeepSeek Flash，每题一次，旧版 `pp`。做对 17 题，和 Claude Code 一样多，但花得多一些（$1.07 比 $0.88）；Codex 做对 16 题，花 $1.54。
- 更细的说明在[英文版](https://github.com/hllqkb/pp#the-fine-print)最下面。

<div align="center">

**50 行！拿去读，拿去改，变成你自己的！**

[MIT 许可证](https://github.com/hllqkb/pp/blob/main/LICENSE)

</div>
