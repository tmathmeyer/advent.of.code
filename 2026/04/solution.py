from lib import af


def combine(aa, bb):
  for a,b in zip(aa,bb):
    if a == b:
      yield a
    elif a == '?':
      yield b
    elif b == '?':
      yield a
    else:
      raise ValueError('Incompatible')

def collapse(strs):
  base = ''.ljust(len(strs[0]), '?')
  for s in strs:
    try:
      base = ''.join(combine(base, s))
    except:
      return None
  return base

def split(s, n):
  return [s[x*n:x*n+n].ljust(n, '?') for x in range(len(s) // n + 1)]


tl = 0
for line in af.lines():
  for i in range(1, len(line)+1):
    if v := collapse(split(line, i)):
      print(f'{line} ==> {v}  ({len(v)})')
      tl += len(v)
      break

print(tl)