from lib import af

coords = {}
ops = set()


for l in af.lines():
  key, _, *rest = l.split(' ')
  if rest[0] == 'at':
    x,y = rest[1].split(',')
    coords[key] = complex(int(x), int(y))
  elif rest[0] == 'between':
    ops.add((key, (rest[1], rest[3]), '(a+b)/2', (), lambda a,b: (a+b) / 2))
    ops.add((rest[1], (key, rest[3]), '2*a-b', (), lambda a,b: 2*a - b))
    ops.add((rest[3], (key, rest[1]), '2*a-b', (), lambda a,b: 2*a - b))
  else:
    x,y = rest[0].split(',')
    c = complex(int(x), int(y))
    nc = -c
    ops.add((key, (rest[2],), f'+{c}', (c,), lambda a,b: a+b))
    ops.add((rest[2], (key,), f'+{nc}', (-nc,), lambda a,b: a+b))


def satisfiable(r):
  if all([q in coords for q in r]):
    return [coords[q] for q in r]
  return None

def partial(r):
  for i,q in enumerate(r):
    if q in coords:
      return (i, q, coords[q])
  return None


additions = -1
while additions != 0:
  ivops = set()
  print(additions)
  additions = 0
  for k,r,OP,cns,l in ops:
    if k in coords:
      additions += 1
    elif bound := satisfiable(r):
      coords[k] = l(*bound, *cns)
      additions += 1
    elif rebinding := partial(r):
      idx,rb,cr = rebinding
      ivops.add((k,r,OP,cns,l))
    else:
      ivops.add((k,r,OP,cns,l))
  ops = ivops


def compute(fornode:str):
  








opmaps = {}
for k,r,OP,cns,l in ops:
  if k not in opmaps:
    opmaps[k] = []
  opmaps[k].append((r, OP, cns, l))


def collapse(C):
  old_maps = opmaps[C]
  for (R, OP, CNS, L) in old_maps:
    print(R, OP, CNS)
    for r in R:
      for op in opmaps[r]:
        print(f'  {op}')
    





collapse('X')

'''
deps = set()
query = set(['X'])

while len(query):
  query, loopq = set(), query
  for q in loopq:
    print(f'QUERYING {q}')
    deps.add(q)
    found = False
    for (k,r,OP,cns,_) in ops:
      if k == q:
        print(f'{k} = {OP} ({r}, ({cns}))')
        found = True
        for R in r:
          if (R not in deps) and (R not in query) and (R not in loopq):
            query.add(R)
    if not found:
      print(coords.get(q, None))
    print()
    input()
'''


'''
instr = {}
coords = {}
unmarked = set()

for l in af.lines():
  key, _, *rest = l.split(' ')
  if rest[0] == 'at':
    x,y = rest[1].split(',')
    coords[key] = complex(int(x), int(y))
    instr[key] = ('@', coords[key])
  elif rest[0] == 'between':
    instr[key] = ('%', rest[1], rest[3])
    unmarked.add(key)
  else:
    x,y = rest[0].split(',')
    instr[key] = ('&', rest[2], complex(int(x), int(y)))
    unmarked.add(key)

def backprop(key):
  solve_order = []
  unsatisfied = set([key])
  ordered = set()

  while unsatisfied:
    unsatisfied, loop = [], unsatisfied
    for sat in loop:
      cat = instr[sat]
      print(f'{sat}   .   {cat}')
      if sat in coords:
        ordered.add(sat)
        # do not add to solve_order!
      elif sat in ordered:
        pass
      elif cat[0] == '%':
        unsatisfied += [cat[1], cat[2]]
        ordered.add(sat)
        solve_order.append(sat)
        #print(f'{sat} => {[cat[1], cat[2]]}')
      elif cat[0] == '&':
        unsatisfied.append(cat[1])
        ordered.add(sat)
        solve_order.append(sat)
        #print(f'{sat} => {[cat[1]]}')


  for sat in solve_order[::-1]:
    cat = instr[sat]
    if cat[0] == '%':
      coords[sat] = (coords[cat[1]] + coords[cat[2]]) / 2
      unmarked.remove(sat)
      #print(f'{cat}   =>   {coords[sat]}')
    if cat[0] == '&':
      coords[sat] = (coords[cat[1]] + cat[2])
      unmarked.remove(sat)
      #print(f'{cat}   =>   {coords[sat]}')

  return coords[key]

print('SHOVEL = ', backprop('SHOVEL'))
print()

# Prune loop
prunes = -1
while prunes != 0:
  prunes = 0
  umk = set(unmarked)
  for sat in umk:
    cat = instr[sat]
    if cat[0] == '&':
      if cat[1] not in coords:
        prunes += 1
        unmarked.remove(sat)
    if cat[0] == '%':
      if cat[1] not in coords or cat[2] not in coords:
        prunes += 1
        unmarked.remove(sat)


while len(unmarked):
  x = next(iter(unmarked))
  print(x)
  backprop(x)
  print(len(coords))
  input()



'''