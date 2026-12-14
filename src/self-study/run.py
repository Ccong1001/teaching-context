"""Run the student output path."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from core.workflow import cli
from core.modules import verified

def course_rules():
    return {k:verified(k) for k in ('self-study/learn/collection.md','self-study/learn/study-guide.md')}

if __name__ == '__main__':
    cli('student', HERE / 'learn/study-guide.md',course_rules=course_rules)
