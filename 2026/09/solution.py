from lib import inputs
import functools

grid = inputs.grid()
grid.replace({
  '|': '┃',
  '-': '━',
  '7': '┓',
  'L': '┗',
  'J': '┛',
  'F': '┏'
})

print(grid)
print()

def can_connect(v, must) -> str|None:
  if v in [None, '#']:
    return None
  if v == '.':
    return 'M'
  if v in must:
    return 'D'
  return None

def count_dmn(values:[str]) -> (int, int, int):
  d,m = 0,0
  for v in values:
    if v == 'D':
      d += 1
    elif v == 'M':
      m += 1
  return d,m,(len(values) - (d+m))


def strip_m(arr):
  for x in arr:
    if x == 'M':
      yield None
    else:
      yield x


def determine_value(coord:complex) -> str|None:
  A,R,B,L = list(grid.surround(coord))
  a = can_connect(A, '┃┏┓')
  b = can_connect(B, '┃┛┗')
  r = can_connect(R, '━┛┓')
  l = can_connect(L, '━┏┗')
  d,m,n = count_dmn([a,r,b,l])
  #print(a, r, b, l)
  #print(d, m, n)
  #print()

  assert d+m > 1 # Must have at least two connections
  if d == 2:
    a,r,b,l = strip_m([a, r, b, l])

  if 2 in (d+m, d):
    if a and r:
      return '┗'
    if a and b:
      return '┃'
    if a and l:
      return '┛'
    if r and b:
      return '┏'
    if r and l:
      return '━'
    if b and l:
      return '┓'

  return None


def score():
  base = {'┃':2, '━':3, '┏':5, '┓':7, '┗':11, '┛':13, '#':0, '.':0}
  score = 0
  for c,v in grid:
    pf = 1 + c.real + 1000*c.imag
    score += pf * base[v]
  return int(score)




changes = -1
while changes != 0:
  changes = 0
  cmap = list(iter(grid))
  for coord,value in cmap:
    if value == '.':
      if nv := determine_value(coord):
        grid[coord] = nv
        changes += 1
  #print(grid)
  #input()


print('score without full loop =', score())
print(grid)

gridsize = grid.size()
for _, value in grid:
  if value == '#':
    gridsize -= 1


def get_possible_tokens_at(coord:complex) -> [str|None]:
  A,R,B,L = list(grid.surround(coord))
  a = can_connect(A, '┃┏┓')
  r = can_connect(R, '━┛┓')
  b = can_connect(B, '┃┛┗')
  l = can_connect(L, '━┏┗')
  dnonly = ''.join(('D' if c == 'D' else 'N') for c in [a, r, b, l])

  cmap = {
    'DDNN':'┗',
    'DNDD': '┃',
    'DNND': '┛',
    'NDDN': '┏',
    'NDND': '━',
    'NNDD': '┓',
  }
  if dnonly in cmap:
    return cmap[dnonly]


def really_determine_value(coord:complex) -> str|None:
  A,R,B,L = list(grid.surround(coord))
  a = can_connect(A, '┃┏┓')
  b = can_connect(B, '┃┛┗')
  r = can_connect(R, '━┛┓')
  l = can_connect(L, '━┏┗')
  d,m,n = count_dmn([a,r,b,l])

  #print(a, r, b, l)
  #print(d, m, n)
  #print()



changes = -1
while changes != 0:
  changes = 0
  cmap = list(iter(grid))
  for coord,value in cmap:
    if value == '.':
      if nv := really_determine_value(coord):
        grid[coord] = nv
        changes += 1
      print(grid)
      input()

