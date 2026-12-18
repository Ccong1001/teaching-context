# Evolving Tutor · 和 AI 一起备课与学习

**离线使用**　下载 [teaching-context.txt](teaching-context.txt) 上传给聊天工具，即可阅读项目说明、路线、评测和公开规范原文。

教师已经花时间教过 Agent 怎样备课，为什么换一门课还要再教一次？

Evolving Tutor 从教师反复改课件、调例题、写讲稿的经历出发。教师希望下次把新课资料、学生基础和课时告诉 Agent，就能沿用已经磨合好的做法，拿到可以独立授课的 Slides、讲稿和备查。学生也可以把资料和讨论整理成能自己读懂、继续修订的笔记。

## 导入与知识提炼

导入帮助学生在接触抽象概念前建立初步理解。知识提炼让学生复习时一眼找到核心关系。教师说明这两个目的后，Agent 才有依据决定新课从哪里讲起、讲完留下什么，以及换了听众以后哪些内容值得保留。

写得太简略，学生看不懂。把整道例题的推导都放进去，学生又找不到重点。过去一张图配一句话就能讲清的内容，换掉图以后，可能需要多留一句解释。[知识提炼的详略](TEACHER.md#知识提炼的详略)展示了这种取舍。

有时教师看完删减版，才发现自己想保留的是推导中间的一步。保留两版的差异和当时的评价，下一次就有机会判断这一步在新课里还需不需要。教师可以只讨论，不留下任何记录。

已经确定的样式可以交给制作工具。哪些内容放在一起、用什么例子讲，仍需结合新材料判断。教师可以调整或停用旧做法。

## 学生的一次追问

学生已经会算 Query、Key 和 Value，却想知道直接用输入向量做点积有什么局限。可以只讨论这个问题。学生希望留下推理时，再预览怎样把它放回 Attention 公式旁，确认后另存。

## 当前重点

当前优先核对 Teacher 换课后能否沿用有效经验，减少重复提醒、改稿和临场补救。Student 保留现有用法，暂停新增设计。整讲生成、研究实验和外部试用仍暂停。

两次局部试备分别涉及概念讲解和编程原题。模型组织了图、代码和逐页讲稿，但只报告读过部分规范，另写了制作脚本。隔离环境没有收到完整的上层资料。目前无法确认换课后能稳定复现原有风格，也无法估算节省的时间。

[项目交接](AGENT.md) · [教师流程](TEACHER.md) · [设计取舍](DECISIONS.md) · [研发路线](ROADMAP.md)

以下技术资料用于追溯既有流程和公开样例。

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

## 公开复现基线

**第 18 版 · 原始来源与工作区验收范围**　源码与规范摘要 `3abfaaa104c6325e`

课程样例复现了 6 个单元、2 条路线和 5 项独立任务。单节探针记录了 17 个观察点，包含已知缺陷。
短入口说明原始资料接入、历史回放及两端连续使用与独立部署的区别。
