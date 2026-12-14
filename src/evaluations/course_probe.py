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

    request = course("start", "--goal", "能从分段记录选择计算方法并说明条件",
                     "--target", "核对时间权重", "--target", "辨别等时与等距",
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
    unit("derive", scope="other", reject=True)
    require(not (work / "derive").exists(), "Wrong scope created a unit")
    expected = {"principles": (["S1"], []), "derive": (["S1", "S2"], ["R1"]),
                "compare": (["S1", "S2"], ["R2"])}
    require(status["units"] == list(expected), "Unexpected units")
    for name, (materials, checks) in expected.items():
        packet = unit(name)
        entry = packet["unit"]
        require(entry["course"] == status["course"] and entry["id"] == name, "Wrong version")
        require(sorted(packet["materials"]) == materials, "Wrong sources")
        require([c["id"] for c in entry["checks"]] == checks, "Wrong assessment")
    print(json.dumps(dict(units=len(expected), routes=len(plan["routes"]), targets=len(plan["checks"]))))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder))
