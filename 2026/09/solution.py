from lib import inputs

grid = inputs.grid()
grid.replace({
  '|': '┃',
  '-': '━',
  '7': '┓',
  'L': '┗',
  'J': '┛',
  'F': '┏'
})

def can_connect(v, must) -> str|None:
  if v in [None, '#']:
    return 'N'
  if v == '.':
    return 'M'
  if v in must:
    return 'D'
  return 'N'


CMAP = {
  'DDNN':'┗',
  'DNDN': '┃',
  'DNND': '┛',
  'NDDN': '┏',
  'NDND': '━',
  'NNDD': '┓',
}

dlist = [
  'DMMN', 'DMNM', 'DNMM',
  'MDMN', 'MDNM', 'NDMM',
  'MMDN', 'MNDM', 'NMDM',
  'MMND', 'MNMD', 'NMMD',
  'DMMM', 'MDMM', 'MMDM', 'MMMD',
]

def expand_cmap(s):
  ms = [i for i, ltr in enumerate(s) if ltr == 'M']
  s = s.replace('M', 'N')
  tokens = []
  for i in ms:
    repl = s[:i] + 'D' + s[i+1:]
    tokens.append(CMAP[repl])
  return set(tokens)

def expand_dmap():
  DMAP['MMMM'] = set(''.join(CMAP.values()))
  DMAP['MMMN'] = set(['┃', '┗', '┏'])
  DMAP['MMNM'] = set(['┗', '┛', '━'])
  DMAP['MNMM'] = set(['┃', '┛', '┓'])
  DMAP['NMMM'] = set(['━', '┓', '┏'])

DMAP = {k:expand_cmap(k) for k in dlist}
expand_dmap()

CNBMAP = {}

def get_possible_tokens_at(G, coord:complex) -> [str|None]:
  global CMAP
  global DMAP
  A,R,B,L = list(G.surround(coord))
  a = can_connect(A, '┃┏┓')
  r = can_connect(R, '━┛┓')
  b = can_connect(B, '┃┛┗')
  l = can_connect(L, '━┏┗')
  dnonly = ''.join(('D' if c == 'D' else 'N') for c in [a, r, b, l])
  if dnonly in CMAP:
    return CMAP[dnonly]

  msasds = ''.join(('D' if c != 'N' else 'N') for c in [a, r, b, l])
  if msasds in CMAP:
    return CMAP[msasds]

  alltok = ''.join([a, r, b, l])
  return DMAP.get(alltok, set()) - CNBMAP.get(coord, set())



def determine_value(G, coord:complex) -> str|None:
  possible = get_possible_tokens_at(G, coord)
  if len(possible) == 1:
    return list(possible)[0]
  return None


def score(G):
  base = {'┃':2, '━':3, '┏':5, '┓':7, '┗':11, '┛':13, '#':0, '.':0}
  score = 0
  for c,v in G:
    pf = 1 + c.real + 1000*c.imag
    score += pf * base[v]
  return int(score)


def run_2_completion(G):
  changes = -1
  while changes != 0:
    changes = 0
    cmap = list(iter(G))
    for coord,value in cmap:
      if value == '.':
        if nv := determine_value(G, coord):
          G[coord] = nv
          changes += 1
  return G


grid = run_2_completion(grid)
print('score without full loop =', score(grid))
print(grid)

gridsize = grid.size()
for _, value in grid:
  if value == '#':
    gridsize -= 1


# +1j = right, -1j = left, +1 = down, -1 = up
CW_START = {
  '┏': 1j,
  '┓': 1,
  '┛': -1j,
  '┗': -1,
  '━': 1j,
  '┃': 1,
}

TRANSITIONS = {
  ('┏', -1): 1j,
  ('┏', -1j): 1,
  ('┓', -1): -1j,
  ('┓', 1j): 1,
  ('┛', 1): -1j,
  ('┛', 1j): -1,
  ('┗', 1): 1j,
  ('┗', -1j): -1,
  ('━', 1j): 1j,
  ('━', -1j): -1j,
  ('┃', 1): 1,
  ('┃', -1): -1,
}


def moveby(token: str, pdir: complex) -> complex | None:
  if token in '.#' or not token:
    return None
  if pdir == 0:
    return CW_START.get(token)
  return TRANSITIONS.get((token, pdir))


def moveby(token: str, pdir: complex) -> complex | None:
  if token in '.#' or not token:
    return None
  if pdir == 0:
    return CW_START.get(token)
  return TRANSITIONS.get((token, pdir))


def find_loop_at(G, coord):
  global DEBUG
  start = coord
  pdir = 0
  token = G[coord]
  length = 0
  while token != '.':
    length += 1
    pdir = moveby(token, pdir)
    if pdir is None:
      return None
    coord += pdir
    token = G[coord]
    if coord == start:
      return length
  return None


def really_determine_value(G, coord:complex) -> str|None:
  consider = get_possible_tokens_at(G, coord)
  possible = []
  for tok in consider:
    copy = grid.clone()
    copy[coord] = tok
    copy = run_2_completion(copy)
    if looplen := find_loop_at(copy, coord):
      if coord not in CNBMAP:
        CNBMAP[coord] = set()
      CNBMAP[coord].add(tok)
      if looplen == gridsize:
        return tok
    else:
      possible.append(tok)

  if len(possible) == 1:
    G[coord] = possible[0]
    run_2_completion(G)
    return possible[0]
  return None


changes = -1
while changes != 0:
  changes = 0
  cmap = list(iter(grid))
  x = 0
  for coord,value in cmap:
    if value == '.' and grid[coord] == '.':
      if x % 100 == 0:
        print(f'checking cell #{x}')
      x += 1

      if nv := really_determine_value(grid, coord):
        grid[coord] = nv
        changes += 1



print('score with full loop =', score(grid))
print(grid)