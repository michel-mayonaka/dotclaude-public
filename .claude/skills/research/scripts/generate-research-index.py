#!/usr/bin/env python3
"""
research/ ディレクトリの INDEX.md を生成するスクリプト

Usage:
    python ~/.claude/skills/research/scripts/generate-research-index.py [research_dir]

    research_dir: research ディレクトリのパス（省略時はカレントディレクトリの research/）

各 REPORT.md ファイルの front-matter から tags を読み取り、
タグ別にファイルをグルーピングした INDEX.md を生成する。

ディレクトリ構造:
    research/<subcommand>/<topic>/REPORT.md
    research/<subcommand>/<topic>/DISCUSSION.md
"""

import os
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def parse_frontmatter(content: str) -> dict:
    """front-matter をパースして辞書を返す"""
    match = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
    if not match:
        return {}

    fm_text = match.group(1)
    result = {}

    # tags のパース
    tags_match = re.search(r'tags:\s*\n((?:\s+-\s+.+\n?)+)', fm_text)
    if tags_match:
        tags_text = tags_match.group(1)
        tags = re.findall(r'-\s+(.+)', tags_text)
        result['tags'] = [t.strip() for t in tags]

    # prompt のパース
    prompt_match = re.search(r'prompt:\s*["\']?([^"\']*)["\']?', fm_text)
    if prompt_match:
        result['prompt'] = prompt_match.group(1).strip()

    # date のパース
    date_match = re.search(r'date:\s*(.+)', fm_text)
    if date_match:
        result['date'] = date_match.group(1).strip()

    return result


def extract_title(content: str) -> str:
    """Markdownのタイトル（最初の # 見出し）を抽出"""
    match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    return match.group(1) if match else "Untitled"


def generate_index(research_dir: Path) -> str:
    """INDEX.md の内容を生成"""
    # ファイル情報を収集
    files_by_tag = defaultdict(list)
    all_files = []

    for md_file in research_dir.rglob('REPORT.md'):

        content = md_file.read_text(encoding='utf-8')
        fm = parse_frontmatter(content)
        title = extract_title(content)

        # 相対パスを計算
        rel_path = md_file.relative_to(research_dir)

        file_info = {
            'path': str(rel_path),
            'title': title,
            'prompt': fm.get('prompt', ''),
            'date': fm.get('date', ''),
            'tags': fm.get('tags', []),
        }

        all_files.append(file_info)

        for tag in file_info['tags']:
            files_by_tag[tag].append(file_info)

    # タグをカテゴリ別にグルーピング
    categories = defaultdict(lambda: defaultdict(list))
    for tag, files in files_by_tag.items():
        if '/' in tag:
            category, topic = tag.split('/', 1)
        else:
            category, topic = 'other', tag
        categories[category][topic] = files

    # INDEX.md を生成
    lines = [
        '# Research Index',
        '',
        f'_Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}_',
        '',
        f'**Total: {len(all_files)} files**',
        '',
        '---',
        '',
    ]

    # カテゴリ順序
    category_order = ['claude-code', 'ai-tools', 'infra', 'knowledge', 'dev-workflow', 'reference', 'misc', 'other']
    category_names = {
        'claude-code': 'Claude Code',
        'ai-tools': 'AI Tools',
        'infra': 'Infrastructure',
        'knowledge': 'Knowledge & Documentation',
        'dev-workflow': 'Development Workflow',
        'reference': 'Reference',
        'misc': 'Miscellaneous',
        'other': 'Other',
    }

    for cat in category_order:
        if cat not in categories:
            continue

        lines.append(f'## {category_names.get(cat, cat.title())}')
        lines.append('')

        topics = categories[cat]
        for topic in sorted(topics.keys()):
            files = topics[topic]
            lines.append(f'### {topic}')
            lines.append('')

            # 日付でソート（新しい順）
            files_sorted = sorted(files, key=lambda x: x['date'], reverse=True)

            for f in files_sorted:
                date_str = f['date'][:10] if f['date'] else ''
                prompt_preview = f['prompt'][:50] + '...' if len(f['prompt']) > 50 else f['prompt']

                lines.append(f'- [{f["title"]}]({f["path"]})')
                if date_str:
                    lines.append(f'  - Date: {date_str}')
                if prompt_preview:
                    lines.append(f'  - Prompt: {prompt_preview}')
                lines.append('')

        lines.append('---')
        lines.append('')

    # 全タグ一覧
    lines.append('## All Tags')
    lines.append('')

    all_tags = sorted(files_by_tag.keys())
    for tag in all_tags:
        count = len(files_by_tag[tag])
        lines.append(f'- `{tag}` ({count})')

    lines.append('')

    return '\n'.join(lines)


def main():
    import sys

    # research ディレクトリのパスを決定
    if len(sys.argv) > 1:
        research_dir = Path(sys.argv[1])
    else:
        research_dir = Path.cwd() / 'research'

    if not research_dir.exists():
        print(f"Error: {research_dir} does not exist")
        return 1

    # INDEX.md を生成
    index_content = generate_index(research_dir)

    # ファイルに書き込み
    index_path = research_dir / 'INDEX.md'
    index_path.write_text(index_content, encoding='utf-8')

    print(f"Generated: {index_path}")
    return 0


if __name__ == '__main__':
    exit(main())
