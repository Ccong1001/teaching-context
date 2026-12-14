# Teaching Agent · 给新对话的项目背景

**本次变化**　在单节流程上游增加分端规划、知识依赖、学习路线和带版本的单元交接。普通单节分支开始拒绝改写目标或代码选项。

**第 2 版 · 课程规划与单元交接**　源码与规范摘要 `6f7a66b9566cde08`

课程样例复现了 3 个单元、2 条路线和 2 项独立任务。单节探针记录了 14 个观察点，包含已知缺陷。

项目要解决两个相连的问题。一门课如何让学习者从当前起点走到独立应用？其中每个单元如何写成能自学的教材或能上课的讲稿？Agent 负责理解目标、选择讲法和审核内容，Python 负责保存依据、检查约束和交接版本。

[项目索引](https://github.com/Ccong1001/teaching-context) · [课程规划源码](https://raw.githubusercontent.com/Ccong1001/teaching-context/main/src/core/course.py) · [单元工作流](https://raw.githubusercontent.com/Ccong1001/teaching-context/main/src/core/workflow.py)

讨论时请区分源码支持、合成检查、真实成品验收和学习证据。最值得追问的是，当一个共用前提发生变化，如何找全受影响的章节、练习和答案，并保留读者自己的批注？

# 系统架构

## 两种任务入口

完整课程使用对应端的 `course` 命令。学生端和教师端各自规划。明确只需要一篇笔记或一节讲稿时，直接走单节流程。

```text
授权材料、总目标、逐项目标、学习起点
  ↓
课程计划 ── 知识前提、来源、首次讲解位置、复用位置
  ├── 可读学习指导 ── 初学与复习路线、独立任务
  └── 选择单元 ── 课程版本、范围、材料、目标与检查项
                   ↓
单节任务 ─────→ 来源分析 → 分端底稿 → 正文 → 独立预审
                                         ├── 修订后再审
                                         └── 人工审核或阻断
```

## 课程层如何交接

Agent 将要求拆成逐项目标，并说明知识之间的依赖、每条路线的起点和独立任务允许的帮助。程序核对引用、前提、目标和任务归属。计划通过后可导出指导，状态为 `planned`。此时尚未生成各篇教材或课堂材料。

用 `start --course … --scope … --unit …` 启动单元。程序检查交付端、范围、计划版本和适用规则。按首次讲解和复用知识选出相关输入，传递的是被选中的整份授权材料。预审者收到单元目标和检查项，需逐项核对覆盖情况。

## 单元层如何生产

学生端需要让读者独立重建结论，教师端还要安排示范、追问和课堂检查。工作流保存来源分析、底稿、正文、审核和修订记录。角色标识、版本与摘录可由程序核对，语义质量仍需独立判断。导出物是待人工审核的 Markdown。

## 当前源码结构（自动生成）

`student` → `src/self-study/run.py` · `teacher` → `src/templates/run_lesson.py`

课程命令　course start、course submit、course guide、course status、course next

单节命令　start、branch、next、submit、status、run、export

任务阶段（按声明列出）　design、plan、draft、review、revise

其他状态　blocked、human

下表从公开源码解析直接导入和顶层函数。条件导入也会列出，运行时动态依赖、外部命令和未公开文件不在表内。文件摘要可用来识别实现变化。

| 模块 | 项目内导入 | 顶层函数 | 文件摘要 |
| --- | --- | --- | --- |
| [core.course](src/core/course.py) | core.design, core.modules, core.workflow | index, ordered, validate, render, planning_rules, load, select, attach, validate_coverage, cli | `43d02da5da` |
| [core.design](src/core/design.py) | core.modules | fields, records, validate_plan, ids, validate_steps, checkpoints, segments, validate_replay | `c308db5c8a` |
| [core.modules](src/core/modules.py) | — | require, read, verified, load_rules, prepare, prepare_selected | `f1903d0930` |
| [core.workflow](src/core/workflow.py) | core.course, core.design, core.modules | digest, packet, validate, append, event, restore, record, validate_options, main, cli | `b48eabb116` |
| [self-study.guide](src/self-study/guide.py) | self-study.study | sections, heading, body | `29859d6e0a` |
| [self-study.run](src/self-study/run.py) | core.modules, core.workflow | course_rules | `bb3f4f574b` |
| [self-study.study](src/self-study/study.py) | — | require, prose, field, block, heading, origin, render, check, revise, read, main | `84958d00a1` |
| [templates.feedback_manager](src/templates/feedback_manager.py) | — | load, active, norm, save, main | `c2fd83ca62` |
| [templates.run_lesson](src/templates/run_lesson.py) | core.modules, core.workflow, templates.feedback_manager, templates.teaching_entry | teacher_rules, load_documents, course_rules | `93d630db85` |
| [templates.teaching_entry](src/templates/teaching_entry.py) | templates.feedback_manager | apply_order, private_context, main | `d207e01be8` |


# 设计决策

## 为什么要把规划放在写作之前

一篇稿件可以准确引用所有输入，却漏掉学习者最终要完成的一项任务。先列出逐项目标，再把它们分配给具体单元和独立任务，才能发现路线遗漏。代价是规划时需要明确哪些前提可以假定、哪些必须教。程序仍无法判断最初的目标拆分是否完整。

## 同一份资料何时可以复用

普通单节可在目标、输入、范围和共用规则一致时复用分析。改变目标或材料要重新启动。课程路径则按交付端分别规划，禁止拿一个端的课程单元直接做跨端分支。这样保留了教学场景对任务、深度和允许帮助的约束。

## 为什么单独保存课程版本

同一知识可能在多个单元使用。计划保留主要讲解位置、后续使用位置和来源依据，单元绑定相应版本。若依据发生实质变化，应另建计划并核对受影响内容。版本检查可以阻止混用，自动修复所有已交付章节仍待验证。

# 研发进展

**已实现**　课程目标可关联知识、单元与独立任务。学习指导支持不同起点，单元可继承材料、任务与版本。普通单节保留独立使用路径。

**从实例看交接**　平均速率样例中，初学路线先学路程与用时，复习路线允许已有这个前提的读者从分段加权开始。基础单元只收到定义材料，后续单元还收到分段条件。两条路径都需要检查时间权重，并判断等时和等距的差别。

**下一步待验**　把指导回填为可以打开的章节与资源，分别沿初学和复习路线走读。课堂侧核对实际展示、口述、作答和答案的对应关系。修改共用前提后，还要检查跨篇引用与学习进度恢复。

**证据边界**　公开复现覆盖程序行为。整套成品的可用性、讲解质量和真实学生的独立迁移表现需要不同证据。

# 评测与限制

在公开仓库根目录使用 Python 3.11 或更新版本复跑。两项检查采用标准库和临时目录，不调用模型。

```sh
python3 -B src/evaluations/course_probe.py
python3 -B src/evaluations/architecture_probe.py
```

## 怎样解读结果

课程样例使用预先编写的规划答复，检查目标、路线、范围和单元交接。指导逐字一致只能说明该样例可复现。单节检查故意包含弱评语与断链，用于暴露仍会漏过的问题。不同审核者标识也无法证明上下文真正隔离。

公开副本不含教师整课规划所需的私有规范。这里没有声称端到端课堂交付、真实模型质量或学习效果已经通过验证。

## 本版复跑观察

课程样例复现了 3 个单元、2 条路线和 2 项独立任务。单节探针记录了 14 个观察点，包含已知缺陷。

- 课程指导与样例逐字一致，三个单元的材料和任务归属与计划一致。
- 删除一项任务、移除复习路线的必要前提、使用错误范围启动单元均被拒绝。
- 单节分支拒绝改变代码选项，未建立新目录。
- 单节分支拒绝改写目标，未建立新目录。
- 直接单节模式漏掉一个条件，仍能进入设计。
- 作者使用同一身份提交预审被拒绝。
- 空泛的合成评语可以让含断链的稿件进入人工审核。
- 普通导出稿缺少旧版带学标记，旧工具拒绝读取。

# 版本演进

以下按从新到旧排列。序号仅用于本上下文的演进记录。

## 2 · 课程规划与单元交接

在单节流程上游增加分端规划、知识依赖、学习路线和带版本的单元交接。普通单节分支开始拒绝改写目标或代码选项。

**设计依据**　逐篇审核无法保证整条学习路线覆盖每一项独立任务。

**复核证据**　学生端复跑平均速率指导和逐单元交接，单节探针核对分支拒绝行为。

**当时的限制**　指导通过只表示计划成立，跨篇真实成品、课堂配套与学习效果仍待验。

## 1 · 单节生产与分端预审

从共同来源分析分出自学教材和课堂讲稿，分别提交底稿、正文与预审记录。

**设计依据**　事实依据可以复用，独立阅读与课堂讲解需要不同设计。

**复核证据**　单节测试复现了顺序和角色检查，也暴露出分支覆盖参数被忽略、断链可进入人审等问题。

**当时的限制**　这个阶段缺少课程级目标到单元的显式交接。

[当时的公开快照](https://github.com/Ccong1001/teaching-context/tree/f4e7defc3ddd88436297861560a0127ff961887e)
