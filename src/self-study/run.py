"""Run the student output path."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from core.workflow import cli
from core.modules import verified


PRODUCT = {
    "kind": "note",
    "instructions": {
        "design": (
            "按读者可独立复读的知识结构组织。每段保留 premise、derivation、representation、rebuild。"
            "概念稿分清共同前提、并列关系与适用边界，不强制串成连续设问或每节给例子。"
            "操作稿沿依赖保留输入、变换、可复算结果与检错条件。预设追问和提示另留给带学。"
        ),
        "draft": (
            "写一份可脱离对话使用的精炼知识笔记。标题命名概念或关系，段首给出主要判断。"
            "正文保留必要前提、推导、符号和边界。按需用例子或图表，操作稿写清中间值和核对方法。"
            "省去课堂串场、连续设问、阅读命令和底稿点评。不得把必要推理移到追问或答案中。"
        ),
        "revise": (
            "先定位理解断点及上下游依赖。把缺失条件或推理融入对应定义与论证，必要时重组局部。"
            "保留有效结论、术语和简练层次，同步受影响的公式、图表和检验。不追加对话记录。"
        ),
        "review": (
            "独立核对标题与段首能否还原层次，移去对话和外链后能否重建必要关系。"
            "概念稿可有并列结论，按理解需要核对算例。操作稿另复算转换并检验反例。"
            "product_review 对每项给出本稿连续可见原文 quote、具体判断 finding 和 state。"
            "符合用 pass，缺陷用 revise，列入 issues 并退回。不得据此推断读者掌握。"
        ),
    },
    "criteria": {
        "hierarchy": "标题与段首是否组织出知识层次，区分前提、机制、并列结论和适用范围。",
        "reasoning": "从声明的起点能否在正文中独立推导结论，涉及操作时能否按同一对象复算并检错。",
        "reread": "脱离带学、提示、答案与外链后能否检索和复读，术语、符号及必要依据是否自足。",
    },
}


def course_rules():
    return {k:verified(k) for k in ('self-study/learn/collection.md','self-study/learn/study-guide.md')}

if __name__ == '__main__':
    cli('student', HERE / 'learn/study-guide.md', course_rules=course_rules, product=PRODUCT)
