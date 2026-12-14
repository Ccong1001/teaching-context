# teaching 目录地图

**第 18 版 · 原始来源与工作区验收范围**　源码与规范摘要 `3abfaaa104c6325e`

课程样例复现了 6 个单元、2 条路线和 5 项独立任务。单节探针记录了 17 个观察点，包含已知缺陷。

从工作区根目录看，`core/` 管两端共用的教学规则和运行流程，`self-study/` 服务学生，`skills/` 与 `templates/` 配合支持教师。要看这些部分怎样一起工作，可以沿下方的《大模型基础》示例走一遍。

## 工作区层级

这张图展开到主要子目录和关键文件。省略缓存、重复的运行记录与私有名称。花括号中的名称表示同级目录。图中路径相对本地 `teaching/`，公开副本仅收录经过审核的部分文件。

```text
teaching/
├── README.md                         项目介绍与使用入口
├── AGENTS.md                         按任务选流程、能力和授权范围
├── core/                             学生端与教师端共用
│   ├── README.md                     课程规划、单元运行和交接约定
│   ├── learning.md                    教学决策与学习证据
│   ├── design.md                      底稿结构与验收要求
│   ├── technical.md                   技术推导与实现核对
│   ├── capabilities.md                能力范围
│   ├── standards/                     细分规范，含语言、来源和评测
│   ├── constraints.json               运行时共用约束
│   ├── rule-hashes.json               规范版本校验
│   ├── modules.py                     装配本次需要的规则
│   ├── course.py                      课程计划、路线检查、单元交接
│   ├── workflow.py                    阶段推进、退回、复审和导出
│   └── design.py                      检查依据、依赖关系与正文定位
├── self-study/                       学生端
│   ├── AGENTS.md                     自学任务入口
│   ├── run.py                        调用共用流程制作教材
│   ├── learn/                        学习指导、篇章组织与阅读范例
│   ├── study.py                      排版单节教材和局部补讲
│   ├── guide.py                      单轮阅读与练习
│   ├── resume.py                     显式保存与恢复学习位置
│   ├── merge.py                      核对后增量补写
│   ├── writeback/                    修订决策、正文改写与版本管理
│   └── {cases,example}/              示例输入与演示材料
├── skills/                           教师端按任务选用的十二项能力
│   ├── {teacher-profile,institution-onboarding,student-profile}/
│   ├── {course-intake,student-diagnosis,course-analysis}/
│   ├── {lesson-planning,teaching-design,teacher-script}/
│   └── {delivery-review,course-retrospective,feedback-learning}/
├── templates/                        教师端执行入口和配套规范
│   ├── teaching_entry.py             按任务加载适用规范
│   ├── run_lesson.py                 调用共用流程制作教师讲稿
│   ├── data-science/                 学科层、专项与课程适配
│   ├── delivery-review/              成套交付与版本核对
│   ├── feedback/                     反馈处理和授权规则
│   └── tools/                        交付检查与回归测试等工具
├── evaluations/                      验证样例与复验依据
│   ├── course-source.md              S1，知识内容与范围
│   ├── course-goals.md               S2，能力目标与核验条件
│   ├── course-example.json           结构化计划样例
│   ├── course-guide.md               可阅读的学习指导
│   ├── architecture_probe.py         单节运行行为检查
│   ├── assessment/                   评测材料
│   └── history/                      历史证据，按原版本解读
├── product/                          用户指南与产品交付
│   ├── candidates/                   待验收版本
│   ├── pilot/                        试用材料
│   └── releases/                     已发布版本
├── archive/                          历史归档，仅本地
├── .github/                          上下文维护与同步
│   ├── context/
│   │   ├── pages/                    项目说明源稿，本篇也在这里
│   │   ├── files.txt                 公开源码与规范清单
│   │   ├── originals.py              原文选取、节选与合订
│   │   ├── roadmaps.py              生成公开任务状态并校验路线依据
│   │   ├── course_probe.py           验证公开样例的课程交接
│   │   ├── versions.json             版本说明和复核摘要
│   │   └── export.py                 组装页面并检查输出
│   └── workflows/context.yml         自动同步工作流
└── teaching-context/                 公开仓库的独立本地检出
```

真实课程与机构原件在工作区另行保存。教师配置、订单、个人偏好和内部规划也有各自的授权范围。目录图只说明项目分工，不列出这些资料的路径或内容。

## 顺着一章找到相关文件

1. **核对输入。** 在 `evaluations/` 对读 `course-source.md` 和 `course-goals.md`。前者解释可教内容，后者提出独立任务。例如知道 Attention 的定义，还要另外验证能否手写 Multi-Head Attention。
2. **看一章如何拆成六讲。** 在 `course-example.json` 找到第一讲 `foundations` 和第二讲 `transformer`，再到 `course-guide.md` 对照学习顺序。若要追查复习路线为什么允许跳过第一讲，读 `core/course.py` 里的先修与覆盖检查。
3. **追到一讲的交付。** 学生教材从 `self-study/run.py` 进入。教师先根据 `skills/` 下相应的 `SKILL.md` 选任务，用 `templates/teaching_entry.py` 读取规范，再从 `templates/run_lesson.py` 进入。两端共用 `core/workflow.py`，分别编写底稿和成稿。要查某一处为什么被退回，先对照 `core/design.md` 的要求，再查 `core/design.py` 的检查条件。
4. **区分学习后续和系统验证。** 学生要接着读，查 `self-study/resume.py`。要把一次追问融回教材，查 `self-study/writeback/`。要复验程序是否拒绝错误输入，查 `evaluations/` 的探针和 `templates/tools/` 的测试。测试通过不能证明学习者独立完成了任务。

## 本地与 GitHub 怎样对应

| 想找的内容 | 在 teaching 中维护 | 在 teaching-context 中阅读 |
| --- | --- | --- |
| 目录地图 | `.github/context/pages/DIRECTORY.md` | `DIRECTORY.md`，也并入 `CONTEXT.md` |
| 模块流程 | `.github/context/pages/` 下各专题 | 根目录同名页面和 `CONTEXT.md` |
| 共用教学决策 | `core/learning.md` | `src/core/learning.md` 和 `DESIGN.md` |
| 课程计划样例 | `evaluations/course-example.json` | `src/evaluations/course-example.json` |

日常修改应落在左侧对应的源文件。同步时，导出器重新组合页面、选取原文、运行复验并校验版本。目录图由维护者按结构变化更新，新增目录不会自动公开。公开仓库只包含选定的文件，看到文中提及的本地路径时，可以先从公开仓库根目录的 `src/` 查找。
