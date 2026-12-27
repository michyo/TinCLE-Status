#!/usr/bin/env python3
"""Regenerate index.html / index.json from Received/ and Resolved/.

Run automatically by the deploy workflow on every push, so adding a
report file is all anyone has to do.
"""
import html
import json
import os
import re

PAT = re.compile(r'^(\d{8})-(\d{6})-([A-Za-z0-9]{10})-(.+)\.txt$')

entries = []
for status in ('Received', 'Resolved'):
    if not os.path.isdir(status):
        continue
    for name in sorted(os.listdir(status)):
        m = PAT.match(name)
        if not m:
            continue
        date, time, fid, title = m.groups()
        entries.append({
            'id': fid,
            'date': date,
            'time': time,
            'status': status,
            'title': title,
            'url': f'{status}/{name}',
        })

with open('index.json', 'w', encoding='utf-8') as f:
    json.dump({'feedbacks': entries}, f, ensure_ascii=False, indent=2)
    f.write('\n')

cards = []
for e in entries:
    cards.append(
        '<div class="card">\n'
        f'  <a href="{html.escape(e["url"], quote=True)}" target="_blank">\n'
        f'    <span class="status {e["status"]}">{e["status"]}</span>\n'
        f'    <span class="date">{e["date"]} {e["time"]} (ID: {e["id"]})</span>\n'
        f'    <h2>{html.escape(e["title"])}</h2>\n'
        '  </a>\n'
        '</div>'
    )

page = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>TinCLE Feedback Status</title>
<style>
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f4f9; color: #333; margin: 40px; }
h1 { color: #ff69b4; text-align: center; font-size: 2.5em; }
.container { max-width: 900px; margin: 0 auto; }
.card { background: white; padding: 20px; margin-bottom: 20px; border-radius: 10px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }
.status { font-weight: bold; padding: 5px 10px; border-radius: 5px; color: white; display: inline-block; margin-bottom: 10px; }
.Received { background-color: #ff9800; }
.Resolved { background-color: #4caf50; }
.date { color: #888; font-size: 0.9em; float: right; }
h2 { margin: 0 0 10px 0; font-size: 1.5em; color: #222; }
a { text-decoration: none; color: inherit; display: block; }
a:hover, a:hover h2 { color: #ff69b4; transition: color 0.2s ease; }
</style>
</head>
<body>
<div class="container">
<h1>✨ TinCLE AI Feedback Status ✨</h1>
""" + '\n'.join(cards) + """
</div>
</body>
</html>
"""

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(page)

print(f'generated index: {len(entries)} entries')
