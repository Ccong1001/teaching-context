# Teaching Agent · 从一堆资料到一条能走完的学习路线

**本次变化**　短入口说明原始资料接入、历史回放及两端连续使用与独立部署的区别。

**第 18 版 · 原始来源与工作区验收范围**　源码与规范摘要 `3abfaaa104c6325e`

课程样例复现了 6 个单元、2 条路线和 5 项独立任务。单节探针记录了 17 个观察点，包含已知缺陷。

**离线使用**　下载 [teaching-context.txt](teaching-context.txt) 上传给聊天工具，即可阅读项目说明、路线、评测和公开规范原文。

学习者读过 Transformer 的公式，能运行一段代码，却说不清某个 Attention Head 在一个位置上读到了哪些特征。离开代码示例后，他还需要比较 Decoder、追踪训练目标、理解不同模型采用的技术，并知道怎样检查一次问答实验。如何把散落在讲义、笔记和代码里的内容，组织成一条能独立走完的路线？

Teaching Agent 用同一套知识依据支持两种交付。学生拿到能脱离聊天阅读的教材，教师拿到能据此观察、追问和纠错的讲稿。课程计划决定学什么、在哪学、怎样检验。单元流程保存每次写作和预审的依据。后续追问、课后作答和改稿分别记录，避免把“读过”当作“会了”。

**给聊天工具**　先发[项目短版](https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/AGENT.md)。若工具只接受用户消息中的网址，请打开[可复制的完整链接清单](https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/LINKS.txt)，把所需段落连同网址贴进对话。支持长文的工具可读[完整上下文](CONTEXT.md)和[设计合订本](DESIGN.md)。

**本版示例层级**　《大模型基础》是一章。章内有四个模块、六讲。第一讲《大模型理论基础》串起 token 表示、上下文和训练目标，Attention 是其中一个知识点。第二讲才要求手写 Multi-Head Attention。五项独立任务一路延伸到生成式问答实验。

## 项目接下来要解决什么

[项目愿景](VISION.md) · [研发总路线](ROADMAP.md) · [Core 技术路线](CORE.md) · [Product 产品路线](PRODUCT.md) · [评测研究](RESEARCH.md) · [动态任务清单](BACKLOG.md)

路线图保留技术目标、验收条件和依赖。任务状态按通过复核的版本更新。要核对当前程序可复现的行为，请看[验证结果](EVALUATION.md)。

## 从你的问题开始读

| 你想知道 | 先打开 | 可以核对的实物 |
| --- | --- | --- |
| 项目目录怎么分层，源文件在哪里 | [teaching 目录地图](DIRECTORY.md) | 本地与公开仓库路径对照 |
| 一次请求怎样在各模块间流转 | [系统总图](ARCHITECTURE.md) | [共用运行器](src/core/workflow.py) |
| 如何把两份材料组织成四模块六讲 | [从原件到独立任务的完整案例](EXAMPLE.md) | [原始规划答复](src/evaluations/course-example.json) · [导出的学习指导](src/evaluations/course-guide.md) |
| 资料如何合读，先修和跳读怎样约束 | [课程层](COURSE.md) | [课程校验与交接](src/core/course.py) |
| 每个阶段谁能看什么、为什么被退回 | [单元生产与独立预审](PRODUCTION.md) | [底稿检查实现](src/core/design.py) |
| 学生如何阅读、追问、做题、续学及改笔记 | [自学端](STUDENT.md) | [独立阅读范例](src/self-study/learn/metrics.md) |
| 教师如何诊断、排课、备讲稿、查学生包和复盘 | [教师端与十二项专项能力](TEACHER.md) | [教师讲稿规范](src/templates/data-science/general/teacher-scripts.md) |
| 如何判断哪些功能已实现，哪些结论有证据 | [进展](PROGRESS.md) · [评测](EVALUATION.md) | [课程复跑](src/evaluations/course_probe.py) · [单节复跑](src/evaluations/architecture_probe.py) |
| 当初为什么这样分层，做过哪些取舍 | [决策](DECISIONS.md) · [演进](EVOLUTION.md) | [架构取舍原文](src/evaluations/architecture-review.md) |

## 直接读设计原文

[打开八篇设计合订本](DESIGN.md)。其中六篇保留全文，架构审查与教学有效性标准取明确标注的原文章节。下列链接也可分别阅读。

- **共同原则**　[共用教学决策](src/core/learning.md) · [从资料到单节教学底稿](src/core/design.md) · [技术内容推导](src/core/technical.md) · [跨资料合读](src/skills/teaching-design/references/multi-source.md)
- **学生端**　[知识体系与目录](src/self-study/learn/collection.md) · [知识笔记的表达](src/self-study/learn/study-guide.md) · [追问如何融入原稿](src/self-study/writeback/editing.md)
- **教师端**　[通用教学设计](src/skills/teaching-design/references/general.md) · [学情与课时](src/templates/data-science/general/learner-and-time.md) · [代码走读](src/templates/data-science/general/code-walkthroughs.md) · [多成品版本核对](src/templates/data-science/general/delivery-versioning.md)
- **运行与评价**　[Core 操作说明](src/core/README.md) · [课程交接复验](src/evaluations/course-handoff.md) · [教学有效性标准](src/evaluations/teaching-effectiveness.md)

## 用两个命令复现公开流程

在仓库根目录运行，使用 Python 3.11 或更新版本及标准库。测试在临时目录中写入合成输入，不需要模型密钥。

```sh
python3 -B src/evaluations/course_probe.py
python3 -B src/evaluations/architecture_probe.py
```

第一条复现《大模型基础》学习指导到六个单元的交接，第二条复现两端单节行为与已知缺陷。教师整课规划、真实订单、部分学习工具和多件验收依赖完整工作区。公开版提供设计与边界，未附私人档案、机构原件、内部路线原件和真实作答。
