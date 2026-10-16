import math
def link(g,a,b):
 if a!=b:g[a].add(b);g[b].add(a)
def build(kind,n,p,mods,pout,rng):
 g=[set() for _ in range(n)]
 if kind=="grid":
  width=math.ceil(math.sqrt(n))
  for i in range(n):
   if i+1<n and i%width<width-1:link(g,i,i+1)
   if i+width<n:link(g,i,i+width)
 else:
  labels=[min(mods-1,i*mods//n) for i in range(n)]
  for i in range(n):
   for j in range(i+1,n):
    q=p if kind=="random" or labels[i]==labels[j] else pout
    if rng.random()<q:link(g,i,j)
 for i in range(n-1):
  if not g[i]:link(g,i,i+1)
 if not g[-1]:link(g,n-1,n-2)
 return g
