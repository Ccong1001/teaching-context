"""单轮阅读与练习。对象只存在于本次进程，开放问题交由对话助手。"""
import argparse
from pathlib import Path
import json
import re
import study


def sections(note):
    study.check(note)
    content = re.sub(r'^    .*$', '', note.replace('\r\n', '\n'), flags=re.M)
    parts = study.ANCHOR.split(content)
    return {key: body for key, body in zip(parts[1::2], parts[2::2])}


def heading(section):
    return re.search(r'^## (.+)$', section, re.M)[1]


def body(section, key):
    text = section.split(f'<!-- study:begin {key} -->')[1].split('<!-- study:end')[0]
    return re.sub(r'<!-- (?:claim|source) [^>]+-->\n?', '', text).strip()


class Guide:
    def __init__(self, note, practice=None, start='basics'):
        self.note = note
        self.pages = sections(note)
        self.path = [k for k in self.pages if '-q' not in k]
        study.require(start in self.path, '请指定有效起点')
        self.at = start
        self.practice = practice or {}
        self.active = None
        self.answers = []
        self.exposed = []
        self.pending = []
        self.next = '核对目标，按需跳过基础'

    def options(self):
        return {k.split('-q')[1]: k for k in self.pages if k.startswith(self.at + '-q')}

    def menu(self):
        lines = [f'{i}. {heading(self.pages[k]).split("　", 1)[-1]}' for i, k in self.options().items()]
        return '\n'.join(lines + ['可直接问、跳过、回退、从头讲或暂停。'])

    def show(self):
        section = self.pages[self.at]
        parts = [heading(section), body(section, self.at), self.menu(), self.next]
        if self.at == 'basics':
            parts.insert(0, '本节目标　' + self.note.splitlines()[0].lstrip('# '))
        return '\n\n'.join(parts)

    def move(self, dest):
        study.require(dest in self.path, '没有这一节，请按笔记步号选择')
        self.at = dest
        i = self.path.index(dest)
        self.next = ('建议接着读' + heading(self.pages[self.path[i+1]])
                     if i + 1 < len(self.path) else '可结束阅读，也可以自愿检验。')
        return self.show()

    def help(self, question):
        # 未命中时保留问题，交对话助手按当前一步直接回答。
        for number, key in self.options().items():
            label = heading(self.pages[key]).split('　', 1)[-1]
            if question in (number, label, label.rstrip('？')):
                self.next = '回到' + heading(self.pages[self.at])
                return body(self.pages[key], key) + '\n\n' + self.next
        if question not in self.pending:
            self.pending.append(question)
        self.next = '先回应疑问，再回到' + heading(self.pages[self.at])
        return f'请陪读助手在 {self.at} 直接讲解「{question}」，沿用原例。'

    def turn(self, message):
        msg = message.strip()
        if msg == '暂停':
            return '暂停在' + heading(self.pages[self.at]) + '。本轮默认不保存。'
        if self.active:
            return self.exercise(msg)
        if msg == '自己读':
            return '按步号自行阅读，有疑问时再回来。'
        if msg in ('带我学', '继续这里'):
            return self.move(self.at)
        if msg in ('这里不懂', '只补这里'):
            return heading(self.pages[self.at]) + '\n' + self.menu()
        if msg == '都不是':
            return '请直接说你的疑问，或贴出卡住的那一句。'
        if msg in ('从头讲', '从头讲一遍'):
            return self.move('basics')
        if msg in ('跳过', '继续', '回退'):
            index = self.path.index(self.at) + (-1 if msg == '回退' else 1)
            return self.move(self.path[max(0, min(index, len(self.path)-1))])
        if msg in self.path:
            return self.move(msg)
        if msg.startswith('检验我'):
            kind = msg[3:].strip() or '理解'
            study.require(kind in self.practice, '请先提供相应练习，类型为理解、同类或迁移')
            question = self.practice[kind][0]
            if question in self.exposed or any(a['question'] == question for a in self.answers):
                return '这道题已经看过提示或答过，请换一道新题再独立试。'
            self.active = {'kind': kind, 'hints': 0, 'question': self.practice[kind][0]}
            return self.active['question']
        if msg.startswith('作答') or msg == '提示':
            return '当前没有练习。若想自测，请说“检验我”。'
        if msg.isdigit() and msg not in self.options():
            return self.menu()
        return self.help(msg)

    def exercise(self, msg):
        task = self.active
        if msg == '退出练习':
            self.active = None
            return self.move(self.at)
        if msg == '提示':
            prompts = self.practice[task['kind']]
            if task['hints'] + 1 == len(prompts):
                return '线索已用完，可以试答或退出练习。'
            if not task['hints']:
                self.exposed.append(task['question'])
            task['hints'] += 1
            return prompts[task['hints']]
        if msg.startswith('作答 ') and msg[3:].strip():
            self.answers.append(dict(task, response=msg[3:].strip()))
            self.active = None
            self.next = ('有提示。核对后换新题，撤去提示再试。' if task['hints']
                         else '本轮未给提示。先检查理由和结果，再决定补讲或换题。')
            return self.next
        return task['question'] + '\n可说“作答 …”“提示”或“退出练习”。'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('note', type=Path)
    parser.add_argument('--practice', type=Path)
    parser.add_argument('--start', default='basics')
    args = parser.parse_args()
    session = Guide(study.read(args.note),
                    json.loads(study.read(args.practice)) if args.practice else None, args.start)
    print('自己读、带我学、只补这里。可输入步号 s1、s2 等，暂停退出。')
    while True:
        try:
            line = input('> ').strip()
        except EOFError:
            break
        try:
            print(session.turn(line))
        except ValueError as error:
            print(error)
        if line == '暂停':
            break
