import json,sys,collections
d=json.load(open(sys.argv[1])); 
for k,rows in d.items():
    print('==',k,len(rows))
    xs=[r[0] for r in rows]; ys=[r[1] for r in rows]; zs=[r[2] for r in rows]
    print('bb x',min(xs),max(xs),'y',min(ys),max(ys),'z',min(zs),max(zs))
    lv=collections.defaultdict(float); col=collections.defaultdict(lambda:collections.defaultdict(float))
    for r in rows:
        if r[4]>0.9:
            y=round(r[1]/0.01)*0.01; lv[y]+=r[6]; col[y][r[7]]+=r[6]
    tot=sum(lv.values())
    for y in sorted(lv):
        if lv[y]/tot>0.002:
            c=sorted(col[y].items(),key=lambda x:-x[1])[:3]
            print(f' y={y:.2f} a={lv[y]:.2f} ', ' '.join(f'{h}:{int(100*a/lv[y])}' for h,a in c))
