from lib import inputs
import math


cm = {i:c for (c,i) in enumerate('roygbv')}
for line in inputs.lines():
  i = 'r'
  s = 0
  cn = {i:0 for i in 'roygbv'}
  for c in line:
    cn[c] += 1
    v = ((cm[c] - cm[i]) % 6) or 6
    # print(f'{i} => {c} :: {v}')
    i = c
    s += v
  ls = 0
  f = 'r'
  # print(f'{line} => {cn}')
  for c in 'rvbgyo':
    x = cn[c]
    if f == c:
      # print(f"adding {x} {c}'s")
      ls += 6 * x
    elif x != 0:
      zz = ((cm[c] - cm[f]) % 6)
      ls += zz
      # print(f"adding {x-1} {c}'s and a gap of {zz}")
      ls += 6 * (x - 1)
      f = c

  print(f'max => {ls}')
  print(f'ordered => {s}')




