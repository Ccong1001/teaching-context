"""Shared decisions and input selection. Endpoints supply their own output contract."""
import hashlib
import json
import re
from pathlib import Path

BASE=Path(__file__).resolve().parent
CORE='core/learning.md'
REVIEW='review'

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def read(path):
    return Path(path).read_text(encoding='utf-8')

def verified(name):
    path=BASE.parent/name
    pins=json.loads(read(BASE/'rule-hashes.json'))
    require(path.resolve()==path,'规范路径异常 '+name)
    body=read(path)
    require(body.strip() and hashlib.sha256(body.encode()).hexdigest()==pins.get(name),
            '规范缺失或与已核版本不同 '+name)
    return body

def load_rules(code,multi):
    sections=verified('core/capabilities.md').strip().split('## ')[1:]
    rules={CORE:verified('core/learning.md').strip()}
    for section in sections:
        name,text=section.strip().split('\n',1)
        require(name not in rules and text.strip(),'重复或空白能力 '+name)
        rules[name]=text.strip()
    require(set(rules)=={CORE,'diagnosis','profile','design','visual','code','merge',REVIEW},'能力集不完整')
    if not code:
        del rules['code']
    if not multi:
        del rules['merge']
    rules['core/design.md']=verified('core/design.md')
    shared=json.loads(verified('core/constraints.json'))
    expected={'foundation','dependencies','learner','source-analysis','source-teaching','source-recheck','code-input','code-trace','language','assessment'}
    require(set(shared)==expected and all(isinstance(v,str) and v.strip() for v in shared.values()),'共用规范缺失')
    for key,body in shared.items():
        if (key.startswith('source-') and not multi) or (key.startswith('code-') and not code):
            continue
        rules['core/'+key]=body
    if code:
        rules['core/technical.md']=verified('core/technical.md')
        require(rules['core/technical.md'].strip(),'缺少技术讲解规则')
    return rules

def prepare(goal,raw,excerpts,cells,options):
    docs={}
    def add(kind,text,label):
        require(text.strip(),'空材料')
        docs['S'+str(len(docs)+1)]=dict(kind=kind,name=label,text=text)
    for kind,files in [('original',raw),('excerpt',excerpts)]:
        for f in files:
            require(Path(f).suffix.lower() in {'.txt','.md','.py','.csv','.json'},'请指定文本文件或 Notebook 单元')
            add(kind,read(f),Path(f).name)
    for arg in cells:
        f,sep,index=arg.rpartition(':')
        require(sep and index.isdigit() and f.endswith('.ipynb'),'单元用 文件.ipynb:零基编号')
        cell=json.loads(read(f))['cells'][int(index)]
        add('notebook-'+cell['cell_type'],''.join(cell['source']),Path(f).name+'#'+index)
    require(goal.strip() and docs,'缺少学习任务或材料')
    return prepare_selected(goal,docs,options)

def prepare_selected(goal,docs,options):
    corpus=goal+'\n'+'\n'.join(d['text'] for d in docs.values())
    code='code' in options or any(d['kind']=='notebook-code' or d['name'].endswith('.py') for d in docs.values()) or bool(re.search(r'代码|编程|手写实现|\b(def |forward|python|torch\.)',corpus,re.I))
    multi=len(docs)>1 or 'merge' in options
    return dict(goal=goal,sources=docs,rules=load_rules(code,multi),code=code,multi=multi)

