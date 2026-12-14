"""Reproduce the public student course handoff using only the bundled example."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ENTRY = HERE.parent / "self-study/run.py"


def require(value, message):
    if not value:
        raise RuntimeError(message)


def run(work):
    def invoke(*args, reject=False):
        result = subprocess.run([sys.executable, "-B", ENTRY, *args], cwd=work,
                                capture_output=True, text=True, timeout=20)
        if reject:
            require(result.returncode and "Traceback" not in result.stderr, "Expected validation failure")
            return
        result.check_returncode()
        return json.loads(result.stdout) if result.stdout else None

    def course(action, *args, **kw):
        return invoke("course", action, "plan", "--scope", "demo", *args, **kw)

    def unit(name, scope="demo", **kw):
        return invoke("start", name, "--course", "plan", "--scope", scope, "--unit", name, **kw)

    targets = ["手写多头注意力", "核对现代解码器", "追踪偏好训练",
               "区分架构与训练方法", "复核生成式问答实验"]
    target_args = [part for title in targets for part in ("--target", title)]
    request = course("start", "--goal", "大模型基础", *target_args,
                     "--raw", HERE / "course-source.md", "--raw", HERE / "course-goals.md")
    require(course("next") == request, "Cannot resume planning")
    source = HERE / "course-example.json"
    plan = json.loads(source.read_text(encoding="utf-8"))
    for field in ("checks", "routes"):
        bad = json.loads(source.read_text(encoding="utf-8"))
        if field == "checks":
            bad["checks"].pop()
        else:
            bad["routes"][1]["known"] = []
        (work / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
        course("submit", "--reply", "bad.json", reject=True)
        require(not (work / "plan/outline.json").exists(), "Invalid plan saved")

    status = course("submit", "--reply", source)
    require(status["phase"] == "planned", "Expected a plan")
    course("guide", "--out", "guide.md")
    require((work / "guide.md").read_bytes() == (HERE / "course-guide.md").read_bytes(),
            "Guide differs from the reviewed example")
    unit("transformer", scope="other", reject=True)
    require(not (work / "transformer").exists(), "Wrong scope created a unit")
    expected = ["foundations", "transformer", "modern", "alignment", "deepseek", "qa"]
    require(status["units"] == expected, "Unexpected units")
    require(plan["units"][0]["title"] == "大模型理论基础", "Unexpected introductory lecture")
    routes = {r["id"]: r["units"] for r in plan["routes"]}
    require(routes == {"learn": expected, "review": ["transformer", "qa", "modern", "alignment", "deepseek"]},
            "Recheck the routes in EXAMPLE.md")
    for i, unit_spec in enumerate(plan["units"]):
        name = unit_spec["id"]
        materials = ["S1"] if i == 0 else ["S1", "S2"]
        checks = [] if i == 0 else [f"R{i}"]
        packet = unit(name)
        entry = packet["unit"]
        require(entry["course"] == status["course"] and entry["id"] == name, "Wrong version")
        require(sorted(packet["materials"]) == materials, "Wrong sources")
        require([c["id"] for c in entry["checks"]] == checks, "Wrong assessment")
        require(entry["teaches"] == unit_spec["teaches"] and entry["uses"] == unit_spec["uses"],
                "Wrong knowledge handoff")
        if i:
            require(entry["checks"][0]["goal"] == targets[i - 1], "Wrong task goal")
    print(json.dumps(dict(units=len(expected), routes=len(plan["routes"]), targets=len(plan["checks"]))))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder))
