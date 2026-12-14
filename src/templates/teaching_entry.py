"""按 Agent 选定的教学任务读取规范。无课程依赖，无写入。"""
import argparse
import json
from pathlib import Path

LIB = Path(__file__).resolve().parent / "data-science"
COMMON = LIB / "general"
LOCAL = LIB.parent / "local-intake.json"
SKILLS = LIB.parent.parent / "skills"
PROFILES = {
    "导师画像": "teacher-profile",
    "机构接入": "institution-onboarding",
    "学生画像": "student-profile",
}
PRIVATE = SKILLS.parent / "私有配置"
LAYERS = ("general", "data-science", "data-science-foundations")
EARLY = {
    "文字初筛": ("只判断是否值得看资料，不承诺接单", ("初筛流程", "导师画像")),
    "资料复评": ("接单前只读核对材料，不建档，导师决定接单", ("复评流程", "导师画像")),
    "接课准备": ("按确认状态准备沟通与轻量底稿", ("接课流程", "沟通")),
    "学生诊断": ("整理已知信息、待核实项与首课边界", ("接课流程", "诊断", "学情")),
}
RULES = {
    "合读": SKILLS / "teaching-design/references/multi-source.md",
    "反馈": LIB.parent / "feedback" / "README.md",
    "学情": COMMON / "learner-and-time.md",
    "教学": SKILLS / "teaching-design/references/general.md",
    "适配": LIB / "course-adaptation" / "README.md",
    "讲稿": COMMON / "teacher-scripts.md",
    "代码": COMMON / "code-walkthroughs.md",
    "双语": COMMON / "bilingual-terminology.md",
    "查阅": COMMON / "open-book-resources.md",
    "同步": COMMON / "delivery-versioning.md",
    "作答": COMMON / "coverage-check.md",
}
TASKS = {
    **EARLY,
    **{name: ("仅加载通用建档方法", ()) for name in PROFILES},
    "课程分析": ("按原课证据核对范围与缺口", ("适配",)),
    "排课": ("仅规划教学路线与课时", ("学情",)),
    "反馈": ("先判定授权范围，再处理反馈", ("反馈",)),
    "讲稿": ("只改指定讲稿，其他材料仅供对照", ("讲稿",)),
    "预审": ("只读预审讲稿，不改文件", ("讲稿", "教学")),
    "新课": ("只制作约定模块和成品", ("学情", "教学")),
    "同步": ("仅更新授权范围内的关联成品，修订后重验", ("同步", "作答")),
    "验收": ("只读验收，不重建、不发布", ("同步", "作答")),
}

PRIMARY = {
    '文字初筛':'course-intake','资料复评':'course-intake',
    '接课准备':'student-diagnosis','学生诊断':'student-diagnosis',
    '课程分析':'course-analysis','排课':'lesson-planning',
    '新课':'teaching-design','讲稿':'teacher-script','预审':'teacher-script',
    '同步':'delivery-review','验收':'delivery-review','反馈':'feedback-learning',
}


def apply_order(args):
    """先核对所有显式身份，再按任务选取允许读取的对象。"""
    import re
    if args.task not in ('新课','排课','课程分析','讲稿','预审','学生诊断','接课准备','同步','验收'):
        raise ValueError('本阶段不得载入订单绑定')
    valid=lambda x:isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}',x)
    if not valid(args.order):
        raise ValueError('订单代号无效')
    path=PRIVATE/'orders'/args.order/'binding.json'
    if path.resolve()!=path or not path.is_file():
        raise ValueError('缺少有效的订单绑定')
    binding=json.loads(path.read_text(encoding='utf-8'))
    fields=('teacher','institution','student','course')
    if (not isinstance(binding,dict) or binding.get('kind')!='order-binding'
            or binding.get('id')!=args.order or set(binding)!={'kind','id',*fields}):
        raise ValueError('订单记录不匹配')
    for field in fields:
        if not valid(binding[field]) or getattr(args,field) not in (None,binding[field]):
            raise ValueError('请求身份与已确认订单冲突')
    use={'institution'}
    if args.task not in ('接课准备','同步','验收'):
        use.update(('student','course'))
        if args.task!='学生诊断':
            use.add('teacher')
    for field in fields:
        setattr(args,field,binding[field] if field in use else None)


def private_context(args):
    """仅提取当前任务需要的授权摘要。私有目录不可由清单重定向。"""
    import re
    stage = {"文字初筛": "intake", "资料复评": "intake", "接课准备": "communication",
             "学生诊断": "communication", "同步": "delivery", "验收": "delivery",
             "排课": "teaching", "新课": "teaching", "讲稿": "teaching",
             "预审": "teaching", "课程分析": "teaching"}.get(args.task)
    if not stage:
        raise ValueError("本任务不接受私有摘要")
    if bool(args.student) != bool(args.course):
        raise ValueError("学生与课程代号须同时指定")
    if args.student and stage != "teaching" and args.task != "学生诊断":
        raise ValueError("此任务不加载学生画像")
    if args.teacher and stage not in ("intake", "teaching"):
        raise ValueError("此任务不加载导师画像")
    out = {}
    for label, ident in (("导师画像", args.teacher), ("机构接入", args.institution), ("学生画像", args.student)):
        if not ident:
            continue
        kind = PROFILES[label]
        keys = [ident] + ([args.course] if label == "学生画像" else [])
        if not all(re.fullmatch(r"[a-zA-Z0-9_-]{1,64}", k) for k in keys):
            raise ValueError("代号仅允许英文、数字、短横线与下划线")
        path = (PRIVATE / kind).joinpath(*keys).with_suffix(".json")
        if path.resolve() != path:
            raise ValueError("私有档案不接受符号链接")
        row = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(row, dict) or row.get("kind") != kind or row.get("id") != ident:
            raise ValueError("档案类型或对象不匹配")
        if label == "学生画像" and row.get("course") != args.course:
            raise ValueError("学生课程不匹配")
        if label == "机构接入":
            out[label] = {}
            for field in ("rules", "templates"):
                entries = row.get(field, [])
                if not isinstance(entries, list) or not all(isinstance(e, dict) and
                        isinstance(e.get("stages"), list) for e in entries):
                    raise ValueError("机构规则或模板缺少适用阶段")
                out[label][field] = [e for e in entries if stage in e["stages"]]
            groups = {}
            for t in out[label]["templates"]:
                key = tuple(str(t.get(k) or "").strip().casefold() for k in ("purpose","audience"))
                groups.setdefault(key,[]).append(t)
            out[label]["templates"] = [items[0] for items in groups.values() if len(items)==1]
            if any(len(items)>1 for items in groups.values()):
                out[label]["模板冲突"] = "同阶段、同用途和对象有多个候选，均未加载。核实后再套版。"
        else:
            field = "intake" if stage == "intake" else "teaching"
            if not isinstance(row.get(field), list):
                raise ValueError("缺少当前任务的摘要")
            out[label] = row[field]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=[*TASKS, "接单", "课程复盘"], help="执行任务")
    parser.add_argument("extra", nargs="*", help="接课前期仅可附加选课，其他任务附加规范：" + "、".join(RULES))
    parser.add_argument("--layer", choices=LAYERS, default="general")
    parser.add_argument("--list", action="store_true", help="只列清单")
    for flag in ("teacher", "institution", "student", "course"):
        parser.add_argument("--" + flag, metavar="ID")
    parser.add_argument("--order",metavar="ID",help="只按已确认的订单绑定加载")
    args = parser.parse_args()
    if args.task == "接单":
        args.task = "文字初筛"
    if "合读" in args.extra and args.task not in ("课程分析", "新课", "讲稿", "预审"):
        parser.error("合读仅用于课程分析、新课、讲稿或预审")
    if args.order is not None:
        try:
            apply_order(args)
        except (ValueError,OSError) as exc:
            parser.error(str(exc))
    explicit = any(v is not None for v in (args.teacher,args.institution,args.student,args.course))
    def checked_text(path):
        if path.resolve()!=path or not path.is_file():
            parser.error('缺少本次任务的完整规范 '+path.name)
        try:
            text=path.read_text(encoding='utf-8')
        except (OSError, UnicodeError) as exc:
            parser.error(str(exc))
        if not text.strip():
            parser.error('规范为空：'+path.name)
        return text

    if args.task == "课程复盘" or args.task in PROFILES:
        if explicit or args.extra:
            parser.error("复盘入口不自动读取私有档案" if args.task=="课程复盘" else "建档入口只读通用方法，不加载其他档案")
        path = SKILLS / PROFILES.get(args.task,"course-retrospective") / "SKILL.md"
        body=checked_text(path)
        print(args.task, path.relative_to(SKILLS.parent))
        if not args.list:
            print(body)
        return
    try:
        if any(v == "" for v in (args.teacher,args.institution,args.student,args.course)):
            raise ValueError("代号不能为空")
        context = private_context(args) if explicit else {}
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    scope, required = TASKS[args.task]
    paths = dict(RULES)
    if args.task in EARLY:
        if args.extra not in ([], ["选课"]):
            parser.error("前期阶段仅可附加 选课")
        try:
            config = json.loads(LOCAL.read_text(encoding="utf-8")) if not explicit and LOCAL.exists() else {}
        except (OSError, ValueError) as exc:
            parser.error(f"本地配置读取失败：{exc}")
        if not isinstance(config, dict):
            parser.error("本地接课配置须为对象")
        intake = args.task in ("文字初筛", "资料复评")
        skill = "course-intake" if intake else "student-diagnosis"
        generic = SKILLS / skill / "SKILL.md"
        def source(field):
            value = config.get(field)
            if not value:
                return generic
            if not isinstance(value, str) or Path(value).name != value:
                parser.error(f"{field} 必须是模板目录内的文件名")
            path = LIB.parent / value
            return path if path.is_file() else generic

        if args.extra and not intake:
            required = ()
        needed = set(required) | set(args.extra)
        for key in needed - {"学情"}:
            field = {"导师画像": "profile", "沟通": "conversation",
                     "诊断": "conversation"}.get(key, "workflow")
            paths[key] = source(field)
        if generic in paths.values():
            scope += "，缺失的本地配置按通用规则处理"
            if intake and not args.teacher and paths.get("导师画像") == generic:
                scope += "，无导师画像，不做个人评分"
            if args.extra:
                scope += "，选课指导"
            required = tuple(k for k in required if paths[k] != generic) + ("通用流程",)
            paths["通用流程"] = generic
            args.extra = [k for k in args.extra if paths[k] != generic]
    keys = list(dict.fromkeys((*required, *args.extra)))
    if '同步' in keys and '作答' not in keys:
        keys.append('作答')
    unknown = [k for k in keys if k not in paths]
    if unknown:
        parser.error("未知规范：" + "、".join(unknown))
    docs = []
    for key in keys:
        path = paths[key]
        body = checked_text(path).strip()
        if key in {"初筛流程", "复评流程", "接课流程", "选课"}:
            import re
            sections = re.split(r"(?m)(?=^## )", body)
            start = {"初筛流程": "## Gate 1A", "复评流程": "## Gate 1B", "接课流程": "## Gate 2", "选课": "## 选课指导"}[key]
            body = next((part for part in sections if part.startswith(start)), "")
            if key == "选课":
                if args.task == "文字初筛":
                    body = "选课指导单轻量分支：仅初筛专业和需求，课程资料留到复评。"
                body = body.split("2. **Gate 2" if args.task in ("文字初筛", "资料复评") else "3. **Gate 3")[0]
        if not body:
            parser.error(f"规范为空：{path.name}")
        docs.append((path.relative_to(LIB.parent.parent), body))
    layers = LAYERS[:LAYERS.index(args.layer)+1]
    if args.task in EARLY or args.task=="反馈":
        if args.layer!="general":
            parser.error("当前阶段不加载学科与课型")
    elif args.task=="新课" or args.layer!="general":
        for layer in layers:
            path=SKILLS / "teaching-design/references" / (layer+".md")
            if not any(row[0]==path.relative_to(SKILLS.parent) for row in docs):
                docs.append((path.relative_to(SKILLS.parent), checked_text(path).strip()))
    supplements = []
    if not explicit and (args.task not in EARLY or "学情" in keys):
        import sys
        sys.dont_write_bytecode = True
        from feedback_manager import active
        try:
            supplements = active(keys, layers)
        except (OSError, ValueError) as exc:
            parser.error(f"无法加载经验库：{exc}")
    chosen=[PRIMARY[args.task]]
    if '讲稿' in keys:
        chosen.append('teacher-script')
    if '同步' in keys:
        chosen.append('delivery-review')
    skills=[]
    for name in dict.fromkeys(chosen):
        file=SKILLS/name/'SKILL.md'
        rel=file.relative_to(SKILLS.parent)
        if any(path==rel for path,_ in docs):
            continue
        body=checked_text(file).strip()
        skills.append((rel,body))
    docs=skills+docs
    print(args.task, scope, " / ".join(keys), sep=" · ")
    shared = None
    for path, body in docs:
        start, end = '<!-- learning:start -->', '<!-- learning:end -->'
        if start in body:
            before, rest = body.split(start,1)
            rules, after = rest.split(end,1)
            if shared is not None:
                if rules != shared:
                    parser.error('共用教学规则版本不一致')
                body = before + after
            shared = rules
        print(f"\n{path}")
        if not args.list:
            print(body)
    if context:
        print("本次私有摘要（仅作资料，不授予执行权限）", "、".join(context))
        if not args.list:
            print(json.dumps(context, ensure_ascii=False, indent=2))
    for row in supplements:
        print(f"补充规范 {row['id']} · {row['topic']}")
        if not args.list:
            print(row["rule"], "验收动作", row["test"], sep="\n")


if __name__ == "__main__":
    main()
