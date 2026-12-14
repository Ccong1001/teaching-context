"""Source and step integrity for single-unit production. No semantic scoring."""
import re
from .modules import require

CONCEPT_SPEC = """只输出 JSON。sections 数组按读者使用顺序给出各知识关系，每项有唯一 id、after 前提段 id 数组（并列时可为空）、claims 教授的主张 id 数组、anchor 正文唯一定位、relation 一般关系、boundary 适用条件与例外、check 可检验的判断。允许并列结论，技术推导在对应关系内部展开。"""
CONCEPT_END = {
    'student':'每项另有 premise 先修、derivation 推导与论证、representation 表达依据、rebuild 独立还原方法。以知识关系组织正文。',
    'teacher':'每项另有 visible 课堂可见依据、action 主讲安排、expectedAnswer 预期解释与依据、repair 误解及补救。区分口述和备查。'
}

def policy(structure,terms):
    require(structure in ('concepts','steps'),'未知知识组织方式')
    require(isinstance(terms,list) and all(isinstance(t,str) and t.strip()==t and t and t.isprintable()
            for t in terms) and len(set(terms))==len(terms),'术语须为无重复的单行原词')
    return dict(structure=structure,terms=terms)

def contains(text,term):
    return re.search(r'(?<![A-Za-z0-9_])'+re.escape(term)+r'(?![A-Za-z0-9_])',text) is not None

def terms_in(text,terms):
    for term in terms:
        require(contains(text,term),'正文缺少约定术语 '+term)

def review_terms(result,packet):
    terms=packet.get('terms',[])
    if not terms:
        return
    checks=result.get('terminology')
    require(isinstance(checks,dict) and checks.keys()==set(terms),'术语复核缺项')
    for term,row in checks.items():
        fields(row,'quote finding state')
        require(contains(row['quote'],term) and row['quote'] in packet['draft'].partition('\n')[2],
                '术语未在正文对应位置核实 '+term)
        require(row['state']=='pass' or (row['state']=='revise' and result.get('issues')),'术语缺陷须退回')


CLAIM_SPEC = """
另给 claims 数组，每项 id、statement、condition、decision（依据与取舍）、use（teach、defer、unresolved）、refs。refs 是非空数组，每项 source 为材料代号，quote 为对应连续原文。所有材料都要有去向，转载或冲突放在同一判断中核对。"""
PLAN_SPEC = CLAIM_SPEC + """给 example 对象，含 input、conventions、expected、contrast，写清同一例子的起点、符号、结果和检错对照。分支沿用。"""
STEP_SPEC = """只输出 JSON 对象，steps 是按教学顺序的非空数组。每项 id 为唯一字符串，after 为前序步骤 id 数组（起点用空数组），claims 为本步采用的 teach 主张 id 数组，anchor 是将出现在正文里的自然短语。每项另写非空字符串 input、transition、result、check，明确起点、转换依据、留下的结果和检错方式。最后一步须能沿 after 回溯到全部步骤。沿用共用例子的对象和约定。"""
END_SPEC = {
    'teacher': '每步另写 visible（学生此刻可见的题目、原件定位或待展示的实际内容，无原件不可虚构页号）、action（谁做什么、看到什么停）、expectedAnswer（预期解释与依据）、repair（合理误答、最短纠正动作和纠正后应看到的值）。主讲与备查分开，口述须衔接上一项可见证据。不要把预期作答写成学生已答。',
    'student': '每步另写 premise（此处可用的已有知识与应补的前提）、derivation（从对象到结果之间不可省略的关系）、representation（推导、示例或图与实现怎样对齐）、rebuild（拿走外链、对话和提示后如何独立复现）。不要把操作清单、评语或底稿标签写进正文。'
}
REVIEW_SPEC = """ 另给 steps 对象，以 checkpoints 中的每个 id 为键，逐项写 quote（从对应短语开始到下一短语之前的正文摘录）、finding（从本段独立复现的结果、依据和任何缺口）、state（pass 或 revise）。缺口写进 issues。"""
END_KEYS = dict(teacher='visible action expectedAnswer repair', student='premise derivation representation rebuild')

def fields(row,names):
    require(isinstance(row,dict),'需提交结构化记录')
    for name in names.split():
        v=row.get(name)
        require(isinstance(v,str) and v.strip(' 。…\t\n') not in ('','略','待补','TODO'),'缺少具体内容 '+name)

def records(obj):
    require(isinstance(obj,list) and obj,'缺少判断或设计步骤')
    seen=set()
    for row in obj:
        fields(row,'id')
        require(row['id'] not in seen,'编号重复')
        seen.add(row['id'])
        yield row

def validate_plan(plan,materials,structure='steps'):
    if structure=='concepts':
        fields(plan,'scope relations boundaries')
    else:
        fields(plan.get('example'),'input conventions expected contrast')
    covered=set()
    for item in records(plan.get('claims')):
        fields(item,'statement condition decision use')
        require(item['use'] in ('teach','defer','unresolved'),'未知取舍')
        refs=item.get('refs')
        require(isinstance(refs,list) and refs,'主张缺依据')
        for ref in refs:
            fields(ref,'source quote')
            key=ref['source']
            require(key in materials and ref['quote'] in materials[key]['text'],'依据无法在指定材料定位')
            covered.add(key)
    require(covered==set(materials),'有材料未纳入取舍')
    require(any(c['use']=='teach' for c in plan['claims']),'没有可讲的主张')

def ids(row,key):
    values=row.get(key)
    require(isinstance(values,list) and all(isinstance(x,str) for x in values)
            and len(set(values))==len(values),'需不重复的编号数组 '+key)
    return set(values)

def validate_steps(design,plan,mode,structure='steps'):
    require(isinstance(design,dict),'缺少分端设计')
    teach={c['id'] for c in plan['claims'] if c['use']=='teach'}
    covered=set()
    ancestors={}
    anchors=set()
    concepts=structure=='concepts'
    key='sections' if concepts else 'steps'
    require(('steps' if concepts else 'sections') not in design,'请使用本讲指定的底稿结构')
    for step in records(design.get(key)):
        fields(step,'anchor check '+('relation boundary ' if concepts else 'input transition result ')+END_KEYS[mode])
        anchor=step['anchor']
        require(anchor.strip()==anchor and anchor not in anchors and '\n' not in anchor,'正文定位短语无效或重复')
        anchors.add(anchor)
        previous=ids(step,'after')
        require(previous<=ancestors.keys(),'步骤依赖不存在或顺序相反')
        ancestors[step['id']]=previous.union(*(ancestors[x] for x in previous))
        claims=ids(step,'claims')
        require(claims and claims<=teach,'不能依赖未决、延后或未知主张')
        covered.update(claims)
    require(covered==teach,'有必要判断未进入教学步骤')
    if concepts:
        return
    require(len(ancestors[step['id']])==len(ancestors)-1,'存在未进入最终目标的孤立步骤')

def checkpoints(design):
    return [{'id':s['id'],'anchor':s['anchor']} for s in design.get('sections',design.get('steps'))]

def segments(text,points):
    body=text.partition('\n')[2]
    offsets=[]
    for point in points:
        key=point['anchor']
        require(body.count(key)==1,'请在正文唯一定位 '+key)
        start=body.index(key)
        require(not offsets or start>=offsets[-1]+len(points[len(offsets)-1]['anchor']),'定位次序不符或重叠')
        offsets.append(start)
    return {p['id']:body[i:j] for p,i,j in zip(points,offsets,offsets[1:]+[len(body)])}

def validate_replay(result,packet):
    sections=segments(packet['draft'],packet['checkpoints'])
    review_terms(result,packet)
    rows=result.get('sections' if packet.get('structure')=='concepts' else 'steps')
    require(isinstance(rows,dict) and rows.keys()==sections.keys(),'逐步复核缺项')
    for key,body in sections.items():
        row=rows[key]
        fields(row,'quote finding state')
        require(row['quote'] in body,'摘录不在对应步骤 '+key)
        require(row['state'] in ('pass','revise') and
                (row['state']=='pass' or result.get('issues')),'步骤缺陷须退回')


def validate_product(product, mode):
    """Validate the protocol-4 endpoint contract without changing its contents."""
    require(mode in ('student', 'teacher'), '未知成品端')
    kind = 'note' if mode == 'student' else 'lesson'
    criteria = ({'hierarchy', 'reasoning', 'reread'} if kind == 'note' else
                {'presentation', 'facilitation', 'remediation'})
    require(isinstance(product, dict) and set(product) == {'kind', 'instructions', 'criteria'},
            '成品约定字段不符')
    require(product['kind'] == kind, '成品类型与交付端不符')
    for name, keys in (('instructions', {'design', 'draft', 'revise', 'review'}),
                       ('criteria', criteria)):
        values = product[name]
        require(isinstance(values, dict) and set(values) == keys, '成品约定缺项或多项 '+name)
        require(all(isinstance(v, str) and v.strip() for v in values.values()),
                '成品约定须为非空文本 '+name)


def validate_product_review(result, packet):
    """Check only product-specific rows; common review fields belong to workflow."""
    require(isinstance(packet, dict) and isinstance(packet.get('product'), dict),
            '缺少成品约定')
    product = packet['product']
    mode = 'student' if product.get('kind') == 'note' else 'teacher'
    validate_product(product, packet.get('mode', mode))
    draft = packet.get('draft')
    require(isinstance(draft, str) and draft.strip(), '缺少成品正文')
    require(isinstance(result, dict), '成品审阅须为对象')
    rows = result.get('product_review')
    require(isinstance(rows, dict) and rows.keys() == product['criteria'].keys(),
            '成品审阅缺项或混入其他端项目')
    # Check contiguous spans. Removing a comment must not manufacture a quote.
    spans = re.split(r'<!--.*?(?:-->|\Z)', draft, flags=re.S)
    for name, row in rows.items():
        require(isinstance(row, dict) and set(row) == {'quote', 'finding', 'state'},
                '成品审阅字段不符 '+name)
        require(all(isinstance(v, str) and v.strip() for v in row.values()),
                '成品审阅字段须为非空文本 '+name)
        require(any(row['quote'] in span for span in spans), '成品摘录不在可见正文 '+name)
        require(row['state'] in ('pass', 'revise'), '未知成品审阅状态 '+name)
        if row['state'] == 'revise':
            issues = result.get('issues')
            require(isinstance(issues, list) and issues and
                    all(isinstance(i, str) and i.strip() for i in issues) and
                    result.get('verdict') == 'revise', '成品缺陷须列出问题并退回 '+name)
