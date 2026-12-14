# 系统架构

公开源码与规范版本 `f2725315cbf1c87b`，共 36 个文件。

**本版已复现合成检查**，其中包含预期失败和已知限制。

## 当前源码结构（自动生成）

`student` → `src/self-study/run.py` · `teacher` → `src/templates/run_lesson.py`

单节命令　start、branch、next、submit、status、run、export

任务阶段（按声明列出）　design、plan、draft、review、revise

其他状态　blocked、human

下表从公开源码解析直接导入和顶层函数。条件导入也会列出，运行时动态依赖、外部命令和未公开文件不在表内。文件摘要可用来识别实现变化。

| 模块 | 项目内导入 | 顶层函数 | 文件摘要 |
| --- | --- | --- | --- |
| [core.design](src/core/design.py) | core.modules | fields, records, validate_plan, ids, validate_steps, checkpoints, segments, validate_replay | `c308db5c8a` |
| [core.modules](src/core/modules.py) | — | require, read, verified, load_rules, prepare | `e9e6cf9faa` |
| [core.workflow](src/core/workflow.py) | core.design, core.modules | digest, packet, validate, append, event, restore, record, main, cli | `5f0dc93218` |
| [self-study.guide](src/self-study/guide.py) | self-study.study | sections, heading, body | `29859d6e0a` |
| [self-study.run](src/self-study/run.py) | core.workflow | — | `6999cf01f2` |
| [self-study.study](src/self-study/study.py) | — | require, prose, field, block, heading, origin, render, check, revise, read, main | `84958d00a1` |
| [templates.feedback_manager](src/templates/feedback_manager.py) | — | load, active, norm, save, main | `c2fd83ca62` |
| [templates.run_lesson](src/templates/run_lesson.py) | core.modules, core.workflow, templates.feedback_manager, templates.teaching_entry | teacher_rules | `8fe688d87f` |
| [templates.teaching_entry](src/templates/teaching_entry.py) | templates.feedback_manager | apply_order, private_context, main | `d207e01be8` |

## 设计说明（人工维护）

学习者想独立完成的任务决定内容范围。例如，同样给出两班准确率，目标可以是算出总准确率，也可以是解释分组趋势为何与总体趋势相反。第二个目标还要处理样本权重变化。只确认材料被引用过，无法判断两个目标是否都被覆盖。

## 单节生产

1. 学生端 self-study/run.py 与教师端 templates/run_lesson.py 调用同一套 core/workflow.py。调用者显式指定目标和材料，core/modules.py 读取文本或所选 Notebook 单元，按条件加载教学规范。
2. Agent 写出来源分析，区分已观察表现、自述、未知项，记录关键主张、条件及出处。目标和材料相同的任务可从已有分析分支。
3. 学生底稿要说明读者靠哪些前提重建结论。教师底稿还要安排课堂停点、追问和检查。core/design.py 检查步骤依赖与定位信息，两个分支各自写作。
4. 独立预审者核对正文、材料与适用规范。需要修订时重新写作、再审。工作流检查角色标识、版本及证据字段，最后导出 Markdown 供人工判断。

Python 负责读取、组织、验证和保存阶段结果。模型或人工负责理解、教学判断和内容创作。运行器自身不调用模型。单节之外的章节组织、跨篇引用和课堂多件交付有不同的验收需求。
