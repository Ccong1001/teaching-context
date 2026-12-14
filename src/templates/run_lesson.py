"""Bind the applicable original teaching files to the shared workflow."""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from core.workflow import cli
from core.modules import require, read
from teaching_entry import RULES, LAYERS, SKILLS
from feedback_manager import active

def teacher_rules(data,layer,extra):
    keys=['学情','教学','讲稿']
    if data['code']:
        keys.append('代码')
    if data['multi']:
        keys.append('合读')
    for k in extra:
        require(k in ('适配','双语','查阅','作答','同步'),'未知教师专项 '+k)
        if k not in keys:
            keys.append(k)
    layers=LAYERS[:LAYERS.index(layer)+1]
    paths=[SKILLS/n/'SKILL.md' for n in ('teaching-design','teacher-script')]
    paths.extend(RULES[k] for k in keys)
    paths.extend(SKILLS/'teaching-design/references'/(n+'.md') for n in layers[1:])
    docs=load_documents(paths)
    for row in active(keys,layers):
        key='feedback/'+row['id']
        require(key not in docs,'重复的生效反馈')
        docs[key]=row['rule']+'\n验收动作\n'+row['test']
    return docs

def load_documents(paths):
    pins=json.loads(read(HERE/'lesson-constraints.json'))
    docs={}
    for path in paths:
        name=path.relative_to(HERE.parent).as_posix()
        require(path.resolve()==path,'不接受重定向 '+name)
        body=read(path)
        require(body.strip() and hashlib.sha256(body.encode()).hexdigest()==pins.get(name),
                '教师规范与已核版本不符，先复核并同步 '+name)
        docs[name]=body
    return docs

def course_rules():
    docs=load_documents([SKILLS/n/'SKILL.md' for n in ('course-analysis','lesson-planning')]+
                        [RULES['学情'],RULES['作答'],HERE/'writing-and-layout.md',HERE/'teaching-sop.md'])
    # Only the authorized preparation stage belongs in the planning packet.
    src=docs.pop('templates/teaching-sop.md')
    require(src.count('## Gate 3')==src.count('## Gate 4')==1,'需复核备课流程分界')
    docs['templates/teaching-sop.md#gate-3']=src[src.index('## Gate 3'):src.index('## Gate 4')].strip()
    return docs

if __name__ == '__main__':
    cli('teacher', RULES['讲稿'],teacher_rules,course_rules)
