"""Rough per-component bounding boxes from an AP214 STEP assembly, pure python.
Usage: python3 step_bbox.py file.step [depth]
Bbox = all CARTESIAN_POINTs reachable from each product's shape representation
(control points included, so curved parts can read slightly large)."""
import re, sys, math
from collections import defaultdict

txt = open(sys.argv[1], encoding='latin-1').read()
data = txt[txt.index('DATA;') + 5:]
ent = {}
for m in re.finditer(r'#(\d+)\s*=\s*(.*?);\s*(?=#\d+\s*=|ENDSEC)', data, re.S):
    ent[int(m.group(1))] = ' '.join(m.group(2).split())

def refs(s): return [int(x) for x in re.findall(r'#(\d+)', s)]
def nums(s): return [float(x) for x in re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:E[-+]?\d+)?', s)]
def kind(i): return ent[i].split('(')[0].strip()

# product -> product_definition -> shape rep
prod_name = {}; pd_of_prod = {}; pdef_prod = {}
for i, s in ent.items():
    if s.startswith('PRODUCT('):
        prod_name[i] = re.match(r"PRODUCT\('([^']*)'", s).group(1)
    elif s.startswith('PRODUCT_DEFINITION_FORMATION'):
        pd_of_prod[i] = refs(s)[-1]
for i, s in ent.items():
    if s.startswith('PRODUCT_DEFINITION(') :
        pdf = refs(s)[0]; pdef_prod[i] = pd_of_prod.get(pdf)
pds_of_pdef = {}
for i, s in ent.items():
    if s.startswith('PRODUCT_DEFINITION_SHAPE'):
        pds_of_pdef[refs(s)[0]] = i
rep_of_pds = defaultdict(list)
for i, s in ent.items():
    if s.startswith('SHAPE_DEFINITION_REPRESENTATION'):
        a, b = refs(s)[:2]; rep_of_pds[a].append(b)
# shape_representation_relationship links rep -> brep rep
srr = defaultdict(list)
for i, s in ent.items():
    if s.startswith('SHAPE_REPRESENTATION_RELATIONSHIP') and 'REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION' not in s:
        r = refs(s); srr[r[0]].append(r[1]); srr[r[1]].append(r[0])

def axis(i):
    r = refs(ent[i]); o = nums(ent[r[0]].split(',', 1)[1])
    z = nums(ent[r[1]].split(',', 1)[1]) if len(r) > 1 else [0, 0, 1]
    x = nums(ent[r[2]].split(',', 1)[1]) if len(r) > 2 else [1, 0, 0]
    n = math.sqrt(sum(c*c for c in z)); z = [c/n for c in z]
    d = sum(a*b for a, b in zip(x, z)); x = [a - d*b for a, b in zip(x, z)]
    n = math.sqrt(sum(c*c for c in x)); x = [c/n for c in x]
    y = [z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]]
    return o, (x, y, z)
def mat(o, R):  # columns x,y,z
    return [[R[0][0], R[1][0], R[2][0], o[0]], [R[0][1], R[1][1], R[2][1], o[1]], [R[0][2], R[1][2], R[2][2], o[2]], [0, 0, 0, 1]]
def inv(M):
    R = [[M[j][i] for j in range(3)] for i in range(3)]; t = [M[i][3] for i in range(3)]
    ti = [-sum(R[i][k]*t[k] for k in range(3)) for i in range(3)]
    return [R[0]+[ti[0]], R[1]+[ti[1]], R[2]+[ti[2]], [0, 0, 0, 1]]
def mul(A, B): return [[sum(A[i][k]*B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def ap(M, p): return [M[i][0]*p[0]+M[i][1]*p[1]+M[i][2]*p[2]+M[i][3] for i in range(3)]

# assembly: NAUO(parent_pdef, child_pdef) + CDSR(RRWT(rep1,rep2,IDT(ax1,ax2)), PDS(nauo))
children = defaultdict(list)
nauo = {}
for i, s in ent.items():
    if s.startswith('NEXT_ASSEMBLY_USAGE_OCCURRENCE'):
        r = refs(s); nauo[i] = (r[0], r[1])
pds_nauo = {}
for i, s in ent.items():
    if s.startswith('PRODUCT_DEFINITION_SHAPE'):
        r = refs(s)
        if r and r[0] in nauo: pds_nauo[i] = r[0]
for i, s in ent.items():
    if s.startswith('CONTEXT_DEPENDENT_SHAPE_REPRESENTATION'):
        rr, pds = refs(s)[:2]
        n = pds_nauo.get(pds)
        if n is None: continue
        # rr is complex entity; find ITEM_DEFINED_TRANSFORMATION ref
        idt = [x for x in refs(ent[rr]) if kind(x) == 'ITEM_DEFINED_TRANSFORMATION'][0]
        a1, a2 = refs(ent[idt])[:2]
        T = mul(mat(*axis(a2)), inv(mat(*axis(a1))))  # child frame -> parent (common convention)
        parent, child = nauo[n]
        children[parent].append((child, T))

pts_cache = {}
def points(i, seen):
    if i in seen: return []
    seen.add(i); s = ent[i]
    if s.startswith('CARTESIAN_POINT'):
        v = nums(s.split(',', 1)[1]); return [v] if len(v) == 3 else []
    if s.startswith(('AXIS2_PLACEMENT', 'DIRECTION', 'PRODUCT', 'APPLICATION', 'GEOMETRIC_REPRESENTATION_CONTEXT', '(')) and not s.startswith('( '):
        if s.startswith(('AXIS2', 'DIRECTION', 'PRODUCT', 'APPLICATION')): return []
    out = []
    for r in refs(s):
        if kind(r).startswith(('GEOMETRIC_REPRESENTATION_CONTEXT', 'AXIS2', 'DIRECTION')) or ent[r].startswith('( GEOMETRIC'): continue
        out += points(r, seen)
    return out
def own_points(pdef):
    pds = pds_of_pdef.get(pdef); out = []
    for rep in rep_of_pds.get(pds, []):
        for rr in [rep] + srr.get(rep, []):
            # only items that are solids/surfaces, skip axis placements of sub-assemblies
            for it in refs(ent[rr].split(',', 1)[1].rsplit(',', 1)[0]):
                if kind(it).startswith('AXIS2'): continue
                out += points(it, set())
    return out

def walk(pdef, T, depth, maxd, rows):
    name = prod_name.get(pdef_prod.get(pdef), '?')
    P = [ap(T, p) for p in own_points(pdef)]
    sub = []
    for c, Tc in children.get(pdef, []):
        sub += walk(c, mul(T, Tc), depth + 1, maxd, rows)
    allp = P + sub
    if allp and depth <= maxd:
        mn = [min(p[k] for p in allp) for k in range(3)]; mx = [max(p[k] for p in allp) for k in range(3)]
        rows.append((depth, name, mn, mx))
    return allp

roots = set(pdef_prod) - {c for v in children.values() for c, _ in v}
maxd = int(sys.argv[2]) if len(sys.argv) > 2 else 1
for r in roots:
    rows = []
    walk(r, [[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]], 0, maxd, rows)
    for d, n, mn, mx in sorted(rows, key=lambda r: (r[0], r[2][0])):
        print(f"{'  '*d}{n:32s} x {mn[0]:7.2f}..{mx[0]:7.2f}  y {mn[1]:7.2f}..{mx[1]:7.2f}  z {mn[2]:6.2f}..{mx[2]:6.2f}")
