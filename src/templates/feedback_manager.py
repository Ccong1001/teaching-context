"""教师反馈的分级记录。语义判断由 Agent 完成，脚本执行状态和范围约束。"""
import argparse
import json
import os
import tempfile
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

STORE = Path(__file__).resolve().parent / "feedback" / "experience.json"
TOPICS = "学情 教学 适配 讲稿 代码 双语 查阅 同步 作答".split()


def load():
    data = json.loads(STORE.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(r, dict) and
            r.get("status") in ("生效", "提案", "撤回") and r.get("topic") in TOPICS
            and all(isinstance(r.get(k), str) and r[k].strip() for k in
                    ("id", "key", "rule", "test", "level")) for r in data):
        raise ValueError("经验库格式异常，请先核对原文件")
    return data


def active(keys, layers=("general",)):
    return [r for r in load() if r["status"] == "生效" and r["topic"] in keys and r.get("layer","general") in layers]


def norm(text):
    return "".join(unicodedata.normalize("NFKC", text).split()).casefold().rstrip("。.")


def save(data):
    with tempfile.NamedTemporaryFile("w", dir=STORE.parent, delete=False, encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(f.name, STORE)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["查看", "记录", "确认", "撤回"])
    p.add_argument("--level", choices=["本次", "个人", "课程", "候选", "明确", "冲突", "重大"])
    p.add_argument("--layer", choices=["general","data-science","data-science-foundations"],default="general")
    p.add_argument("--topic", choices=TOPICS)
    for field in ("key", "rule", "test", "id"):
        p.add_argument("--" + field, default="")
    p.add_argument("--write", action="store_true", help="实际写入，默认只预览")
    a = p.parse_args()
    if a.action == "记录" and a.level in ("本次", "个人", "课程"):
        print("不进入通用经验库")
        return
    if a.write and a.action != "查看":
        import fcntl
        lock = open(__file__, "rb")
        fcntl.flock(lock, fcntl.LOCK_EX)
    data = load()
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if a.action == "查看":
        print(json.dumps([r for r in data if not a.topic or r["topic"] == a.topic],
                         ensure_ascii=False, indent=2))
        return
    if a.action in ("确认", "撤回"):
        item = next((r for r in data if r["id"] == a.id and r["status"] != "撤回"), None)
        if not item:
            p.error("没有对应的有效编号")
        if a.action == "撤回":
            item.update(status="撤回", withdrawn=now)
        else:
            if item["status"] != "提案" or a.level != "明确":
                p.error("仅可在教师明确确认后启用提案")
            if any(r["status"] == "生效" and r["topic"] == item["topic"]
                   and norm(r["key"]) == norm(item["key"]) for r in data):
                p.error("同一问题存在生效规则，先由教师决定是否替换")
            item.update(status="生效", confirmed=now)
    else:
        if not a.level or not a.topic or not all(v.strip() and len(v.splitlines()) == 1
                                                for v in (a.key, a.rule, a.test)):
            p.error("需提供分级、主题、单行问题标识、规则和验收动作")
        related = [r for r in data if r["topic"] == a.topic and r["status"] != "撤回"]
        duplicate = next((r for r in related if r.get("layer","general")==a.layer and norm(r["rule"]) == norm(a.rule)), None)
        if duplicate:
            print("已存在，未重复写入", duplicate["id"], duplicate["status"])
            return
        conflict = any(norm(r["key"]) == norm(a.key) for r in related)
        status = "生效" if a.level == "明确" and not conflict else "提案"
        item = dict(id=f"F{len(data)+1:04}", time=now, layer=a.layer, topic=a.topic, key=a.key,
                    rule=a.rule, test=a.test, level=a.level, status=status, overlap=conflict)
        data.append(item)
    if a.write:
        save(data)
    print("已记录" if a.write else "预览", json.dumps(item, ensure_ascii=False))


if __name__ == "__main__":
    main()
