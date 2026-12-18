# Teaching Agent · 快速了解项目

**第 18 版 · 原始来源与工作区验收范围**　源码与规范摘要 `3abfaaa104c6325e`

课程样例复现了 6 个单元、2 条路线和 5 项独立任务。单节探针记录了 17 个观察点，包含已知缺陷。

理解意图时，先区分本次要求、本人解释的原因和模型推测。跨课沿用经验须经本人授权，并在新任务中重新核对适用条件。详见 DECISIONS.md 和 TEACHER.md。

Teaching 把同一组材料做成学生能独立阅读的教材和教师能实际使用的讲稿。核心问题是怎样把学习目标、来源依据、教学顺序与无提示作答对应起来。下面概括项目全貌，后附可单独读取的直链。

## 设计与流程

收到学习指导时，先按授权核对它所指的原文、教程、论文或 Notebook。保留未读项及其影响。已完成的章节和旧例只用于明确的历史回放，缺失的来源仍须单独核实。

把原始请求拆成目标、先修关系和独立任务，再逐条检查每条学习路线能否覆盖目标。这样可以发现跳读时遗漏的练习。若一开始就漏拆了目标，程序仍可能通过，所以审核者要回看原始要求。

单讲依次经过来源分析、分端底稿、写作、独立预审、必要的修订与人工验收。概念讲允许多个并列结论，各自检查前提与反例。操作讲沿同一输入逐步复算。学生端强调离开对话后能否重建推理，教师端检查展示、口述、误答处理和独练能否衔接。

## 已验证的工作与局限

《大模型基础》一章含四个模块、六讲、两条路线和五项独立任务。《大模型理论基础》是第一讲，Attention 是讲内知识点。公开测试以原创示例和预制答复回放历史流程，能核对课程交接并拒绝部分遗漏。完整工作区另测了目录与续学停点。六篇笔记尚缺逐讲独立预审记录。

单篇入口仍可能漏掉某个条件，空泛评语也可能让含断链的稿件进入人工审核。模拟测试没有证明真人学习增益或教师节省时间。

## 单讲交付和三级验收

完整工作区已有《大模型理论基础》的专用样例。Markdown 保存底稿，HTML 供阅读和备讲，PPTX 用于授课。已检查版本、页序和关键计算。通用流程仍导出待审 Markdown，尚未验证整章自动生成并同步多种格式。

工程验收检查程序和文件。成品人审判断讲解与课堂使用是否合适。真人效果另看无提示作答和迁移。AI 预审只能辅助定位问题，评价本身也需要独立验证。公开副本不含个人学习记录、单讲构建工具或离线适配器。

## 下一步怎样判断

产品 V2.0 验证本人首次使用和第二次接续，V2.1 并行验证独立安装。设计目标是一次安装、一个个人中心、多个隔离工作区，共用一套引擎。学生和教师分别验收。公开上下文用于理解项目，不能当作安装包。

Core 检查来源整合、跨端规则、纠错迁移和版本回退。Product 分两条线验证。学生端观察跨篇续学、笔记修订与独立迁移，教师端观察首次独立备课、课堂补救和再次使用。研究侧区分模拟成绩、提示依赖和换题后的真实表现。任务完成只代表该项约定范围通过。

讨论项目时请区分已验证行为、设计目标和待验证假设。若只读到这份摘要，请明确说明阅读范围。若无法跟随链接，请让分享者把所需网址直接贴进对话。

**任务快照**　K00 已完成 · K04 进行中 · O05 待验证（O14） · S02 待验证（S13）

## 直接读取专题

设计取舍  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/DECISIONS.md

研发进展  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/PROGRESS.md

评测  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/EVALUATION.md

Core 技术路线  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/CORE.md

Product 产品路线  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/PRODUCT.md

任务状态  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/BACKLOG.md

评测研究  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/RESEARCH.md

版本演进  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/EVOLUTION.md

总路线  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/ROADMAP.md

## 设计原文分篇

1/4 架构与共用决策  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/DESIGN-1.md

2/4 底稿与多来源合读  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/DESIGN-2.md

3/4 技术推导与自学目录  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/DESIGN-3.md

4/4 笔记修订与评测  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/DESIGN-4.md

全部直链与转发说明  https://raw.githubusercontent.com/Ccong1001/teaching-context/refs/heads/main/LINKS.txt

【AGENT 结束】
