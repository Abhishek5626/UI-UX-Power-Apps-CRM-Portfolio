import json,sys,collections
d=json.load(open(sys.argv[1]))
for k,rows in d.items():
  # merge tris into quads approx: group by colour+normal+plane; print bbox of each tri
  out=collections.Counter()
  for r in rows:
    P=[r[0:3],r[3:6],r[6:9]]; xs=[p[0] for p in P]; ys=[p[1] for p in P]; zs=[p[2] for p in P]
    import math
    u=[P[1][i]-P[0][i] for i in range(3)]; v=[P[2][i]-P[0][i] for i in range(3)]
    n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]; L=math.hypot(*n) or 1
    dn='UP' if n[1]/L>0.7 else 'DN' if n[1]/L<-0.7 else ('X' if abs(n[0])>abs(n[2]) else 'Z')
    key=(dn,r[9],round(min(xs),2),round(max(xs),2),round(min(ys),2),round(max(ys),2),round(min(zs),2),round(max(zs),2))
    out[key]+=1
  for key in sorted(out,key=lambda k:(k[4],k[0])): print(key,out[key])
