# -*- coding: utf-8 -*-
"""
check_parallel.py -- the full clash check (check_case.py's jobs, all of them) on several cores.

    python3 cad/check_parallel.py [workers]        # after W.run(check=False), which saves the document

Reads the saved cad/<DOC_NAME>.FCStd and never writes it.  Each worker is a headless FreeCAD that takes the next free
job; a job that no worker finished is an error, not a pass.  Writes out/interference.md.
Every job runs twice, with FreeCAD's booleans and on meshes (check_mesh.py); either one finding an overlap is a hit.
Set FREECADCMD if freecadcmd isn't on the PATH, e.g. FREECADCMD="/path/FreeCAD.AppImage freecadcmd".
"""
import json
import os
import shlex
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def worker(d):
    import FreeCAD as App
    import build_case as W
    import check_case as C
    import check_mesh as K
    doc = App.openDocument(os.path.join(W.HERE, W.DOC_NAME + '.FCStd'))
    L = W.compute(dict(squeeze=0.0))         # only the scale, the tilted frame and the host are used: not touched by the squeeze
    p = C.Parts(doc, L); m = K.Mesher(p)
    js = C.jobs(p.sh)
    # work units: each boolean on its own; mesh jobs in groups that move the same part.  The slow ones (case halves) first
    units = {}
    for i, j in enumerate(js):
        units['b%d' % i] = ('bool', [i])
        units.setdefault('m_' + '_'.join(str(x) for x in (j[:1] if j[0] == 'pair' else j[:-1])), ('mesh', []))[1].append(i)
    slow = lambda u: (2 * sum(n in ('case_top', 'case_bottom') for n in js[u[1][0]]) if u[0] == 'bool' else 3 if len(u[1]) > 100 else 1)
    res, times = [], {}
    for name in sorted(units, key=lambda n: -slow(units[n])):
        try:
            os.mkdir(os.path.join(d, name))      # atomic: whoever makes it has the unit
        except FileExistsError:
            continue
        kind, ids = units[name]; t = time.time()
        for i in ids:
            v, where = C.run_job(p, js[i])[:2] if kind == 'bool' else m.run(js[i])
            res.append((kind, i, v, where))
        times[name] = time.time() - t
    json.dump(dict(jobs=js, host=L['P']['host'], min_vol=C.MIN_VOL, parts=len(p.sh), res=res, times=times),
              open(os.path.join(d, 'w%d.json' % os.getpid()), 'w'))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else max(1, min(5, (os.cpu_count() or 2) - 2))
    cmd = shlex.split(os.environ.get('FREECADCMD', 'freecadcmd'))
    t0 = time.time()
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, CHECK_DIR=d)
        code = "import sys; sys.path.insert(0, %r); import check_parallel as K, os; K.worker(os.environ['CHECK_DIR'])" % HERE
        logs = [open(os.path.join(d, 'log%d' % i), 'w+') for i in range(n)]
        ps = [subprocess.Popen(cmd + ['-c', code], env=env, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                               preexec_fn=lambda: os.nice(10)) for f in logs]
        for q in ps:
            q.wait()
        outs = [json.load(open(os.path.join(d, f))) for f in os.listdir(d) if f.endswith('.json')]
        got = {(r[0], r[1]): (r[2], r[3]) for o in outs for r in o['res']}
        want = 2 * len(outs[0]['jobs']) if outs else -1
        if len(got) != want:
            for f in logs:
                f.seek(0); print(f.read()[-1500:])
            sys.exit('CHECK INCOMPLETE: %d of %d results' % (len(got), want))
    o = outs[0]; lim = o['min_vol']; hits = []
    for i, j in enumerate(o['jobs']):
        (vb, wb), (vm, wm) = got['bool', i], got['mesh', i]
        if vb > lim or vb < 0 or vm > lim:
            if (vb > lim) != (vm > lim):
                print('METHODS DISAGREE: %s  booleans %.2f  mesh %.2f  %s' % (j, vb, vm, wb or wm))
            hits.append((tuple(j), max(vb, vm), wb if vb > lim or (vb < 0 and not wm) else wm))
    sys.path.insert(0, HERE)
    write(o['host'], hits)
    times = {k: v for x in outs for k, v in x['times'].items()}
    k = max(times, key=times.get)
    print('%d jobs x 2 methods on %d parts, %d workers, %.0f s (longest %s %.0f s, sum %.0f s)'
          % (len(o['jobs']), o['parts'], len(outs), time.time() - t0, k, times[k], sum(times.values())))


def write(host, hits):
    import types
    for m in ('FreeCAD', 'Part'):            # report() itself needs neither; this process is plain Python
        sys.modules.setdefault(m, types.SimpleNamespace(Vector=None))
    import check_case as C
    C.report(host, hits, os.path.join(HERE, 'out'))


if __name__ == '__main__':
    main()
