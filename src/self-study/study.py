"""把已核对的讲解排成单节 Markdown，或给指定段落补写。仅使用标准库。"""
import argparse
import json
from pathlib import Path
import re


ANCHOR = re.compile(r'<a id="([a-z][a-z0-9-]*)"></a>')
LINK = re.compile(r'\]\(#([^)]+)\)')
MARK = re.compile(r'<!-- study:(begin|end) ([a-z][a-z0-9-]*) -->')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def prose(value, label, *, single=False):
    require(isinstance(value, str) and value.strip(), f'{label} 缺少文字')
    require('<!-- study:' not in value and '<a ' not in value and '](#' not in value,
            f'{label} 请保留自动生成的导航和段落标记')
    if single:
        require(not any(c in value for c in '\r\n[]<>'), f'{label} 请用单行纯文字')
    return value.strip()


def field(obj, key, **opts):
    require(isinstance(obj, dict), f'{key} 所在的项应为对象')
    return prose(obj.get(key), key, **opts)


def block(key, body):
    return f'<!-- study:begin {key} -->\n\n{body}\n\n<!-- study:end {key} -->'


def heading(key, text):
    return f'<a id="{key}"></a>\n\n## {text}'


def origin(source, ref):
    require(isinstance(ref, dict), '缺少 source')
    start = ref.get('start')
    require(type(start) is int and start > 0, '原文起始行应从 1 开始')
    quote = ref.get('quote')
    require(isinstance(quote, str) and quote.strip(), '请提供能定位的原文')
    lines = quote.splitlines()
    end = start + len(lines) - 1
    require(source.splitlines()[start - 1:end] == lines, '原文与引用行不一致，请核对版本和行号')
    # 原文按字面显示，避免激活其中的图片、链接和 HTML。
    location = str(start) if start == end else f'{start}–{end}'
    literal = '\n'.join('    ' + line for line in lines)
    return f'**原文 · 所给片段第 {location} 行**\n\n{literal}'


def render(source, draft):
    title = field(draft, 'title', single=True)
    steps = draft.get('steps')
    require(isinstance(steps, list) and steps, '至少需要一个步骤')
    main = [f'# {title}', origin(source, draft.get('source')), field(draft, 'scope'),
            field(draft, 'goal'), '按默认深度展开。熟悉基础可以[直接读第一步](#s1)。',
            heading('basics', '先备知识（可跳过）'), block('basics', field(draft, 'basics'))]
    extras = []
    for i, step in enumerate(steps, 1):
        key = f's{i}'
        main.extend([heading(key, f'第 {i} 步　' + field(step, 'title', single=True)),
                     block(key, field(step, 'body'))])
        questions = step.get('questions', [])
        require(isinstance(questions, list), 'questions 应为列表')
        if not questions:
            continue
        menu = []
        for j, item in enumerate(questions, 1):
            qid = f'{key}-q{j}'
            label = field(item, 'question', single=True)
            menu.append(f'{j}. [{label}](#{qid})')
            extras.extend([heading(qid, f'第 {i} 步 · 追问 {j}　{label}'),
                           block(qid, field(item, 'answer')), f'[回到第 {i} 步](#{key})'])
        onward = f's{i+1}' if i < len(steps) else 'finish'
        main.extend(['**这一步想再看看哪里？**', '\n'.join(menu),
                     f'[跳过，继续读](#{onward}) · [从头讲一遍](#basics) · '
                     f'都不是？可以在对话中直接问，也可以说“第 {i} 步”加追问编号。'])
    require(extras, '请在关键步骤旁至少放一个追问和对应补讲')
    main.extend([heading('finish', '读到这里'), block('finish', field(draft, 'next')),
                 '正文到这里结束。下面是按需查阅的补讲。', '---'])
    return '\n\n'.join(main + extras) + '\n'


def check(note):
    # 仅检查本工具生成的 Markdown 约定，不替代阅读和独立复算。
    visible = '\n'.join(line for line in note.splitlines() if not line.startswith('    '))
    anchors = ANCHOR.findall(visible)
    require(len(set(anchors)) == len(anchors), '有重复锚点')
    require({'basics', 's1', 'finish'} <= set(anchors), '主线缺少定位')
    marks = [(op, key) for key in anchors for op in ('begin', 'end')]
    require(MARK.findall(visible) == marks, '段落标记与导航不一致')
    require(set(LINK.findall(visible)) <= set(anchors), '有链接找不到目标')
    parts = ANCHOR.split(visible)
    sections = dict(zip(parts[1::2], parts[2::2]))
    require('s1' in LINK.findall(parts[0]), '缺少跳过先备知识的链接')
    branches = [key for key in anchors if '-q' in key]
    require(branches, '没有可用追问')
    for key, content in sections.items():
        body, end, _ = content.partition(f'<!-- study:begin {key} -->')[2].partition(
            f'<!-- study:end {key} -->')
        require(end and body.strip(),
                f'{key} 标记错位或内容为空')
    for parent in dict.fromkeys(qid.split('-q')[0] for qid in branches):
        require(re.fullmatch(r's[1-9][0-9]*', parent) and parent in sections, '追问所属步骤无效')
        menu = LINK.findall(sections[parent])
        questions = [q for q in branches if q.startswith(parent + '-q')]
        for j, qid in enumerate(questions, 1):
            require(qid == f'{parent}-q{j}' and menu.count(qid) == 1
                    and parent in LINK.findall(sections[qid]), f'{qid} 缺少追问或返回链接')
            label = re.search(rf'^{j}\. \[([^\]]+)\]\(#{qid}\)$', sections[parent], re.M)
            require(label and f'## 第 {parent[1:]} 步 · 追问 {j}　{label[1]}' in sections[qid],
                    f'{qid} 追问编号、题目和补讲标题不一致')
        after = 's' + str(int(parent[1:]) + 1)
        require((after if after in sections else 'finish') in menu and 'basics' in menu,
                f'{parent} 缺少跳过或从头读链接')
    return len(branches)


def revise(note, key, extra, old=None):
    check(note)
    text = prose(extra, '补写内容')
    begin, end = (f'<!-- study:{op} {key} -->' for op in ('begin', 'end'))
    require(note.count(begin) == note.count(end) == 1, '修订位置不存在或不唯一')
    left, _, rest = note.partition(begin)
    body, _, right = rest.partition(end)
    newline = '\r\n' if '\r\n' in body else '\n'
    text = text.replace('\r\n', '\n').replace('\n', newline)
    if old is None:
        separator = '' if body.endswith(2 * newline) else 2 * newline
        body += separator + text + 2 * newline
    else:
        old = old.strip().replace('\r\n', '\n').replace('\n', newline)
        require(old and body.count(old) == 1, '旧文在指定段内没有唯一匹配，请核对原句')
        body = body.replace(old, text, 1)
    return left + begin + body + end + right


def read(path):
    return path.read_bytes().decode('utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    build = commands.add_parser('build', help='原文与讲解稿生成新教材')
    build.add_argument('source', type=Path)
    build.add_argument('draft', type=Path)
    patch = commands.add_parser('revise', help='只给指定段落补写，另存新文件')
    patch.add_argument('note', type=Path)
    patch.add_argument('key', help='例如 s2 或 s2-q2')
    patch.add_argument('extra', type=Path)
    patch.add_argument('--old', type=Path, help='提供旧句文件时只替换该句')
    for sub in (build, patch):
        sub.add_argument('output', type=Path)
    commands.add_parser('check', help='检查定位与往返链接').add_argument('note', type=Path)
    args = parser.parse_args()
    try:
        if args.action == 'build':
            note = render(read(args.source), json.loads(read(args.draft)))
        elif args.action == 'revise':
            note = revise(read(args.note), args.key, read(args.extra),
                          read(args.old) if args.old else None)
        else:
            note = read(args.note)
        count = check(note)
        if args.action != 'check':
            with args.output.open('xb') as output:
                output.write(note.encode('utf-8'))
        print(f'导航检查通过，共 {count} 个追问。')
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
