test = """
┏┓┏━.....┓
┃┃┃┏━.┃┗..
..┃┃┏┛┗━..
...┗┛┏━..┛
┗..┓#┗..━┓
┏..┛┏━.┏┓┃
┃┏┓#┗..┃┃┃
┃┃┃┏...┛┗┛
┃┃┃┃..━━━┓
┗┛┗┛┗━━━━┛
"""
from lib import grid

grid = grid.Grid(test.strip().split('\n'))

print(grid)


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
  return tokens

def expand_dmap():
  DMAP['MMMM'] = ''.join(CMAP.values())
  DMAP['MMMN'] = ['┃', '┗', '┏']
  DMAP['MMNM'] = ['┗', '┛', '━']
  DMAP['MNMM'] = ['┃', '┛', '┓']
  DMAP['NMMM'] = ['━', '┓', '┏']

DMAP = {k:expand_cmap(k) for k in dlist}
expand_dmap()


def get_possible_tokens_at(coord:complex) -> [str|None]:
  global CMAP
  global DMAP
  A,R,B,L = list(grid.surround(coord))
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
  return DMAP[alltok]



def determine_value(coord:complex) -> str|None:
  possible = get_possible_tokens_at(coord)
  if len(possible) == 1:
    return possible[0]
  return None


def run_2_completion(G):
  changes = -1
  while changes != 0:
    changes = 0
    cmap = list(iter(G))
    for coord,value in cmap:
      if value == '.':
        if nv := determine_value(coord):
          G[coord] = nv
          changes += 1
    print('changes = ', changes)
    print(G)
    input()
  return G


grid = run_2_completion(grid)

print(grid)