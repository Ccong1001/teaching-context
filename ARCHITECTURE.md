# 系统总图 · 谁负责什么，数据去了哪里

**第 18 版 · 原始来源与工作区验收范围**　源码与规范摘要 `3abfaaa104c6325e`

课程样例复现了 6 个单元、2 条路线和 5 项独立任务。单节探针记录了 17 个观察点，包含已知缺陷。

**教学意图与自主判断。** Core 保留获准沿用的经验、本人说明的目的和当时的条件。Teacher 据此选择合适的例子、问题或反例来建立初步理解，再从复习者的角度检查提炼能否独立使用。程序可以检查字体和位置，提炼是否抓住关键关系仍需结合内容判断。换课时重新判断哪些差异会改变设计。详见[导入与知识提炼](TEACHER.md)。

**经验中的判断尺度。** 教学意图说明要达到什么效果，获准参考的成熟成品展示当时如何取舍。模型结合新课的先修、图示和使用目的判断提炼的详略。程序不按字数、条数或与旧页的相似度判定教学质量。这个设计不增加首稿指令或自动评分项。

**经验的来源与解释。** Core 区分获准参考的原始经历、可修正的理解和本人明确同意的做法。Teacher 可以按教学问题回查相关页面、讲稿和教师选择保留的讨论片段。一次比较可能让教师发现新的目的，也可能只留下疑问。当前以文档和人工交接承载这项设计。

任务入口负责选择适用规范，执行阶段接收完整原文，独立预审核对原文与本版成稿。教师课程规划同时接收学情诊断、画像使用、课程分析和排课方法。私有档案仍受独立权限控制。

目标架构为一次安装、一个个人中心、多个独立工作区和一套共享引擎。个人中心管理项目与明确授权的跨课偏好，运行时按会话绑定具体工作区及版本。此处描述设计边界。

规划将共用运行入口与工作区构建分工处理。前者加载任务依赖和获准状态，后者按端选择文件，隔离程序与用户数据。两端继续共用教学规则。

两端分别处理交互。一次协作中区分用户的要求、系统的实际处理、本人明确表达的体验与产品意见。按各自授权处理，不从修订结果推定偏好。

收到学习指导时，先核实链接目标、可读正文与使用边界。课程层保存依据与适用条件，各讲按目标取得必要选段。两端分别核对收到的内容。已有成品单独用于回放。

## 知识底稿与使用界面

Markdown 目录保存学习指导、各讲正文和资源关系。Core 已在本地验证共用 HTML 渲染与定位。学生端安排阅读和按需带学，教师端维护课堂稿、展示、口述与独练。两端共享核实过的知识，各自维护表达与权限。

## 动态决策的输入边界

完整工作区按端、范围、知识点与来源分别建立临时会话，显式提供作答顺序、帮助条件、结果和障碍。输出说明可见证据、当前判断和建议。撤销末条会产生新版本，撤回会关闭该对象。未自动读取个人历史。公开副本只含这部分的说明。

## 单讲协议 4 如何划分职责

同一授权与目标下，Core 保存来源取舍、知识关系和前提。进入设计后，笔记或课堂稿各自绑定四阶段指令和验收依据。笔记能单独交付。完整项目另有只读带学入口，按读者选定的普通 Markdown 小节开始对话。带学过程不自动进入笔记，公开副本没有收录这个新工具。

## 同一组材料可以产生三种不同任务

“用这些材料从头学大模型”需要阶段规划。“帮我手写一次 Multi-Head Attention”可以直接做一个单元。“我在现有讲义里看不懂这次转置”先定位原段，可能一张索引表就能解决。选择错入口会带来真实成本。把一个追问重做成整份章节会覆盖个人笔记，反过来，逐章回答也很容易漏掉一项跨章要求。

```text
请求、允许使用的材料、已见表现、时间与交付约束
   │
   ├─ 已有内容 → 定位原段或原课 → 解释、修订或只读核查 → 核对受影响位置
   │
   └─ 新建内容 → 选交付端
                    ├─ 学生：目标、起点、允许阅读的材料
                    └─ 教师：授权、学情、课时、考核与可见范围
                           │
             ┌─────────────┴──────────────┐
             │                            │
       整套学习或课程                  单节委托
       目标 → 知识关系 → 路线             │
       学习指导 → 选择单元                │
             └─────────────┬──────────────┘
                           ↓
        核对来源 → 分端底稿 → 成稿 → 独立预审
                               ↑       │
                               └─ 修订 ┘
                           ↓
                    导出待人工审核稿
             ┌─────────────┴──────────────┐
       学生阅读与自测                 教师试讲与配套验收
       追问、续学、修订               实际作答、课后复盘
             └────── 定位下一次需要改动的环节 ──────┘
```

图的中段有实际运行器。两端最下方包括独立工具、Agent 操作和人工判断，尚无一个命令能自动完成整套交付、长期跟踪和效果验证。

## 三类执行者

| 执行者 | 需要做的决定 | 留下的东西 | 不能替谁决定 |
| --- | --- | --- | --- |
| 学习者或教师 | 说明任务、选择授权范围、确认实际起点和用途 | 原始需求、获准材料、可观察的作答或使用反馈 | 一个“懂了”不能替代独立应用 |
| 写作 Agent 与独立预审者 | 判断证据、选择例子、设计讲法、独立复算、指出缺口 | 规划答复、来源分析、分端底稿、正文、审核与修订意见 | 生成者不能自行签收自己的稿件 |
| Python 程序 | 按输入选择规则，核对编号、依赖、版本、引用、状态与权限范围代号 | 阶段任务包、运行记录、可读指导和待审稿 | 程序无法判断引文是否真的支持结论，范围代号也不验证现实身份 |

## 六个模块之间交接什么

| 模块 | 接收 | 核心决定和输出 | 下游如何使用 |
| --- | --- | --- | --- |
| 请求分流与教学规范 | 本次操作、交付端、可读可写范围 | 选取本次必需的教学规则、业务约束和例外 | 课程规划或普通单节获得不同的任务包 |
| 材料与知识分析 | 原件、摘编、指定代码单元 | 区分材料身份、条件和相互关系，建立有出处的主张 | 规划时确定知识归属，单节时决定讲与不讲 |
| 课程计划 | 逐项目标、知识前提、学习起点 | 课程版本、单元职责、路线、独立任务、学习指导 | 被选中的单元继承完成该任务需要的依据 |
| 单元生产 | 指定单元或独立任务 | 共用分析、端内步骤、文章或讲稿、逐步复核 | 仅合格状态允许导出待人工审核稿 |
| 交付与使用 | 文章、课堂材料、练习、答案和使用情境 | 学习目录、可见材料、课堂动作、阅读位置与作答条件 | 把错误定位到材料、讲法、练习或真实表现 |
| 质量与反馈 | 原任务、实际版本、修改和证据 | 本次修订、课程改法、规则候选或工程缺陷 | 下一次以同条件复测，并检查不该受影响的旁路 |

## 持久化到底保存了什么

| 对象 | 保存时间和内容 | 为什么需要另一个对象 |
| --- | --- | --- |
| `course.json` | 课程启动时保存目标、编号后的要求、原材料、端、范围摘要和规划约束 | 这是当时收到的任务，未写入分章决定 |
| `outline.json` | 规划答复通过后保存知识关系、单元、路线、检验和与输入绑定的摘要 | 读者使用导出的指导，程序从结构化计划选择单元 |
| `input.json` | 一个单元启动时冻结本次实际输入、规则、输出端和可选的课程绑定 | 上游调整后仍能检查旧单元当时拿到了什么 |
| `step-00.json` 等连续文件 | 每次接受提交后追加阶段、执行者、结果、任务包摘要和前一条记录摘要 | 恢复时重放历史，发现缺步或意外改动。摘要不是身份签名 |
| 导出的 Markdown | 学习指导或待审单元正文 | 不含完整的审核过程，也不等于教学效果报告 |
| 个人续学与笔记版本 | 仅在相应工具和授权下，分别保存停点、作答条件或个人笔记的变更关系 | 阅读进度与章节生产版本不能互相推导 |

前四类文件可能含有明文材料或私人信息。主项目的运行目录与公开教学示例分开。公开仓库没有任何读者的个人运行目录。

## 当前源码结构（自动生成）

`student` → `src/self-study/run.py` · `teacher` → `src/templates/run_lesson.py`

课程命令　course start、course submit、course guide、course status、course next

单节命令　start、branch、next、submit、status、run、export

任务阶段（按声明列出）　design、plan、draft、review、revise

其他状态　blocked、human

下表从公开源码解析直接导入和顶层函数。条件导入也会列出，运行时动态依赖、外部命令和未公开文件不在表内。文件摘要可用来识别实现变化。

| 模块 | 项目内导入 | 顶层函数 | 文件摘要 |
| --- | --- | --- | --- |
| [core.course](src/core/course.py) | core.design, core.modules, core.workflow | objective_rules, instruction, index, ordered, validate, render, planning_rules, course_rules_for, load, select, attach, validate_coverage, cli | `dd80cb9a65` |
| [core.design](src/core/design.py) | core.modules | policy, contains, terms_in, review_terms, fields, records, validate_plan, ids, validate_steps, checkpoints, segments, validate_replay, validate_product, validate_product_review | `f06e5510f1` |
| [core.modules](src/core/modules.py) | — | require, read, verified, load_rules, prepare, prepare_selected | `9f672a5da9` |
| [core.workflow](src/core/workflow.py) | core.course, core.design, core.modules | digest, quality_fields, apply_product, packet, visible_markdown, validate, append, actor_key, event, restore, record, validate_options, main, cli | `d89e3220eb` |
| [self-study.guide](src/self-study/guide.py) | self-study.study | sections, heading, body | `29859d6e0a` |
| [self-study.run](src/self-study/run.py) | core.modules, core.workflow | course_rules | `e187d956aa` |
| [self-study.study](src/self-study/study.py) | — | require, prose, field, block, heading, origin, render, check, revise, read, main | `84958d00a1` |
| [templates.feedback_manager](src/templates/feedback_manager.py) | — | load, active, norm, save, main | `c2fd83ca62` |
| [templates.run_lesson](src/templates/run_lesson.py) | core.modules, core.workflow, templates.feedback_manager, templates.teaching_entry | _classroom_text, check_classroom, teacher_rules, load_documents, preparation_gate, course_rules | `a90cd3ee9e` |
| [templates.teaching_entry](src/templates/teaching_entry.py) | templates.feedback_manager | apply_order, private_context, main | `f297302062` |

