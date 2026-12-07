from lib import inputs

def en_rc(i, j, s, r):
  return (i+r, j+s), (i+r+s, j+s-r), (i+s, j-r)

def gv(g, xys):
  return ''.join([g[x][y] for x,y in xys])

def air(gs, sq):
  for c in sq:
    for r in c:
      if r < 0 or r >= gs:
        return False
  return True

g = inputs.grid()
ac = 0
nc = 0
gs = len(g)

for i in range(gs):
  for j in range(gs):
    if g[i][j] == '#':
      ms = (gs - max(i, j)) - 1
      for s in range(ms):
        siz = s+1
        for rv in range(0-siz, siz):
          sq = en_rc(i, j, siz, rv)
          if air(gs, sq):
            ha = gv(g, sq)
            if ha == '###':
              if rv == 0:
                ac += 1
              else:
                nc += 1

print(f'aligned squares = {ac}')
print(f'aligned + unaligned squares = {nc+ac}')



