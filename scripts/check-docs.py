#!/usr/bin/env python3
"""Fail if docs/ quotes a line of code that is in neither set of patches."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
norm = lambda s: re.sub(r'\s+', ' ', re.sub(r'\s//.*$', '', s)).strip()
bad = []
for v in ('edge', 'lts'):
    have = {norm(l[1:]) for p in root.glob(f'patches/{v}/*.patch') for l in p.read_text(errors='replace').splitlines() if l[:1] == '+'}
    bad += [f'{v}, {d.name}: {l}' for d in root.glob('docs/*.md') for b in re.findall(r'```(?:java|cpp|groovy|cmake)\n(.*?)```', d.read_text(), re.S)
            for l in b.splitlines() if norm(l) and not l.startswith('// ') and norm(l) not in have]
print('\n'.join(bad) or 'every quoted line is in the patches'); sys.exit(bool(bad))
