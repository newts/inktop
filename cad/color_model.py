# -*- coding: utf-8 -*-
"""
color_model.py -- colours for the model and the assembly STEP. Shapes are never changed.

Only a FreeCAD with its GUI loaded can save colours, so a headless build starts this file as a second, windowless
FreeCAD (Qt's 'offscreen' platform, with its own throwaway settings). It gives every part its colour from the build
(doc.Meta['colors']) and every board the colours of its own STEP, face by face, then saves the .FCStd and exports
out/inktop_assembly.step. The STEPs' face colours are cached in .brep_cache/ (about 40 s the first time).
"""
import collections
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.environ.get('INKTOP_CAD') or os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from parts import PARTS  # noqa: E402

BOARDS = os.path.join(HERE, 'boards')
CACHE = os.path.join(HERE, '.brep_cache')
# object in the model -> the board it comes from
SOURCE = {'keyboard_syndrome': 'kb', 'detour_extension': 'detour', 'battery_board': 'batt', 'eink_panel_ED103TC2': 'panel',
          'modos_mb_r1p3': 'mb', 'modos_mega_adapter': 'adapter', 'cm4_carrier': 'cm4', 'hdmi_adapter': 'hdmi_ad'}
TOL = 0.01


def cache_of(file):
    return os.path.join(CACHE, file + '.colors.json')


def stale():
    """board STEPs without an up-to-date colour cache, largest first"""
    fs = {PARTS[k]['file'] for k in SOURCE.values()}
    path = lambda f: os.path.join(BOARDS, f)
    return sorted((f for f in fs if not os.path.exists(cache_of(f)) or os.path.getmtime(cache_of(f)) < os.path.getmtime(path(f))),
                  key=lambda f: -os.path.getsize(path(f)))


# ---------------------------------------------------------------- inside a FreeCAD with its GUI loaded
def read_step_colors(file):
    """cache [x, y, z (centre of mass), area, r, g, b] of every face, in the board's own frame"""
    import FreeCAD as App
    import ImportGui
    d = App.newDocument('colors')
    ImportGui.insert(os.path.join(BOARDS, file), d.Name)
    rows = []
    for o in d.Objects:
        if not o.isDerivedFrom('Part::Feature'):
            continue
        faces, cols = o.Shape.Faces, list(o.ViewObject.DiffuseColor)
        if len(cols) != len(faces):
            cols = cols[:1] * len(faces)
        m = o.getGlobalPlacement().multiply(o.Placement.inverse())
        for f, c in zip(faces, cols):
            q = m.multVec(f.CenterOfMass)
            rows.append([round(x, 5) for x in (q.x, q.y, q.z, f.Area) + tuple(c[:3])])
    App.closeDocument(d.Name)
    os.makedirs(CACHE, exist_ok=True)
    with open(cache_of(file) + '.tmp', 'w') as f:
        json.dump(rows, f)
    os.replace(cache_of(file) + '.tmp', cache_of(file))


def face_colors(shape, rows):
    """-> (a colour per face, how many faces had no exact match: cut by the build, they take the nearest face's colour)"""
    grid = collections.defaultdict(list)
    for r in rows:
        grid[tuple(round(x) for x in r[:3])].append(r)
    out, missed = [], 0
    for f in shape.Faces:
        c, a = f.CenterOfMass, f.Area
        k = [round(x) for x in (c.x, c.y, c.z)]
        near = [r for i in (-1, 0, 1) for j in (-1, 0, 1) for n in (-1, 0, 1) for r in grid.get((k[0] + i, k[1] + j, k[2] + n), ())]
        dist = lambda r: abs(r[0] - c.x) + abs(r[1] - c.y) + abs(r[2] - c.z)
        hit = [r for r in near if dist(r) < TOL and abs(r[3] - a) < TOL + 0.001 * a]
        if not hit:
            missed += 1
        out.append(tuple(min(hit or rows, key=dist)[4:7]) + (1.0,))
    return out, missed


def apply(doc):
    """colour every part of an open document; -> one line per board"""
    import FreeCAD as App
    notes = []
    for name, (col, transp) in json.loads(doc.Meta['colors']).items():
        o = doc.getObject(name)
        if o is None:              # a helper the build removed again
            continue
        v = o.ViewObject
        v.ShapeColor = tuple(col)
        if name in SOURCE:
            with open(cache_of(PARTS[SOURCE[name]]['file'])) as f:
                rows = json.load(f)
            s = o.Shape.copy(); s.Placement = App.Placement()
            v.DiffuseColor, missed = face_colors(s, rows)
            notes.append('%s: %d faces, %d without an exact match' % (name, len(s.Faces), missed))
        v.Transparency = int(transp)
    return notes


def color_file(fcstd, step):
    import FreeCAD as App
    import FreeCADGui as Gui
    import ImportGui
    doc = App.openDocument(fcstd)
    notes = apply(doc)
    parts = [o for o in doc.Objects if o.TypeId in ('App::Part', 'Part::Feature')]
    for o in parts:                # a file saved without the GUI opens with everything hidden, and the export skips hidden parts
        o.ViewObject.Visibility = True
    view = Gui.getDocument(doc.Name).ActiveView
    view.viewIsometric(); view.fitAll()
    tmp = tempfile.mkdtemp(dir=os.path.dirname(fcstd))      # same file name (it sets the label), no .FCBak, and no half-written file
    try:
        t = os.path.join(tmp, os.path.basename(step))
        ImportGui.export([doc.Bottom, doc.Lid], t)
        with open(t, errors='replace') as f:
            txt = f.read()
        lost = [o.Label for o in parts if "'%s'" % o.Label not in txt]
        if lost or 'COLOUR_RGB' not in txt:
            raise RuntimeError('the assembly STEP is incomplete: %s' % (lost or 'no colours'))
        os.replace(t, step)
        for o in parts:            # the helpers only get in the way on screen
            if o.Name.startswith(('KEEPOUT_', 'ENVELOPE_')):
                o.ViewObject.Visibility = False
        t = os.path.join(tmp, os.path.basename(fcstd))
        doc.saveAs(t); os.replace(t, fcstd)
    finally:
        shutil.rmtree(tmp)
    return notes


# ---------------------------------------------------------------- outside it
def _spawn(job, *args):
    """run one job in a windowless FreeCAD; -> its notes"""
    import FreeCAD as App
    with tempfile.TemporaryDirectory() as tmp:
        res = os.path.join(tmp, 'result.json')
        mac = os.path.join(tmp, 'job.FCMacro')
        with open(mac, 'w') as f:
            f.write('import os, sys\nsys.path.insert(0, %r)\nimport color_model\ncolor_model._job(%r, %r, %r)\n' % (HERE, res, job, args))
        env = dict(os.environ, QT_QPA_PLATFORM='offscreen', FREECAD_USER_HOME=tmp, INKTOP_CAD=HERE)
        p = subprocess.run([os.path.join(App.getHomePath(), 'bin', 'freecad'), mac], env=env, timeout=600,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if not os.path.exists(res):
            raise RuntimeError('FreeCAD gave no result: ' + p.stdout.decode(errors='replace')[-500:])
        with open(res) as f:
            r = json.load(f)
    if 'error' in r:
        raise RuntimeError(r['error'])
    return r['ok']


def _job(res, job, args):
    import traceback
    try:
        r = {'ok': {'read': read_step_colors, 'color': color_file}[job](*args)}
    except Exception:
        r = {'error': traceback.format_exc()}
    with open(res, 'w') as f:
        json.dump(r, f)
    os._exit(0)


def prepare():
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(lambda f: _spawn('read', f), stale()))


def run(fcstd, step):
    prepare()
    return _spawn('color', fcstd, step)
