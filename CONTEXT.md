# Teaching Agent · 给新对话的项目背景

公开源码与规范版本 `9d4f116a26a68ce3`，共 37 个文件。

**本版已复现合成检查**，其中包含预期失败和已知限制。 源码或规范已更新，人工说明以首版为基准，请对照自动结构和源码判断。

这是一个由 Agent 和本地 Python 工作流协作的教学项目。目标是让学生能用自己的材料独立学习，也让教师能依据同一组事实设计课堂。讨论时请区分当前实现、已复现的缺陷和未来方案。涉及具体行为时请核对源码，无法读取时请说明。

[代码与文档索引](https://github.com/Ccong1001/teaching-context) · [工作流源码](https://raw.githubusercontent.com/Ccong1001/teaching-context/main/src/core/workflow.py) · [验证脚本](https://raw.githubusercontent.com/Ccong1001/teaching-context/main/src/evaluations/architecture_probe.py)

适合继续讨论的问题是，如何在保持单节流程可独立运行的同时，发现跨章节遗漏、无效引用和缺少独立练习的目标？

# 系统架构


## 当前源码结构（自动生成）

`student` → `src/self-study/run.py` · `teacher` → `src/templates/run_lesson.py`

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

## 设计说明（人工维护）

学习者想独立完成的任务决定内容范围。例如，同样给出两班准确率，目标可以是算出总准确率，也可以是解释分组趋势为何与总体趋势相反。第二个目标还要处理样本权重变化。只确认材料被引用过，无法判断两个目标是否都被覆盖。

## 单节生产

1. 学生端 self-study/run.py 与教师端 templates/run_lesson.py 调用同一套 core/workflow.py。调用者显式指定目标和材料，core/modules.py 读取文本或所选 Notebook 单元，按条件加载教学规范。
2. Agent 写出来源分析，区分已观察表现、自述、未知项，记录关键主张、条件及出处。目标和材料相同的任务可从已有分析分支。
3. 学生底稿要说明读者靠哪些前提重建结论。教师底稿还要安排课堂停点、追问和检查。core/design.py 检查步骤依赖与定位信息，两个分支各自写作。
4. 独立预审者核对正文、材料与适用规范。需要修订时重新写作、再审。工作流检查角色标识、版本及证据字段，最后导出 Markdown 供人工判断。

Python 负责读取、组织、验证和保存阶段结果。模型或人工负责理解、教学判断和内容创作。运行器自身不调用模型。单节之外的章节组织、跨篇引用和课堂多件交付有不同的验收需求。

# 设计决策

## 复用到哪一步

同一主张的出处与成立条件可以共用。教师根据课堂反应决定何时揭示答案，独立阅读者则要在文中找到缺失前提。分支点设在来源分析之后，以便分别设计和复核。目标有变化时重新启动分析，避免旧假设进入新任务。

## 哪些问题适合程序检查

依赖次序、摘录是否存在、版本是否一致可以机械核对。理由是否足够、为何该例能回应学习困难仍需独立判断。保持预审与写作分离，并用故意不完整的样例检验流程还能放过哪些错误。

## 从单节扩展到整套材料

优先检验一个跨章节任务。为每个学习目标找到必要的前提、讲解位置与独立作答机会，再检查修订一处后哪些页面和练习受影响。若只按文件个数考核，容易漏掉没有落在任何章节的目标。

# 研发进展


**已实现**　第三版单节流程可生成任务包、接收分端底稿、核对步骤、记录修订与预审、导出待人工审核稿。源码中的分支、规范校验和导出路径可通过合成用例复查。

**仍需人工组织**　系统自学已有知识目录与学习指导的编写约定。跨章先修、课件与讲稿逐页一致、材料更新后的多处联动仍需单独核查。

**下一项建议验证**　用两章共享一个前提的原创材料，修改该前提后，检查能否定位受影响的定义、例题、练习和答案。再移走一个被引用的文件，检验交付前能否发现。这里记录的是验证建议。

**证据边界**　尚不能从这些检查推断真实学生的独立迁移效果。讨论产品效果时需要另行收集授权的独立作答证据。

# 评测与限制


在本仓库根目录使用 Python 3.11 或更新版本运行以下命令。脚本只使用标准库和临时合成材料。

```sh
python3 -B src/evaluations/architecture_probe.py
```

脚本检验一组已知行为，包含故意触发的失败。正常退出表示复现了这些行为，不能解释为教学质量全部合格。

| 检查 | 观察与含义 |
| --- | --- |
| 相同材料、相同目标 | 两端收到相同分析任务。分支后加载的写作规范不同。 |
| 故意遗漏一个条件 | 仍可进入设计。逐份材料有引用无法保证每个目标都被覆盖。 |
| 尝试在分支中改变目标或代码选项 | 现有分支保留旧分析条件。需要改变条件时重新启动。 |
| 逆序写步骤，或用作者身份预审 | 两种输入均被拒绝。不同身份标识本身无法证明上下文隔离。 |
| 使用空泛评语并保留断链 | 含断链的稿件仍能进入人工审核。需要语义复核与独立的链接检查。 |
| 把普通 Markdown 导交旧版带学工具 | 缺少旧格式定位信息，不能直接兼容。 |

这里未运行真实模型对照实验，也没有把模拟审核当成学生学习证据。
