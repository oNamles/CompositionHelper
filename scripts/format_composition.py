#!/usr/bin/env python3
"""Deterministic formatting helpers for an Obsidian Composition vault."""

import argparse
import json
import re
from pathlib import Path

MARK_OPEN = '<mark style="background-color:#E1F5EE;color:#04342C">'
MARK_CLOSE = '</mark>'
TOPIC_RE = re.compile(r'^(CET \d{4}\.\d+|2024\.\d+ CET4|\d{4}\.\d+ \d)')
WORD_RE = re.compile(r"[A-Za-z0-9']+")


def read(path):
    return path.read_text(encoding='utf-8').splitlines()


def write(path, lines):
    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def normalize(lines):
    out = []
    for line in lines:
        if line.strip() == '' and out and out[-1].strip() == '':
            continue
        out.append(line)
    marked = []
    for line in out:
        if line.strip() in ('改：', '---'):
            if marked and marked[-1].strip() != '':
                marked.append('')
            marked.append(line)
        else:
            marked.append(line)
    final = []
    for i, line in enumerate(marked):
        final.append(line)
        if line.strip() in ('改：', '---') and i + 1 < len(marked) and marked[i + 1].strip() != '':
            final.append('')
    return final


def cmd_normalize(args):
    for path in args.files:
        write(Path(path), normalize(read(Path(path))))


def cmd_separate(args):
    for file in args.files:
        path = Path(file)
        lines = read(path)
        targets = [i for i, line in enumerate(lines)
                   if line.strip() == '改：' or '他人范文参考（模拟）' in line]
        for idx in reversed(targets):
            prev = idx - 1
            while prev >= 0 and lines[prev].strip() == '':
                prev -= 1
            if prev >= 0 and lines[prev].strip() == '---':
                continue
            lines.insert(idx, '---')
            lines.insert(idx + 1, '')
            lines.insert(idx + 2, '')
        write(path, normalize(lines))


def cmd_dividers(args):
    path = Path(args.file)
    lines = read(path)
    headers = [i for i, line in enumerate(lines) if TOPIC_RE.match(line)]
    for idx in reversed(headers[1:]):
        lines.insert(idx, '---')
        lines.insert(idx + 1, '')
    write(path, normalize(lines))


def cmd_paragraphs(args):
    for file in args.files:
        path = Path(file)
        lines = read(path)
        regions = []
        in_original = False
        in_model = False
        start = 0
        for i, line in enumerate(lines):
            if '字数：' in line and not in_original and not in_model:
                in_original = True
                start = i + 1
                continue
            if in_original and line.strip() in ('---', '改：'):
                regions.append((start, i))
                in_original = False
                continue
            if line.strip() == '改：':
                in_model = True
                start = i + 1
                continue
            if in_model and '字数：' in line:
                regions.append((start, i))
                in_model = False
        replacements = []
        for a, b in regions:
            chunk = [l for l in lines[a:b] if l.strip()]
            new_chunk = []
            for j, line in enumerate(chunk):
                new_chunk.append(line)
                if j < len(chunk) - 1:
                    new_chunk.append('')
            replacements.append((a, b, new_chunk))
        for a, b, new_chunk in reversed(replacements):
            lines[a:b] = new_chunk
        write(path, normalize(lines))


def word_label(count):
    if 120 <= count <= 180:
        return f'<span style="color:#3B6D11;font-weight:500">字数：{count} 词｜达标（120–180 词）</span>'
    if count < 120:
        return f'<span style="color:#A32D2D;font-weight:500">字数：{count} 词｜不达标（不足 120 词）</span>'
    return f'<span style="color:#A32D2D;font-weight:500">字数：{count} 词｜不达标（超过 180 词上限）</span>'


def strip_markup(text):
    text = re.sub(r'<[^>]+>', '', text)
    return text.replace('*', '').replace('==', '')


def cmd_wordcounts(args):
    path = Path(args.file)
    lines = read(path)
    dirs = [i for i, line in enumerate(lines) if line.startswith('**Directions:**')]
    insert_at = []
    for di, d in enumerate(dirs):
        header_idx = d - 1
        while header_idx >= 0 and not TOPIC_RE.match(lines[header_idx]):
            header_idx -= 1
        header = lines[header_idx] if header_idx >= 0 else ''
        if any(skip in header for skip in args.skip):
            continue
        next_dir = dirs[di + 1] if di + 1 < len(dirs) else len(lines)
        end = next_dir
        for k in range(d + 1, next_dir):
            if lines[k].strip() == '改：':
                end = k
                break
        start = None
        for k in range(d + 1, end):
            text = lines[k].strip()
            if text and not text.startswith('_') and not text.startswith('**Directions:**'):
                start = k
                break
        if start is None:
            continue
        if start > 0 and '字数：' in lines[start - 1]:
            continue
        essay = lines[start:end]
        while essay and not essay[-1].strip():
            essay.pop()
        count = len(WORD_RE.findall(strip_markup(' '.join(essay))))
        insert_at.append((start, word_label(count)))
    for pos, label in sorted(insert_at, reverse=True):
        lines.insert(pos, label)
    write(path, normalize(lines))


def good_lines(items):
    result = ['好词好短语：']
    for item in items:
        phrase = item['phrase']
        meaning = item.get('meaning', '')
        usage = item.get('usage', '')
        result.append(f'- {MARK_OPEN}{phrase}{MARK_CLOSE} —— {meaning}；用法：{usage}')
    return result


def cmd_goodlist(args):
    config = json.loads(Path(args.config).read_text(encoding='utf-8'))
    for fi, file in enumerate(args.files):
        path = Path(file)
        lines = read(path)
        out = []
        replaced = 0
        for line in lines:
            if line.startswith('好词好短语：'):
                if fi < len(config):
                    out.extend(good_lines(config[fi]))
                else:
                    out.extend(good_lines(config[0]))
                replaced += 1
            else:
                out.append(line)
        write(path, normalize(out))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)

    p = sub.add_parser('normalize', help='Collapse extra blank lines and normalize spacing around 改： and ---')
    p.add_argument('files', nargs='+')
    p.set_defaults(func=cmd_normalize)

    p = sub.add_parser('separate', help='Insert --- between the user essay and provided essays')
    p.add_argument('files', nargs='+')
    p.set_defaults(func=cmd_separate)

    p = sub.add_parser('dividers', help='Insert --- between topic sections')
    p.add_argument('file')
    p.set_defaults(func=cmd_dividers)

    p = sub.add_parser('paragraphs', help='Insert blank lines between paragraphs inside essay bodies')
    p.add_argument('files', nargs='+')
    p.set_defaults(func=cmd_paragraphs)

    p = sub.add_parser('wordcounts', help='Compute and insert word-count labels')
    p.add_argument('file')
    p.add_argument('--skip', nargs='*', default=[], help='Skip topic headers containing any of these strings')
    p.set_defaults(func=cmd_wordcounts)

    p = sub.add_parser('goodlist', help='Rebuild post-essay good-collocation lists')
    p.add_argument('files', nargs='+')
    p.add_argument('--config', required=True, help='JSON file: list of lists of {phrase, meaning, usage}')
    p.set_defaults(func=cmd_goodlist)

    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()
