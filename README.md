# Teaching Agent · 项目上下文

**本次变化**　在单节流程上游增加分端规划、知识依赖、学习路线和带版本的单元交接。普通单节分支开始拒绝改写目标或代码选项。

**第 2 版 · 课程规划与单元交接**　源码与规范摘要 `6f7a66b9566cde08`

课程样例复现了 3 个单元、2 条路线和 2 项独立任务。单节探针记录了 14 个观察点，包含已知缺陷。

系统把课程目标拆成可检验的任务，组织知识前提和学习路线，再按单元制作自学教材或教师讲稿。已有明确范围的单节任务可直接启动。

**给 Chat 的单文件入口**　[读取 CONTEXT.md](https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/CONTEXT.md)

| 想了解什么 | 阅读入口 |
| --- | --- |
| 最新变化与历史原因 | [版本演进](EVOLUTION.md) · [设计决策](DECISIONS.md) |
| 课程、单元和预审如何交接 | [架构与模块表](ARCHITECTURE.md) · [课程实现](src/core/course.py) · [单元实现](src/core/workflow.py) |
| 哪些行为已验证 | [进展](PROGRESS.md) · [评测与复现](EVALUATION.md) |
| 看具体产物 | [分段速率学习指导](src/evaluations/course-guide.md) · [准确率自学范例](src/self-study/learn/metrics.md) |

本仓库从主项目单向同步选定的源码、通用规范与原创示例。可以复跑学生端课程交接和两端单节合成检查。教师整课规划还依赖私有业务规范，公开副本不提供该路径的完整运行条件。
