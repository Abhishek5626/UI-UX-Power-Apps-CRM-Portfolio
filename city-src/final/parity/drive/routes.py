import re, json, sys
src = open(sys.argv[1], encoding='utf8').read()
HX, HY, EAST_Y, WEST_Y = 12.0, 10.0, -6.5, 0.5
C = {'studio': (-45, 10.5), 'work': (-15, 3.5), 'travel': (15, -3.5), 'brands': (45, -10.5)}
P = {}
for iid in C:
    m = re.search(r"def build_%s\(\):\n\s+S\['paths'\] = (\[.*?\]\])\n" % iid, src, re.S)
    P[iid] = eval(m.group(1).replace('\n', ' '))
w = lambda iid, pts: [[round(x + C[iid][0], 2), round(y + C[iid][1], 2)] for x, y in pts]
B = json.load(open(sys.argv[2]))['bridges']
br = {b['from']: [p[:2] for p in b['path']] for b in B}
R = []
# grand tour: each island's main line (minus the +-HX kerb ends), joined by the bridges
order = ['studio', 'work', 'travel', 'brands']; tour = []
for i, iid in enumerate(order):
    pts = [p for p in P[iid][0] if abs(p[0]) < HX - 0.01]
    tour += w(iid, pts)
    if iid in br: tour += br[iid]
R.append({'name': 'tour', 'pts': tour})
R.append({'name': 'tour_back', 'pts': tour[::-1]})
for iid in order:
    for k, pl in enumerate(P[iid]):
        pts = [p for p in pl if abs(p[0]) < HX - 0.01 and abs(p[1]) < HY - 0.01] or pl
        if k: R.append({'name': '%s_b%d' % (iid, k), 'pts': w(iid, pts)}); R.append({'name': '%s_b%d_back' % (iid, k), 'pts': w(iid, pts)[::-1]})
json.dump(R, open(sys.argv[3], 'w'))
print(len(R), 'routes', sum(len(r['pts']) for r in R), 'pts')
for r in R: print(r['name'], r['pts'][:2], '..', r['pts'][-1])
