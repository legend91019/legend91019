<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/banner-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/banner-light.svg">
    <img alt="王勇顺 · Yongshun Wang" src="./assets/banner-dark.svg" width="100%">
  </picture>

  <p>
    <a href="https://tiantingnote.com/"><img src="https://img.shields.io/badge/Homepage-tiantingnote.com-0969da?style=flat-square" alt="Homepage"></a>
    <a href="https://tiantingnote.com/blog/"><img src="https://img.shields.io/badge/Tech_Blog-%2Fblog%2F-8250df?style=flat-square" alt="Blog"></a>
    <a href="https://arxiv.org/abs/2612.12461"><img src="https://img.shields.io/badge/arXiv-2612.12461-b31b1b?style=flat-square&logo=arxiv&logoColor=white" alt="arXiv:2612.12461"></a>
    <a href="https://arxiv.org/abs/2609.23594"><img src="https://img.shields.io/badge/arXiv-2609.23594-b31b1b?style=flat-square&logo=arxiv&logoColor=white" alt="arXiv:2609.23594"></a>
    <a href="mailto:wangyufu@stu.xmu.edu.cn"><img src="https://img.shields.io/badge/Email-wangyufu%40stu.xmu.edu.cn-1f883d?style=flat-square&logo=maildotru&logoColor=white" alt="XMU Email"></a>
  </p>
</div>

> 研究方向聚焦**大模型微调与持续学习（LLM Fine-Tuning & Continual LoRA）**以及 **Agent 系统（Agent Memory & Coding Agent Harness）**。习惯从数学机制与底层源码出发做实验验证，并把论文算法、长期记忆 RAG、语音交互与多智能体工作流做成可复现、可交付的工程系统。

---

## 🔬 论文与持续学习研究 (Research & Papers)

- **[VR-WhitenLoRA: Variance-Restored Associative Right-Whitening for Continual Low-Rank Adaptation of Large Language Models](https://github.com/legend91019/VR_WhitenLoRA)**  
  **第一作者** · 2026.12 · 拟投 **ICML 2027** · [`arXiv:2612.12461`](https://arxiv.org/abs/2612.12461) · [`Official Code`](https://github.com/legend91019/VR_WhitenLoRA)  
  针对指令微调大模型在无回放（Rehearsal-free）静态线性合并持续 LoRA 微调中“输入几何感知、单卡显存开销与双因子可塑性”的三难困境（尤其宽 SwiGLU 层低秩 FD 草图截断离群方差引发 `GSM8K` 推理退化），提出精确对角方差恢复关联右白化方法；8B 模型持久状态压缩 `147.8×`（仅 `211.2 MiB`、单卡峰值显存 `15.78 GiB`），在 Standard CL `3/3` 任务顺序夺冠（`77.82%`）并在 TRACE 生成流上兼顾新任务可塑性（`66.08% OP`）与推理保持（`66.40%` / Muon `70.80% GSM8K`），含 224 组可溯源实验记录。

- **[On the Instability of Orthogonal LoRA in Continual Learning](https://github.com/legend91019/My_first)**  
  **第一作者** · 2026.03–2026.09 · **JCR 一区期刊在投** · [`arXiv:2609.23594`](https://arxiv.org/abs/2609.23594) · [`Reproduction Code`](https://github.com/legend91019/My_first)  
  揭示因子级正交（Factor-level Orthogonality）为何不能等价于合成有效更新空间（`ΔW = sBA`）的历史方向保护；提出 **双线性优化偏离（BOD）** 诊断指标，并在 Qwen3-8B / Mistral-7B 标准持续学习基准上构建 **半冻结正交路由（SFOR）** 与累计 O-LoRA **Hard Protection** 干预机制。

---

## 🌍 开源社区贡献 (Open-Source Contributions)

<!-- AUTO-OSS:START -->
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/oss-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/oss-light.svg">
    <img alt="Open-Source Contributions Bento Cards" src="./assets/oss-dark.svg" width="100%">
  </picture>
</p>
<p align="center">
  <sub>🔗 合入记录直达：<a href="https://github.com/Tencent/teamai-cli/pulls?q=is%3Apr+author%3Alegend91019+is%3Amerged">Tencent/teamai-cli (2 Merged)</a> &nbsp;·&nbsp; <a href="https://github.com/Tencent/BrowserSkill/pulls?q=is%3Apr+author%3Alegend91019+is%3Amerged">Tencent/BrowserSkill (4 Merged)</a> &nbsp;·&nbsp; <a href="https://github.com/open-goat/pequalnp-proofs/pulls?q=is%3Apr+author%3Alegend91019+is%3Amerged">open-goat/pequalnp-proofs (8 Merged)</a></sub>
</p>
<!-- AUTO-OSS:END -->

---

## 🚀 代表项目 (Selected Project)

### [ResearchFlow：面向原生编码智能体的科研全流程工作空间协议](https://github.com/legend91019/ResearchFlow)

*Don't Rebuild the Agent Runtime — Engineer How Coding Agents Conduct Real Scientific Research.*  
原生运行于 **Claude Code**、**Codex**、**Antigravity** 之上的科研工作空间协议（纯 Python 标准库零第三方核心依赖），通过按阶段隔离加载的科研 Skills、上下文隔离的独立盲审子智能体与确定性 CLI 工具箱，打通从文献调研到顶会 LaTeX 成稿与外审精修的闭环：

- **一手源码建图与两轮反证盲审（Stage 1–4）**：多线程并发解包 arXiv `.tex` 源码与官方代码仓生成行号索引，结合三桶均衡引文网、`.bib` 二跳共引雷达与零历史包袱独立反证审稿子智能体，严守奥卡姆极简创新原语。
- **算力门禁与四重防造假实验闭环（Stage 5–7B）**：`Gate 0` 单因子先导验证与熔断、确定性卡时对账与 `--canary` 首种子早筛、零 Token 本地独占端口实时心跳看板（`exp_dashboard.py`），以及强制重绘与全表数据血统审计（`audit_exp.py`）。
- **样式锁定 LaTeX 成文与逐题外审精修（Stage 8–11）**：直取官方原生 `.bib` 与三维防“缝合怪”引用核验（`bib_tool.py`）、官方 `.sty` 哈希防篡改锁与 `% @evidence` 定量三线表核数（`audit_paper.py`），支持多源外审六源实证核查与 `/compact` 账本接力精修。

`Python 3.10+ (Zero Core Deps)` `Research Agent Protocol` `Context Hygiene` `Deterministic Audit` `LaTeX Verification`

---

## 📊 实时开发仪表盘 (Telemetry & Activity)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/stats-light.svg">
    <img alt="GitHub & Open-Source Telemetry" src="./assets/stats-dark.svg" width="49%">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/langs-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/langs-light.svg">
    <img alt="Original Codebase Languages" src="./assets/langs-dark.svg" width="49%">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/snake-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/snake-light.svg">
    <img alt="Contribution Snake Animation" src="./assets/snake-dark.svg" width="100%">
  </picture>
</p>

---

## 🛠️ 技术栈与公开学习 (Tech Stack & Learning in Public)

| 领域 | 核心技术与关键词 |
| :--- | :--- |
| **模型微调与持续学习** | `Python` · `PyTorch` · `Transformer` · `Attention` · `Tokenizer` · `PEFT / LoRA` · `Continual Learning` · `SFT` · `PPO / DPO / GRPO` · `MoE` · `MLA` |
| **Agent 系统与检索** | `Agent Loop` · `Tool Calling` · `Agent Memory` · `Harness Engineering` · `Multi-Agent Worktree` · `RAG` · `BGE` · `ChromaDB` · `Cross-Encoder` |
| **系统工程与端侧部署** | `TypeScript` · `FastAPI` · `Flask / Waitress` · `React` · `Astro` · `pywebview` · `ARM Linux` · `systemd` · `OpenTelemetry` |

- **Stanford CS336 — Language Modeling from Scratch**：从零实现语言模型，深入理解数据处理、架构实现、训练优化与推理。
- **Stanford CS329A — Agent Memory & Self-Evolving Agents**：系统学习长期记忆、经验积累与智能体自我演化机制。
- **DeepSeek 架构复现与拆解**：通过 [**`TinySeek-Lab`**](https://github.com/legend91019/TinySeek-Lab) 在百兆参数规模从零实现、训练并实验拆解 DeepSeek 语言模型演进路线。
- **Agent Harness 源码研读**：学习 Coding Agent Harness 核心机制，基于 [**`learn-claude-code`**](https://github.com/shareAI-lab/learn-claude-code) 深入学习过 `Claude Code` 源代码，并研读过 `OpenAI Codex` 与 [**`Pi`**](https://github.com/earendil-works/pi) 的源代码。

### 🗂️ Star Lists 自动分类收藏夹

以下分类收藏由 GitHub Actions 每日从个人 GitHub Star Lists 自动同步更新（点击展开查看）：

<!-- AUTO-STARS:START -->
<details>
<summary><b>📚 大模型与 Agent 核心学习资料 (Learning)</b>（精选 12 / 19 项）</summary>

| 仓库 | 语言 | Stars | 简介 |
| :--- | :---: | :---: | :--- |
| [`krahets/hello-algo`](https://github.com/krahets/hello-algo) | `Python` | ★ 133.2k | 《Hello 算法》：动画图解、一键运行的数据结构与算法教程。支持简中、繁中、English、日本語，提供 Python, Jav... |
| [`datawhalechina/hello-agents`](https://github.com/datawhalechina/hello-agents) | `Python` | ★ 89.5k | 📚 《从零开始构建智能体》——从零开始的智能体原理与实践教程 |
| [`shareAI-lab/learn-claude-code`](https://github.com/shareAI-lab/learn-claude-code) | `Python` | ★ 81.5k | Bash is all you need -  A nano claude code–like 「agent harness」, ... |
| [`jingyaogong/minimind`](https://github.com/jingyaogong/minimind) | `Python` | ★ 76.2k | 🧠 两小时从 0 训出你的 64M 大模型。Train your own 64M LLM from scratch in 2 ho... |
| [`Lordog/dive-into-llms`](https://github.com/Lordog/dive-into-llms) | `Jupyter Notebook` | ★ 62.2k | 《动手学大模型Dive into LLMs》系列编程实践教程 |
| [`mli/paper-reading`](https://github.com/mli/paper-reading) | `-` | ★ 34.2k | 深度学习经典、新论文逐段精读 |
| [`keon/algorithms`](https://github.com/keon/algorithms) | `Python` | ★ 25.6k | Minimal examples of data structures and algorithms in Python |
| [`liguodongiot/llm-action`](https://github.com/liguodongiot/llm-action) | `HTML` | ★ 25.3k | 本项目旨在分享大模型相关技术原理以及实战经验（大模型工程化、大模型应用落地） |
| [`TianxingChen/Embodied-AI-Guide`](https://github.com/TianxingChen/Embodied-AI-Guide) | `-` | ★ 17.2k | [Lumina具身智能社区] 具身智能技术指南 Embodied-AI-Guide |
| [`skyzh/tiny-llm`](https://github.com/skyzh/tiny-llm) | `Python` | ★ 5.8k | learn LLM inference system on Apple Silicon for systems engineers... |
| [`skindhu/Build-A-Large-Language-Model-CN`](https://github.com/skindhu/Build-A-Large-Language-Model-CN) | `HTML` | ★ 4.2k | 《Build a Large Language Model (From Scratch)》是一本深入探讨大语言模型原理与实现的电子... |
| [`0voice/Career_planning_path`](https://github.com/0voice/Career_planning_path) | `-` | ★ 1.4k | 2025年程序员找工作求职最新总结，学生阶段的困境解决，从简历到面试的全方位解析，从实习到全职的学习规划，就业必备技能与资源推荐。 |

</details>

<details>
<summary><b>🛠️ 科研工作流与智能体开源工具 (Research & Agent Tools)</b>（精选 12 / 15 项）</summary>

| 仓库 | 语言 | Stars | 简介 |
| :--- | :---: | :---: | :--- |
| [`obra/superpowers`](https://github.com/obra/superpowers) | `Shell` | ★ 335.1k | An agentic skills framework & software development methodology th... |
| [`earendil-works/pi`](https://github.com/earendil-works/pi) | `TypeScript` | ★ 126.3k | AI agent toolkit: unified LLM API, agent loop, TUI, coding agent CLI |
| [`Leey21/awesome-ai-research-writing`](https://github.com/Leey21/awesome-ai-research-writing) | `-` | ★ 36.6k | Elevate your AI research writing, no more tedious polishing ✨ |
| [`index-tts/index-tts`](https://github.com/index-tts/index-tts) | `Python` | ★ 25.5k | An Industrial-Level Controllable and Efficient Zero-Shot Text-To-... |
| [`numman-ali/openskills`](https://github.com/numman-ali/openskills) | `TypeScript` | ★ 10.8k | Universal skills loader for AI coding agents - npm i -g openskills |
| [`zhinianboke/xianyu-auto-reply`](https://github.com/zhinianboke/xianyu-auto-reply) | `Python` | ★ 8.6k | 闲鱼自动回复管理系统是一个基于 Python + FastAPI 开发的自动化客服系统，专为闲鱼平台设计。系统通过 WebSock... |
| [`shuakami/qq-chat-exporter`](https://github.com/shuakami/qq-chat-exporter) | `Rust` | ★ 6.5k | 🚀 QQ聊天记录、表情包导出工具 \| 自动化提取图片/文字/图片消息，支持TXT/JSON导出，高效备份，支持NT QQ |
| [`aipoch/open-science`](https://github.com/aipoch/open-science) | `TypeScript` | ★ 5.0k | The open-source AI research workbench for scientific research and... |
| [`ZiHuixi/GroupRecap`](https://github.com/ZiHuixi/GroupRecap) | `Python` | ★ 742 | 把群聊做成一份可以分享的回顾 |
| [`exsinger-hub/Sivia`](https://github.com/exsinger-hub/Sivia) | `JavaScript` | ★ 413 | Scientific illustration for Codex and Claude Code: turn research ... |
| [`GuangLun2000/summer-research-app`](https://github.com/GuangLun2000/summer-research-app) | `-` | ★ 391 | Guidance for Overseas Summer Research Application |
| [`Liu-Bot24/codex-session-handoff-skill`](https://github.com/Liu-Bot24/codex-session-handoff-skill) | `Python` | ★ 47 | Codex 会话交接 skill，把上下文快满的长期任务整理成本机交接快照。 \| A Codex skill for local... |

</details>

<details>
<summary><b>🌐 关注与参与的开源智能体生态 (Agent Ecosystem)</b>（精选 2 / 2 项）</summary>

| 仓库 | 语言 | Stars | 简介 |
| :--- | :---: | :---: | :--- |
| [`TencentCloud/TencentDB-Agent-Memory`](https://github.com/TencentCloud/TencentDB-Agent-Memory) | `TypeScript` | ★ 31.4k | TencentDB Agent Memory is a team-level memory hub for AI Agents —... |
| [`Tencent/teamai-cli`](https://github.com/Tencent/teamai-cli) | `TypeScript` | ★ 6.0k | Make Every Team AI Native |

</details>

<details>
<summary><b>🎓 厦大课程资料与校园工程实践 (XMU & Campus Projects)</b>（精选 10 / 14 项）</summary>

| 仓库 | 语言 | Stars | 简介 |
| :--- | :---: | :---: | :--- |
| [`legend91019/Shun_XMU_OJ`](https://github.com/legend91019/Shun_XMU_OJ) | `JavaScript` | ★ 1 | 大一小学期OJ题目 |
| [`legend91019/my_harness`](https://github.com/legend91019/my_harness) | `Python` | ★ 1 | This is a repository that I created for learning harness. The lea... |
| [`legend91019/wenya_legend`](https://github.com/legend91019/wenya_legend) | `C#` | ★ 1 | — |
| [`legend91019/pr_agent_system`](https://github.com/legend91019/pr_agent_system) | `Python` | ★ 1 | — |
| [`legend91019/XMU_check_in`](https://github.com/legend91019/XMU_check_in) | `Python` | ★ 2 | 源自虾大助手 APK 的厦大课程考勤服务器版，支持 Ubuntu 常驻运行、数字/雷达签到与按学期统计。 |
| [`legend91019/ClinLoop`](https://github.com/legend91019/ClinLoop) | `Python` | ★ 1 | ClinLoop：基于证据链的住院临床流程连续性 Agent，含医生工作台、合成病例测评与华为云 AgentArts 集成。 |
| [`legend91019/agent-home`](https://github.com/legend91019/agent-home) | `TypeScript` | ★ 1 | — |
| [`killera-zhu/IntelliChat-Platform`](https://github.com/killera-zhu/IntelliChat-Platform) | `Python` | ★ 4 | a IntelliChat Platform |
| [`legend91019/Your-Desktop-dialogue-robot`](https://github.com/legend91019/Your-Desktop-dialogue-robot) | `Python` | ★ 5 | 大创项目，桌面级对话机器人，你可以创建你自己的AI电子宠物，它会了解与熟悉你 |
| [`Orangedog0415/XMU_SeLearning`](https://github.com/Orangedog0415/XMU_SeLearning) | `HTML` | ★ 26 | 厦门大学软件工程系学习材料，欢迎pr！My learning materials for software engineering... |

</details>
<!-- AUTO-STARS:END -->

---

## 📬 联系与更多 (Contact)

- **个人主页**：[tiantingnote.com](https://tiantingnote.com/) &nbsp;·&nbsp; **技术博客**：[tiantingnote.com/blog/](https://tiantingnote.com/blog/)
- **邮箱**：[wangyufu@stu.xmu.edu.cn](mailto:wangyufu@stu.xmu.edu.cn) &nbsp;/&nbsp; [wangyongshun38@gmail.com](mailto:wangyongshun38@gmail.com) &nbsp;/&nbsp; [15853153143@163.com](mailto:15853153143@163.com)

<p align="center">
  <sub>Build from fundamentals · Measure with experiments · Share what works</sub>
</p>
