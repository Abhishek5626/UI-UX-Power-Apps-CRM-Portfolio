import json,sys,collections
d=json.load(open(sys.argv[1])); key=[k for k in d if k.startswith(sys.argv[2])][0]; rows=d[key]
x0,x1,z0,z1=map(float,sys.argv[3].split(',')); ax=sys.argv[4] if len(sys.argv)>4 else 'x'
sel=[r for r in rows if x0<=r[0]<=x1 and z0<=r[2]<=z1]
def dirn(r):
    if r[4]>0.7: return 'UP'
    if r[4]<-0.7: return 'DN'
    return '+X' if r[3]>0.7 else '-X' if r[3]<-0.7 else '+Z' if r[5]>0.7 else '-Z' if r[5]<-0.7 else 'diag'
agg=collections.defaultdict(lambda:[0,collections.Counter(),[],[],0])
for r in sel:
    k=(round(r[1],2),dirn(r)); a=agg[k]; a[0]+=r[6]; a[1][r[7]]+=r[6]; a[2].append(r[0]); a[3].append(r[2]); a[4]+=r[8]*r[6]
print(len(sel))
for k in sorted(agg):
    a=agg[k]
    print(f'y{k[0]:6.2f} {k[1]:4} A{a[0]:.3f} x{min(a[2]):.2f}..{max(a[2]):.2f} z{min(a[3]):.2f}..{max(a[3]):.2f} vc{a[4]/a[0]:.2f}', ' '.join(f'{h}:{int(100*v/a[0])}' for h,v in a[1].most_common(2)))
