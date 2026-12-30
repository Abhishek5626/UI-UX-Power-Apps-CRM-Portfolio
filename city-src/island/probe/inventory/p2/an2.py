import json,sys,collections
d=json.load(open(sys.argv[1])); key=[k for k in d if k.startswith(sys.argv[2])][0]; rows=d[key]
levels=[float(x) for x in sys.argv[3].split(',')]; tol=float(sys.argv[4]) if len(sys.argv)>4 else 0.006
G=float(sys.argv[5]) if len(sys.argv)>5 else 0.1
for L in levels:
    sel=[r for r in rows if r[4]>0.9 and abs(r[1]-L)<tol]
    cells=collections.defaultdict(list)
    for r in sel: cells[(int(r[0]//G),int(r[2]//G))].append(r)
    seen=set(); comps=[]
    for c in cells:
        if c in seen: continue
        st=[c]; seen.add(c); comp=[]
        while st:
            a=st.pop(); comp+=cells[a]
            for dx in(-1,0,1):
                for dz in(-1,0,1):
                    b=(a[0]+dx,a[1]+dz)
                    if b in cells and b not in seen: seen.add(b); st.append(b)
        comps.append(comp)
    comps.sort(key=lambda c:-sum(r[6] for r in c))
    print(f'-- level {L} comps {len(comps)}')
    for c in comps[:8]:
        xs=[r[0] for r in c]; zs=[r[2] for r in c]; a=sum(r[6] for r in c)
        cc=collections.Counter(); 
        for r in c: cc[r[7]]+=r[6]
        print(f'  x {min(xs):.2f}..{max(xs):.2f} z {min(zs):.2f}..{max(zs):.2f} area {a:.2f} n{len(c)} ', ' '.join(f'{h}:{int(100*v/a)}' for h,v in cc.most_common(3)), 'vc', round(sum(r[8]*r[6] for r in c)/a,2))
