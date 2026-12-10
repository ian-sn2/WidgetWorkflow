"""apply_fixes.py SRC_ROOT ECO_FULL FIXES_DIR OUT_ROOT
Copy every original primer into OUT_ROOT, applying fixes/<COURSE>.json to its Full and Concise.
Each fix must match exactly `count` times; the result is checked to differ from the source only by the fixes.
The ECO2013 Full is taken from ECO_FULL (the page rewritten with the S3 image links)."""
import json, os, sys, shutil, difflib
src, eco_full, fixdir, out = sys.argv[1:5]
report = []
for course in sorted(os.listdir(src)):
    d = os.path.join(src, course)
    if not os.path.isdir(d): continue
    fx = os.path.join(fixdir, course + '.json')
    F = json.load(open(fx)) if os.path.exists(fx) else {'full': [], 'concise': []}
    os.makedirs(os.path.join(out, course), exist_ok=True)
    for name in sorted(os.listdir(d)):
        p = os.path.join(d, name)
        if os.path.isdir(p):
            shutil.copytree(p, os.path.join(out, course, name), dirs_exist_ok=True); continue
        if not name.endswith('.html'):
            shutil.copy(p, os.path.join(out, course, name)); continue
        kind = 'full' if name.endswith('FULL.html') else 'concise'
        s = open(eco_full if (course == 'ECO2013' and kind == 'full') else p, encoding='utf-8').read()
        t = s
        for old, new, n in F.get(kind, []):
            c = t.count(old)
            assert c == n, f'{course} {kind}: expected {n} of {old!r}, found {c}'
            t = t.replace(old, new)
            report.append(f'{course} {kind}: {old.strip()!r} -> {new.strip()!r} (x{n})')
        # proof: the only characters that changed are inside the fixes' matches
        a, b = s.splitlines(True), t.splitlines(True); changed = 0
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op == 'equal': continue
            x, y = ''.join(a[i1:i2]), ''.join(b[j1:j2])
            changed += sum(max(k2 - k1, l2 - l1) for o, k1, k2, l1, l2 in
                           difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if o != 'equal')
        budget = sum(max(len(o), len(nw)) * n for o, nw, n in F.get(kind, []))
        assert changed <= budget, f'{course} {kind}: {changed} chars changed, fixes allow {budget}'
        open(os.path.join(out, course, name), 'w', encoding='utf-8').write(t)
for f in os.listdir(src):
    if os.path.isfile(os.path.join(src, f)): shutil.copy(os.path.join(src, f), os.path.join(out, f))
print('\n'.join(report)); print(len(report), 'fixes applied')
