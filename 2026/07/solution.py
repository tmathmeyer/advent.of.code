

from lib import inputs, linalg


def add_eq(sys, pt, crd, others, rhs, coef=linalg.Rat.One()):
  def expand():
    return [(f'{pnt}.{crd}', c) for pnt, c in others]
  terms = [(f'{pt}.{crd}', coef), *expand()]
  sys.addEquation(terms, rhs)


def add_exact(sys, key, x, y):
  add_eq(sys, key, 'x', [], linalg.Rat(x))
  add_eq(sys, key, 'y', [], linalg.Rat(y))


def add_relative(sys, key, rel, x, y):
  add_eq(sys, key, 'x', [[rel, linalg.Rat.NegOne()]], linalg.Rat(x))
  add_eq(sys, key, 'y', [[rel, linalg.Rat.NegOne()]], linalg.Rat(y))


def add_between(sys, key, r1, r2):
  add_eq(sys, key, 'x', [[r1, linalg.Rat.NegOne()], [r2, linalg.Rat.NegOne()]], linalg.Rat.Zero(), linalg.Rat(2))
  add_eq(sys, key, 'y', [[r1, linalg.Rat.NegOne()], [r2, linalg.Rat.NegOne()]], linalg.Rat.Zero(), linalg.Rat(2))



def parse_line(sys, line):
  key, _, *rest = line.split(' ')
  if rest[0] == 'at':
    x,y = rest[1].split(',')
    add_exact(sys, key, int(x), int(y))
  elif rest[0] == 'between':
    add_between(sys, key, rest[1], rest[3])
  else:
    x,y = rest[0].split(',')
    add_relative(sys, key, rest[2], int(x), int(y))


def solve(sys, var):
  x = sys.value(f'{var}.x')
  y = sys.value(f'{var}.y')
  if not x or not y:
    print(f'{var} Not Found!')
    return
  print(f'{var} = {x.num},{y.num}')


syseq = linalg.SysEq()
for line in inputs.lines():
  parse_line(syseq, line)
solve(syseq, 'SHOVEL')
solve(syseq, 'X')




