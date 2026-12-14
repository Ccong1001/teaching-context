"""Bind the applicable original teaching files to the shared workflow."""
import hashlib
import json
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from core.workflow import cli
from core.modules import require, read
if __package__:
    from .teaching_entry import RULES, LAYERS, SKILLS
    from .feedback_manager import active
else:
    from teaching_entry import RULES, LAYERS, SKILLS
    from feedback_manager import active


PRODUCT = {
    'kind': 'lesson',
    'instructions': {
        'design': (
            '沿共用分析组织课堂，完整遵循本阶段所选规范原文。教师 Note 留下关系、条件、推导和判断依据，'
            'Slides 或板书只展示学生此刻需要看的对象，教师备查留给预期作答、核对依据和补救。'
            '逐段用 visible 定位真实画面或待展示内容，action 写主讲如何接上前一步、谁操作到何处停，'
            'expectedAnswer 写可观察的解释或结果及依据，repair 写误读、最短纠正动作与改后证据。'
            '可直接讲明概念关系，按困难选用引入例或提问，不要求每个概念都设问或举例。'
            '连续操作保留输入、转换、中间结果与检错对照。按本讲目标安排撤提示后的独立检查。'
        ),
        'draft': (
            '把底稿写成可直接口述的连贯讲稿。沿学生眼前可定位的画面、题面或板书讲清对象、理由和判断，'
            '省去备查、可选引入例和设问后仍能重建主线。课堂动作与主讲分开，提问处给出停顿、预期作答、依据和承接。'
            '教师备查单列具体误答、补救话术与修正后的可见结果。独练换条件或输入，撤去提示后先收首答再讲评，'
            '答案及提示不得提前进入展示、口述或学生用件。按委托范围交付，不虚构页号、文件或已观察到的学情。'
        ),
        'revise': (
            '按退回位置修正最早断点，保留正确内容和未授权修改的原件。沿教师 Note、Slides 或板书、'
            '口述、练习、备查和答案检查同一条件、数值与位置，分开演示与撤提示独练。'
            '修订后从上一处可见证据讲到下一步，并用合理误答复查补救。未提供的配套仅说明待核范围。'
            '概念缺关系就补关系，不用增加固定问答或案例代替解释。'
        ),
        'review': (
            '独立按授课顺序核对。先遮住备查、答案和可选引入，只凭当时可见材料与主讲重建，再模拟误答，'
            '检查教师能否定位补救并撤提示另验。概念可直述，不因缺少固定设问或例子退回，操作需核实例与对照。'
            '按 product.criteria 逐项提交 product_review，每项 quote 摘录本版可见正文，finding 写位置、'
            '复查动作、结果和范围，state 用 pass 或 revise。缺陷定位到应补处并列入 issues。'
            '未见实物不宣称配套已验，必要材料缺失影响讲授时退回。区分材料、模拟和实际独立表现。'
        ),
    },
    'criteria': {
        'presentation': '教师 Note 的依据怎样落到 Slides、板书或题面？核对学生当时可见的对象、条件和口述指向，必要推理不能只在备查中。',
        'facilitation': '沿主讲从已有证据讲到下一项判断。按需核对引导、可选引入例、操作停止条件，以及提问后的预期作答、理由和承接。',
        'remediation': '用具体误答复查最短补救与改后证据。检查独练能撤去提示，首答前不泄露答案，提示后修正与独立表现分开。',
    },
}


def _classroom_text(value):
    """仅核对从成品取得的文字。保留数值、大小写、标点和数学运算符。"""
    require(isinstance(value, str) and '<!--' not in value, '需要不含隐藏注释的成品文本')
    text = ''.join(c for c in unicodedata.normalize('NFKC', value)
                   if not c.isspace() and unicodedata.category(c) != 'Cf')
    require(text, '成品文本或定位词为空')
    return text


def check_classroom(note, slides, spoken, cues, *, private='', embargoes=(), handout=''):
    """可选的纯文本核对。每页一个共同定位词，禁提前出现的原句按收答页指定。"""
    require(all(isinstance(x, (list, tuple)) for x in (slides, spoken, cues, embargoes)),
            '请按课堂顺序提供各页文本与检查项')
    require(len(slides) == len(spoken) == len(cues) > 0, '展示、主讲和定位页数不符')
    require(isinstance(private, str) and isinstance(handout, str), '备查和学生用件须为文字')
    require(embargoes or not (private or handout), '已提供备查或学生用件，请指定收答页与禁提前出现的原句')
    source = _classroom_text(note)
    pages = [(_classroom_text(screen), _classroom_text(speech))
             for screen, speech in zip(slides, spoken)]
    for number, (pair, raw_cue) in enumerate(zip(pages, cues), 1):
        cue = _classroom_text(raw_cue)
        require(cue in source, f'第 {number} 页定位词在教师 Note 中缺失')
        for surface, content in zip(('展示', '口述'), pair):
            require(cue in content, f'第 {number} 页{surface}与定位词不符')
    if embargoes:
        reference = _classroom_text(private)
        distributed = _classroom_text(handout) if handout else ''
        for entry in embargoes:
            require(isinstance(entry, (list, tuple)) and len(entry) == 2, '需要收答页和备查原句')
            stop, raw_phrase = entry
            require(type(stop) is int and 1 <= stop <= len(pages), '收答页超出范围')
            phrase = _classroom_text(raw_phrase)
            require(phrase in reference, '指定提示或答案在教师备查中缺失')
            require(phrase not in distributed, '收答前发放的学生用件泄露指定内容')
            for number, pair in enumerate(pages[:stop], 1):
                for surface, content in zip(('展示', '口述'), pair):
                    require(phrase not in content, f'第 {number} 页{surface}在收答前泄露指定内容')
    return {'pages': len(pages), 'embargoes': len(embargoes)}

def teacher_rules(data,layer,extra):
    keys=['学情','教学','讲稿']
    bundle='成套' in extra
    if data['code']:
        keys.append('代码')
    if data['multi']:
        keys.append('合读')
    for k in (list(extra)+(['同步','作答'] if bundle or '同步' in extra else [])):
        if k == '成套':
            continue
        require(k in ('适配','双语','查阅','作答','同步'),'未知教师专项 '+k)
        if k not in keys:
            keys.append(k)
    layers=LAYERS[:LAYERS.index(layer)+1]
    paths=[SKILLS/n/'SKILL.md' for n in ('teaching-design','teacher-script')]
    if '同步' in keys:
        paths.append(SKILLS/'delivery-review/SKILL.md')
    paths.extend(RULES[k] for k in keys)
    paths.extend(SKILLS/'teaching-design/references'/(n+'.md') for n in layers[1:])
    docs=load_documents(paths)
    if bundle:
        docs.update(preparation_gate())
        docs['templates/run_lesson.py#chain']=(
            '按委托选课型、允许资源和可用课时。学习指导形成 Note 或步骤稿后先确认足以支撑讲授，'
            '运行 chain confirm 再提炼 Slides 和讲稿。两次 chain 均传 --session 本次运行目录，已绑定时沿用 --scope。成套交验用 chain check 实查课件、逐页备注与讲稿、'
            '适用独练和答案。单篇预审和导出不代表成套通过。')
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

def preparation_gate():
    # Only the authorized preparation stage belongs in the planning packet.
    src=load_documents([HERE/'teaching-sop.md'])['templates/teaching-sop.md']
    require(src.count('## Gate 3')==src.count('## Gate 4')==1,'需复核备课流程分界')
    return {'templates/teaching-sop.md#gate-3':src[src.index('## Gate 3'):src.index('## Gate 4')].strip()}

def course_rules():
    docs=load_documents([SKILLS/n/'SKILL.md' for n in
                         ('student-diagnosis','student-profile','course-analysis','lesson-planning')]+
                        [RULES['学情'],RULES['作答'],HERE/'writing-and-layout.md'])
    return {**docs,**preparation_gate()}

if __name__ == '__main__':
    if sys.argv[1:2] == ['chain']:
        from templates.lesson_chain import main
        main(sys.argv[2:], teacher_rules, check_classroom)
    else:
        cli('teacher', RULES['讲稿'],teacher_rules,course_rules,product=PRODUCT)
