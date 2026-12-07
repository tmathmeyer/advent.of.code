from lib import af
from dataclasses import dataclass


'''
relations = {}

def add_relation(a, *r):
  for rr in r:
    if a not in relations:
      relations[a] = set()
    if rr not in relations:
      relations[rr] = set()
    relations[a].add(rr)
    relations[rr].add(a)
  if len(list(r)):
    add_relation(*r)

queue = set(['X'])
lines = set()
visited = set()

while len(queue):
  itr,queue = queue,set()
  for each in itr:
    if each not in visited:
      visited.add(each)
      queue.update(relations[each])

for e in visited:
  lines.update(linez[e])



print(len(visited))
print(len(lines))
'''


@dataclass
class AST:
  operation: str
  left: int | complex | str | AST
  right: int | complex | str | AST

  def __repr__(self):
    return f'({self.left} {self.operation} {self.right})'

  def __eq__(self, other):
    if type(other) != AST:
      return False
    if other.operation != self.operation:
      return False
    return (other.left == self.left) and (other.right == self.right)

  def __hash__(self):
    return hash(str(self))

  def simplify(self) -> AST | int | complex | str:
    return self

equivalencies = []
for l in af.lines():
  key, _, *rest = l.split(' ')
  if rest[0] == 'at':
    x,y = rest[1].split(',')
    equivalencies.append((key, complex(int(x), int(y))))
  elif rest[0] == 'between':
    equivalencies.append((key, AST('/', AST('+', rest[1], rest[3]), 2)))
    equivalencies.append((rest[1], AST('-', AST('*', key, 2), rest[3])))
    equivalencies.append((rest[1], AST('-', AST('*', key, 2), rest[3])))
  else:
    x,y = rest[0].split(',')
    equivalencies.append((key, AST('+', rest[2], complex(int(x), int(y)))))
    equivalencies.append((rest[2], AST('-', key, complex(int(x), int(y)))))


equimap = {}
for Key,Value in equivalencies:
  if Key not in equimap:
    equimap[Key] = set()
  equimap[Key].add(Value)


def has_non_ast_repr(K):
  for rep in equimap[K]:
    if type(rep) != AST:
      return True
  return False

def get_variables(thing:AST|str|int|complex):
  if type(thing) == str:
    return set([thing])
  if type(thing) in (int, complex):
    return set()
  return get_variables(thing.left) | get_variables(thing.right)


def replace_in(target, key, value):
  if target == key:
    return value
  if type(target) == AST:
    return AST(target.operation,
               replace_in(target.left, key, value),
               replace_in(target.right, key, value))
  return target


def search(KEY):
  while len(equimap[KEY]) and not has_non_ast_repr(KEY):
    equimap[KEY], old = set(), equimap[KEY]
    for ast_repr in old:
      print(ast_repr)
      for var in get_variables(ast_repr):
        for expr in equimap[var]:
          nexpr = replace_in(ast_repr, var, expr).simplify()
          equimap[KEY].add(nexpr)
    input()


search('X')