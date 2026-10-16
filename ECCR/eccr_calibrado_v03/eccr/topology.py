import math
def link(g,a,b):
 if a!=b:g[a].add(b);g[b].add(a)
def build(kind,n,p,mods,pout,rng):
 g=[set() for _ in range(n)]
 if kind=="grid":
  w=math.ceil(math.sqrt(n))
  for i in range(n):
   if i+1<n and i%w<w-1:link(g,i,i+1)
   if i+w<n:link(g,i,i+w)
 else:
  lab=[min(mods-1,i*mods//n) for i in range(n)]
  for i in range(n):
   for j in range(i+1,n):
    q=p if kind=="random" or lab[i]==lab[j] else pout
    if rng.random()<q:link(g,i,j)
 for i in range(n-1):
  if not g[i]:link(g,i,i+1)
 if not g[-1]:link(g,n-1,n-2)
 return g
