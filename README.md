# Teaching Agent · 项目上下文

系统将一组授权材料组织为可审核的单节教学内容。学生端交付能独立阅读的教材，教师端交付能在课堂上使用的讲稿。两端复用来源分析，分别设计内容、写作和预审。

**给 Chat 的单文件入口**　[直接读取 CONTEXT.md](https://raw.githubusercontent.com/Ccong1001/teaching-context/main/CONTEXT.md)

| 讨论目标 | 入口 |
| --- | --- |
| 数据如何流动，谁负责判断 | [系统架构](ARCHITECTURE.md) |
| 为什么保留两套底稿，如何取舍 | [设计决策](DECISIONS.md) |
| 哪些已经实现，哪些还需要验证 | [进展](PROGRESS.md) · [评测](EVALUATION.md) |
| 读代码、复跑合成用例 | [核心实现](src/core/workflow.py) · [验证脚本](src/evaluations/architecture_probe.py) |
| 看一篇自学成品 | [两个班的准确率都提高了，总准确率怎么反而降了？](src/self-study/learn/metrics.md) |

公开仓库仅包含选定的源码、通用规范、原创示例和项目说明。更新由主项目单向同步。这里没有学生档案、机构材料、真实订单和内部路线图。部分规范提及完整工作区的其他文件，本副本只覆盖下述单节流程及验证脚本。
