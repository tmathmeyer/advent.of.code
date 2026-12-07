from lib import inputs
import math

n = [(0, 0)] * 1000
for line in inputs.lines():
  n[int(line)] = (n[int(line)][0]+1, int(line))
n = [(a,b) for (a,b) in n if a != 0]
n = sorted(n, key=lambda e: e[0])
m = n[-3:]
l = n[:3]
print('most common: ', math.prod(e[1] for e in m))
print('least common: ', math.prod(e[1] for e in l))
