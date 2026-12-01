#!/usr/bin/env python3
"""Generate a compact SVG from public GitHub profile data."""
import collections
import html
import json
import os
import pathlib
import sys
import urllib.request

USER = 'luisrpavanello'
ROOT = pathlib.Path(__file__).resolve().parents[1]

def fetch(url):
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'profile-stats-generator'}
    if os.getenv('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return json.load(response)

def main():
    if len(sys.argv) == 3:
        user = json.loads(pathlib.Path(sys.argv[1]).read_text())
        repos = json.loads(pathlib.Path(sys.argv[2]).read_text())
    else:
        user = fetch(f'https://api.github.com/users/{USER}')
        repos = []
        page = 1
        while True:
            batch = fetch(f'https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}')
            repos.extend(batch)
            if len(batch) < 100:
                break
            page += 1
    repos = [r for r in repos if not r['fork'] and not r['private'] and r['owner']['login'].lower() == USER]
    langs = collections.Counter(r['language'] for r in repos if r['language'])
    top = sorted(langs.items(), key=lambda item: (-item[1], item[0]))[:5]
    stars = sum(r['stargazers_count'] for r in repos)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="290" viewBox="0 0 720 290" role="img" aria-labelledby="title desc">', '<title id="title">Public GitHub snapshot</title>', '<desc id="desc">Public repositories, followers, stars and primary languages of original repositories.</desc>', '<rect x="1" y="1" width="718" height="288" rx="16" fill="#f6f8fa" stroke="#d0d7de"/>', '<g font-family="-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif">', '<text x="28" y="37" font-size="19" font-weight="700" fill="#0969da">GitHub at a glance</text>']
    for x, value, label in [(28, len(repos), 'Original public repos'), (270, user['followers'], 'Followers'), (478, stars, 'Stars on original repos')]:
        parts += [f'<text x="{x}" y="82" font-size="27" font-weight="700" fill="#1f2328">{value}</text>', f'<text x="{x}" y="104" font-size="12" fill="#57606a">{label}</text>']
    parts.append('<text x="28" y="145" font-size="14" font-weight="600" fill="#1f2328">Primary language by repository</text>')
    max_count = max((n for _, n in top), default=1)
    for i, (name, count) in enumerate(top):
        y = 169 + i * 21
        parts += [f'<text x="28" y="{y}" font-size="12" fill="#1f2328">{html.escape(name)}</text>', f'<rect x="145" y="{y-10}" width="{int(370*count/max_count)}" height="10" rx="5" fill="#0891b2"/>', f'<text x="535" y="{y}" font-size="12" fill="#57606a">{count}</text>']
    parts += ['</g></svg>']
    (ROOT / 'assets').mkdir(exist_ok=True)
    (ROOT / 'assets' / 'github-stats.svg').write_text('\n'.join(parts) + '\n')

if __name__ == '__main__':
    main()
