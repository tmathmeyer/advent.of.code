from lib import inputs

grd = {}

def link(a, b):
  if a not in grd:
    grd[a] = set()
  if b not in grd:
    grd[b] = set()
  grd[a].add(b)
  grd[b].add(a)

for l in inputs.lines():
  s,es = l.split('-')
  for e in es.split(','):
    link(int(e), int(s))


corners = [x for x in grd if len(grd[x]) == 2]

def pindown(zz, sm_g_cmx, grd):
  crds = {zz: 0}
  bkpr = {0: zz}
  inserts = [3]
  A,B = grd[zz]
  if A > B and sm_g_cmx:
    crds[B] = 0+1j
    crds[A] = 1
  else:
    crds[A] = 0+1j
    crds[B] = 1
  bkpr[crds[B]] = B
  bkpr[crds[A]] = A
  unp = set(grd.keys())
  unp.remove(zz)
  unp.remove(A)
  unp.remove(B)

  def insert(key, crd):
    #print(f'Adding {key} @ {crd}')
    crds[key] = crd
    bkpr[crd] = key
    inserts[0] += 1

  while len(unp) and inserts[0] != 0:
    nunp,unp = unp,set()
    inserts[0] = 0
    for key in nunp:
      p = list(grd[key] & set(crds.keys()))
      if len(p) == 2:
        c = [crds[pp] for pp in p]
        v = complex(max(c[0].real, c[1].real), max(c[0].imag, c[1].imag))
        insert(key, v)
      elif len(grd[key]) == 4:
        #print(f'Cant add {key}, it has 4 connections')
        # It's a "middle" piece, it needs at least two!
        unp.add(key)
      elif len(p) == 3:
        a,b,c = [crds[pp] for pp in p]
        if a.imag == b.imag:
          insert(key, complex(c.real, a.imag))
        elif a.imag == c.imag:
          insert(key, complex(b.real, a.imag))
        elif b.imag == c.imag:
          insert(key, complex(a.real, c.imag))
        elif a.real == b.real:
          insert(key, complex(a.real, c.imag))
        elif a.real == c.real:
          insert(key, complex(a.real, b.imag))
        elif c.real == b.real:
          insert(key, complex(b.real, a.imag))
      elif len(p) != 1:
        #print(f'Cant add {key}, it doesnt have 1 connections')
        assert len(p) == 0
        # It has no connections already pinned.
        unp.add(key)
      else:
        #print(f'maybe add {key} - conn = {p}')
        cpt = p[0]
        opcn = list(grd[cpt] - set(crds.keys()))
        #print(f'open conns are {opcn} for {cpt}')
        if len(opcn) != 1:
          unp.add(key)
        else:
          # our single connection only has one connection!
          csc = crds[cpt]
          vz = [csc+1, csc+1j]
          if vz[0] not in bkpr:
            insert(key, vz[0])
          else:
            insert(key, vz[1])
  #print(f'uninserted: {unp}')
  return crds, unp

exp = {
  1: 47+30j,
  2: 29+59j,
  3: 56+35j,
}

for i in range(4):
  for f in [True, False]:
    crds, _ = pindown(corners[i], f, grd)
    offsets = set()
    for (N, crd) in exp.items():
      offsets.add(crd - crds[N])
    if len(offsets) == 1:
      # Found the proper offset!
      print(crds[2026] + list(offsets)[0])


def center(gr):
  while len(gr) != 1:
    ng = {}
    rmv = set()
    for x,y in gr.items():
      if len(y) == 4:
        ng[x] = y
      else:
        rmv.add(x)
    for r in rmv:
      for e in gr[r]:
        if e in ng:
          ng[e].remove(r)
    gr = ng
  for i in gr:
    return i

print(f'center node = {center(grd)}')