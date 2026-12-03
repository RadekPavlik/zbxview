#!/usr/bin/env python3
"""Builds assets/changelog.json from the app's in-app release notes
(lib/core/whats_new.dart) – the website shows exactly the same bullets.
Usage: tools/gen-changelog.py <path to zabbix-mobile-app>"""
import ast, json, re, sys, pathlib

src = pathlib.Path(sys.argv[1], 'lib/core/whats_new.dart').read_text(encoding='utf-8')
body = src[src.index('const List<ReleaseNote> kReleaseNotes'):]
# Words that must never reach the public site (company build only).
BLOCK = re.compile(r'globus', re.I)
# Company-network notes (not meaningful outside the company build).
SKIP_VERSIONS = {'0.56.5'}

out = []
for block in re.split(r'\n  ReleaseNote\(', body)[1:]:
    ver = re.search(r"version: '([^']+)'", block).group(1)
    date = re.search(r"date: '([^']+)'", block).group(1)
    items = {}
    lines = block.split('\n')
    k = 0
    while k < len(lines):
        m = re.match(r"      '([a-z]{2})': (\[.*)$", lines[k])
        k += 1
        if not m:
            continue
        text = m.group(2)
        while True:  # gather lines until the list literal parses
            try:
                lst = ast.literal_eval(text.rstrip().rstrip(','))
                break
            except SyntaxError:
                text += '\n' + lines[k]
                k += 1
        lst = [s for s in lst if not BLOCK.search(s)]
        if lst:
            items[m.group(1)] = lst
    if items.get('en') and ver not in SKIP_VERSIONS:
        out.append({'v': ver, 'd': date, 'i': items})

dst = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'changelog.json'
dst.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'{len(out)} releases, {out[-1]["v"]} ({out[-1]["d"]}) – {out[0]["v"]} ({out[0]["d"]}) -> {dst}')
