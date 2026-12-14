"""Exercise product-specific review and the shared plan using temporary synthetic inputs, without invoking any model."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
STUDENT = ROOT / "self-study/run.py"
TEACHER = ROOT / "templates/run_lesson.py"


def probe(work, legacy=False):
    def invoke(entry, *args, reject=None):
        proc = subprocess.run([sys.executable, "-B", entry, *args], cwd=work,
                              capture_output=True, text=True)
        if reject:
            if not proc.returncode or reject not in proc.stderr + proc.stdout:
                raise RuntimeError("Recheck prior rejection: " + reject + proc.stderr)
            return
        proc.check_returncode()
        if args[0] != "export":
            return json.loads(proc.stdout)

    def submit(entry, name, obj, actor="writer", reject=None):
        path = work / "reply"
        path.write_text(obj if isinstance(obj, str) else json.dumps(obj), encoding="utf-8")
        return invoke(entry, "submit", name, "--actor", actor, "--reply", path, reject=reject)

    def expect(label, value):
        if not value:
            raise RuntimeError("Boundary changed, inspect " + label)
        print(label)

    goal = "解释因果注意力，并说明右侧填充时如何选择有效标签"
    fact = "因果注意力中当前位置仅能访问自身与之前的位置。"
    condition = "计算损失时应排除填充标签。"
    (work / "source.md").write_text(fact + condition, encoding="utf-8")
    options = ("--goal", goal, "--raw", "source.md")
    if not legacy:
        theory = invoke(STUDENT, "start", "theory", *options)
        expect("01a unmarked topics use concepts without an example obligation",
               theory["structure"] == "concepts" and "给 example 对象" not in theory["instruction"])
        options += ("--structure", "steps")
    start = invoke(STUDENT, "start", "student", *options)
    other = invoke(TEACHER, "start", "teacher", *options)
    expect("01 identical plan packets for matching inputs", start == other)
    # Deliberately omit the second goal and clause from the analysis.
    plan = dict(goal="确定可见位置", reported="未提供", observed="未作答", unknown="基础",
                dependencies="查询与键的位置", adaptation="指定从零编号", visual="文字可读",
                check="增加一个填充位置", sources={"S1": "定义"}, claims=[
                    dict(id="causal", statement=fact, condition="从左向右", decision="定义",
                         use="teach", refs=[dict(source="S1", quote=fact)])])
    submit(STUDENT, "student", dict(plan, example={}), reject="缺少具体内容 input")
    print("02 procedural plan requires example fields")
    plan["example"] = dict(input="第 2 行", conventions="从零编号",
                           expected="键位置 0 至 2", contrast="双向注意力可见后续位置")
    s = submit(STUDENT, "student", plan)
    t = submit(TEACHER, "teacher", plan)
    expect("03 missing requested condition still reaches design",
           s["phase"] == t["phase"] == "design" and condition not in str(s["plan"]))
    expect("04 single unit uses student note rules",
           set(s["documents"]) == {"self-study/learn/study-guide.md"})
    expect("05 teacher design has script rules without full course SOP",
           "templates/teaching-sop.md" not in t["documents"]
           and "templates/data-science/general/teacher-scripts.md" in t["documents"])
    if not legacy:
        expect("05a common analysis then separate products",
               "product" not in start and s["product"]["kind"] == "note"
               and t["product"]["kind"] == "lesson")
    overlay = ("branch", "extended", "--from-session", "student",
               "--layer", "data-science-foundations", "--include", "code")
    if legacy:
        extra = invoke(TEACHER, *overlay)
        expect("06 branch adds domain documents, does not apply new code selection",
               any(k.endswith("data-science-foundations.md") for k in extra["documents"])
               and "core/technical.md" not in extra["rules"])
    else:
        invoke(TEACHER, *overlay, reject="--include")
        expect("06 branch rejects changed code selection", not (work / "extended").exists())
    coded = invoke(TEACHER, "start", "fresh", *options, "--include", "code")
    expect("07 fresh start with identical override loads technical rules",
           "core/technical.md" in coded["rules"])
    override = ("branch", "new-goal", "--from-session", "student", "--goal", "仅需比较掩码")
    if legacy:
        changed = invoke(STUDENT, *override)
        expect("07b goal override in branch is ignored", changed["request"] == goal)
    else:
        invoke(STUDENT, *override, reject="--goal")
        expect("07b branch rejects changed goal", not (work / "new-goal").exists())
    a = dict(id="a", after=[], claims=["causal"], input="查询行号", transition="排除后续位置",
             result="因果注意力", check="下标", anchor="可见范围", premise="位置编号",
             derivation="键位置不超过行号", representation="矩阵", rebuild="逐行枚举")
    b = dict(a, id="b", anchor="代入结果")
    submit(STUDENT, "student", dict(steps=[a, b]), reject="孤立步骤")
    print("08 two independent endpoints rejected as a single unit")
    b["after"] = ["a"]
    submit(STUDENT, "student", dict(steps=[a, b]))
    submit(STUDENT, "student", "# 因果注意力\n代入结果见后。可见范围。", reject="定位次序")
    print("09 reversing checkpoint order is rejected")
    text = "# 因果注意力\n\n可见范围。" + fact + "\n\n代入结果为 键位置 0 至 2。参见[前置](absent.md)。"
    packet = submit(STUDENT, "student", text)
    expect("10 reviewer gets goal and checkpoints without plan or design",
           packet["phase"] == "review" and packet["request"] == goal
           and not {"plan", "design"}.intersection(packet))
    docs = {**packet["rules"], **packet["documents"]}
    # A deliberately inadequate response tests structural validation only.
    fake = dict.fromkeys("correctness standalone adaptation visual example".split(), "合成测试占位")
    fake.update(verdict="ready", issues=[], steps={
        step["id"]: dict(quote=step["anchor"], finding="合成测试占位", state="pass")
        for step in (a, b)}, evidence={
            k: dict(rule=docs[k].strip().splitlines()[0], quote=fact,
                    reason="所有规则故意复用同一段摘录", state="pass") for k in packet["checks"]})
    if not legacy:
        submit(STUDENT, "student", fake, actor="synthetic-reviewer", reject="成品审阅缺项")
        print("10a review without product evidence rejected")
        fake["product_review"] = {key: dict(quote=fact, finding="刻意复用一条结论", state="pass")
                                  for key in packet["product"]["criteria"]}
    submit(STUDENT, "student", fake, reject="预审与写作者必须分离")
    print("11 author cannot submit own review under same actor")
    end = submit(STUDENT, "student", fake, actor="synthetic-reviewer")
    invoke(STUDENT, "export", "student", "--out", "note.md")
    note = (work / "note.md").read_text(encoding="utf-8")
    expect("12 incomplete draft and dangling link can reach human with synthetic review",
           end["phase"] == "human" and note.strip() == text and not (work / "absent.md").exists())
    sys.path.insert(0, str(STUDENT.parent))
    try:
        from guide import Guide
        try:
            Guide(note)
        except ValueError as error:
            expect("13 legacy guide rejects ordinary unmarked export", "主线缺少定位" in str(error))
        else:
            raise RuntimeError("Recheck legacy guide compatibility")
    finally:
        sys.path.pop(0)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", action="store_true", help="Expect the old behavior on a pre-fix checkout")
    with tempfile.TemporaryDirectory() as tmp:
        probe(Path(tmp), parser.parse_args().legacy)
