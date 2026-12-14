# 系统架构

**第 2 版 · 课程规划与单元交接**　源码与规范摘要 `6f7a66b9566cde08`

课程样例复现了 3 个单元、2 条路线和 2 项独立任务。单节探针记录了 14 个观察点，包含已知缺陷。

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

