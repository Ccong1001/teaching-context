"""Run the student output path."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from core.workflow import cli

if __name__ == '__main__':
    cli('student', HERE / 'learn/study-guide.md')
