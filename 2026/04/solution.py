from lib import inputs


def combine(aa, bb):
  for a,b in zip(aa,bb):
    if a in (b, '?'):
      yield b
    elif b == '?':
      yield a
    else:
      yield 'XX'

def collapse(strs, n):
  base = ''.ljust(n, '?')
  for s in strs:
    base = ''.join(combine(base, s))
    if len(base) != len(s):
      return None
  return base

def split(s, n):
  for x in range(len(s) // n + 1):
    yield s[x*n:x*n+n].ljust(n, '?')


tl = 0
longline = ''
for line in inputs.lines():
  longline += line
  for i in range(1, len(line)+1):
    if v := collapse(split(line, i), i):
      tl += len(v)
      break

for i in range(1, len(longline)+1):
  if v := collapse(split(longline, i), i):
    print(f'as one barcode, length = {len(v)}')
    break

print(f'as separate barcodes, sum = {tl}')