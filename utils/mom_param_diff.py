#!/usr/bin/env python3
"""
mom_param_diff.py

Compare two MOM6 `MOM_parameter_doc.all` files and write a Markdown table of
every parameter, grouped by MOM6 module.

Each parameter is listed once, under the first module that reads it. Values
identical in both files are shown as `<--------` in the second column. A
parameter missing from one file is marked "not found", with a note on whether
its module is absent from that file or present but did not read it.

The two inputs are case names: the script reads
  MOM_parameter_doc.all/MOM_parameter_doc.all.<CASE>
from the repository root and writes
  MOM_settings_differences_<CASE_A>_vs_<CASE_B>.md
in the repository root. Case names match the file suffixes with '-' and '_'
treated as the same character, so NWA12_1993_2026 finds
MOM_parameter_doc.all.NWA12_1993-2026.

Usage:
  python utils/mom_param_diff.py CASE_A CASE_B [-p] [-d DESCRIPTION]

  -p   print the Markdown to the screen instead of writing the .md file

Example:
  python utils/mom_param_diff.py GFDL NWA12_1993-2026
"""

import argparse
import difflib
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC_DIR = os.path.join(REPO, 'MOM_parameter_doc.all')
PREFIX = 'MOM_parameter_doc.all.'

WRAP = 110  # long comma-separated values are split onto several lines


def parse(path):
    """Return ({module: {param: value}}, [modules in file order])."""
    mods, order, mod = {}, [], None
    with open(path) as f:
        for line in f:
            line = line.rstrip('\n')
            m = re.match(r'^! === module (\S+) ===', line)
            if m:
                mod = m.group(1)
                if mod not in mods:
                    mods[mod] = {}
                    order.append(mod)
                continue
            m = re.match(r'^(\w+)\s*=\s*(.*?)\s*(!.*)?$', line)
            if m and mod:
                v = m.group(2)
                # strip quotes around a single string, keep them in string lists
                if v.startswith('"') and v.endswith('"') and v.count('"') == 2:
                    v = v[1:-1]
                mods[mod].setdefault(m.group(1), v)
    return mods, order


def merge(a, b):
    """Ordered union of two lists, keeping the relative order of both."""
    out = []
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        out += a[i1:i2]
        if op in ('replace', 'insert'):
            out += [x for x in b[j1:j2] if x not in out and x not in a]
    return out


def fmt(v):
    if v == '':
        return '*(empty)*'
    if len(v) <= WRAP or ',' not in v:
        return f'`{v}`'
    parts, cur = [], ''
    for tok in v.split(','):
        cand = tok if not cur else cur + ',' + tok
        if len(cand) > WRAP and cur:
            parts.append(cur + ',')
            cur = tok
        else:
            cur = cand
    parts.append(cur)
    return '<br>'.join(f'`{x}`' for x in parts)


def first_values(mods):
    """{param: value} using the first occurrence of each parameter in the file."""
    vals = {}
    for m in mods:
        for p, v in mods[m].items():
            vals.setdefault(p, v)
    return vals


def build(file_a, file_b, la, lb, desc):
    A, order_a = parse(file_a)
    B, order_b = parse(file_b)
    VA, VB = first_values(A), first_values(B)
    mods = merge(order_a, order_b)

    home = {}  # param -> first module that reads it
    for mod in mods:
        for p in merge(list(A.get(mod, {})), list(B.get(mod, {}))):
            home.setdefault(p, mod)

    def cell(M, V, mod, p):
        if p in V:
            return fmt(V[p])
        if mod not in M:
            return f'*not found* (module `{mod}` inactive)'
        return f'*not found* (module `{mod}` active — parameter not queried)'

    body, nmods, ndiff = [], 0, 0
    for mod in mods:
        ps = [p for p in merge(list(A.get(mod, {})), list(B.get(mod, {})))
              if home[p] == mod]
        if not ps:
            continue
        nmods += 1
        body += [f'### `{mod}`', '', f'| Parameter | {la} | {lb} |', '|---|---|---|']
        for p in ps:
            ca, cb = cell(A, VA, mod, p), cell(B, VB, mod, p)
            if p in VA and p in VB and VA[p] == VB[p]:
                cb = '<--------'
            else:
                ndiff += 1
            body.append(f'| `{p}` | {ca} | {cb} |')
        body.append('')

    if desc is None:
        desc = (f'This compares every parameter recorded in `{os.path.basename(file_a)}` ({la}) '
                f'and `{os.path.basename(file_b)}` ({lb}).')

    head = f"""# Ocean configuration differences

{desc} The table is organized by MOM6 module.

MOM6 only prints a parameter into `MOM_parameter_doc.all` if the code actually calls `get_param(...)` for it during that run, so a parameter missing from one file was never queried.

Notes:
- `{lb}` = `<--------` means the {lb} value is identical to the {la} value shown in the same row;
- **`not found (module X inactive)`** — the parameter's module never appears anywhere in that run's `.all` doc at all;
- **`not found (module X active — parameter not queried)`** — the module *is* active in that run (its block does appear), but this specific parameter wasn't read.

Total: {len(home)} unique parameters across {nmods} modules.
"""
    return head + '\n' + '\n'.join(body).rstrip('\n') + '\n', len(home), ndiff


def find_case(name):
    """Return (case name as in the file name, path) for a case name."""
    norm = lambda x: x.replace('-', '_').lower()
    cases = sorted(f[len(PREFIX):] for f in os.listdir(DOC_DIR) if f.startswith(PREFIX))
    hits = [c for c in cases if c == name] or [c for c in cases if norm(c) == norm(name)]
    if not hits:
        sys.exit(f'No {PREFIX}{name} in {DOC_DIR}. Available cases: {", ".join(cases)}')
    return hits[0], os.path.join(DOC_DIR, PREFIX + hits[0])


def main():
    ap = argparse.ArgumentParser(
        description='Compare the MOM_parameter_doc.all files of two cases and write a Markdown table.')
    ap.add_argument('case_a', help='e.g. GFDL')
    ap.add_argument('case_b', help='e.g. NWA12_1993-2026')
    ap.add_argument('-p', '--print', action='store_true', help='print the Markdown to the screen instead of writing the .md file')
    ap.add_argument('-d', '--description', help='replace the default first sentence of the header')
    args = ap.parse_args()

    la, file_a = find_case(args.case_a)
    lb, file_b = find_case(args.case_b)
    text, nparams, ndiff = build(file_a, file_b, la, lb, args.description)

    out = os.path.join(REPO, f'MOM_settings_differences_{la}_vs_{lb}.md')
    if args.print:
        sys.stdout.write(text)
        return
    with open(out, 'w') as f:
        f.write(text)
    print(f'Wrote {os.path.relpath(out)}: {nparams} parameters, {ndiff} differ or are missing in one file')


if __name__ == '__main__':
    main()
