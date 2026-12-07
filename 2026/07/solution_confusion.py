from lib import af
from dataclasses import dataclass


def plus(a, b):
  return a+b


def div(a, b):
  if type(a) is complex:
    return a / b
  return a // b


def mul(a, b):
  return a * b

def sub(a, b):
  return a - b


ops = {
  '+': plus,
  '/': div,
  '*': mul,
  '-': sub,
}

inverts = {
  '+': '-',
  '-': '+',
  '*': '/',
  '/': '*',
}


def has_or_is_ID(t : int | complex | str | AST):
  if type(t) == str:
    return True
  if type(t) in (int, complex):
    return False
  if type(t) is float:
    print('ERROR: ', t)
  return has_or_is_ID(t.left) or has_or_is_ID(t.right)


def Simplify(anything:int|complex|str|AST) -> int|complex|str|AST:
  if type(anything) == AST:
    return anything.simplify()
  return anything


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

  def identity(self):
    return self.operation == '=' and self.left == self.right

  def make_identity(self):
    assert self.operation == '='
    if type(self.left) == str:
      return (self.left, self.right)

    if type(self.left) in (int, complex):
      # Flip it
      return AST(self.operation, self.right, self.left).make_identity()

    # So we have _some_ ast on the left side.
    # in theory, if the simplification works, each identifier only
    # appears _once_ in the expression. we can recursively pick left
    # or right now.
    assert type(self.left) == AST
    left = self.left.simplify()
    if has_or_is_ID(left.left):
      rearrange = AST(
        '=', left.left, AST(
          inverts[left.operation], self.right, left.right).simplify())
    elif has_or_is_ID(left.right):
      if left.operation == '-':
        rhs = AST('-', left.left, self.right).simplify()
      elif left.operation == '/':
        rhs = AST('/', left.left, self.right).simplify()
      else:
        rhs = AST(inverts[left.operation], self.right, left.left).simplify()
      rearrange = AST('=', left.right, rhs)
    else:
      raise ValueError(f'No identifier found in {left}')
    return rearrange.make_identity()


  def identifier(self):
    assert self.operation == '='
    if type(self.left) == str:
      return (self.left, Simplify(self.right))
    if type(self.right) == str:
      return (self.right, Simplify(self.left))
    return self.simplify().make_identity()

  def replace(self, tok:str, value:ast, both:bool):
    left = self.left
    right = self.right
    if both and type(left) == AST:
      left = left.replace(tok, value, True).simplify()
    if type(right) == AST:
      right = right.replace(tok, value, True).simplify()
    if both and left == tok:
      left = value
    if right == tok:
      right = value
    return AST(self.operation, left, right)

  def multiply(self, num:int|complex) -> AST:
    assert self.operation != '='
    if self.operation in '+-':
      return AST(self.operation,
        AST('*', self.left, num).simplify(),
        AST('*', self.right, num).simplify()).simplify()
    assert self.operation in '*/'
    if type(self.left) in (int, complex):
      return AST(self.operation, self.left * num, self.right).simplify()
    if type(self.right) in (int, complex):
      return AST(self.operation, self.left,
                   ops[self.operation](self.right, num)).simplify()
    return AST('*', num, self.simplify())

  def divide(self, num:int|complex) -> AST:
    assert self.operation != '='
    if self.operation in '+-':
      return AST(self.operation,
        AST('/', self.left, num).simplify(),
        AST('/', self.right, num).simplify()).simplify()
    assert self.operation in '*/'
    if type(self.left) in (int, complex):
      return AST(self.operation, div(self.left, num), self.right).simplify()

    if type(self.right) in (int, complex):
      if self.operation == '*':
        return AST(self.operation, self.left, div(self.right, num)).simplify()
      if self.operation == '/':
        return AST(self.operation, self.left, self.right * num).simplify()
    return AST('/', num, self.simplify())

  def add_only_consume(self, num:int|complex) -> AST|None:
    if self.operation in '*/':
      return None
    if type(self.left) in (int, complex):
      return AST(self.operation, self.left + num, self.right)
    if type(self.right) in (int, complex):
      return AST(self.operation, self.left, self.right + num)
    if type(self.left) == AST:
      if maybe_add := self.left.add_only_consume(num):
        return AST(self.operation, maybe_add, self.right)
    if type(self.right) == AST:
      if maybe_add := self.right.add_only_consume(num):
        return AST(self.operation, self.left, maybe_add)

  def add(self, num:int|complex) -> AST:
    if self.operation in '*/':
      return AST('+', self, num)
    if type(self.left) in (int, complex):
      return AST(self.operation, self.left + num, self.right)
    if type(self.right) in (int, complex):
      return AST(self.operation, self.left, self.right + num)
    if type(self.left) == AST:
      if maybe_add := self.left.add_only_consume(num):
        return AST(self.operation, maybe_add, self.right)
    if type(self.right) == str:
      op = '+' if self.operation == '+' else '-'
      return AST(self.operation, self.left, AST(op, self.right, num))
    return AST(self.operation, self.left, self.right.add(num))

  def simplify(self) -> int | complex | AST:
    op = self.operation
    left = Simplify(self.left)
    right = Simplify(self.right)

    # 1. Constant folding
    if (type(left) in (int, complex)) and (type(right) in(int, complex)):
      return ops[op](left, right)

    # 2. Identity and zero rules
    if op == '+':
      if right in (0, 0j):
        return left
      if left in (0, 0j):
        return right
    elif op == '-':
      if right in (0, 0j):
        return left
      if left == right:
        return 0
    elif op == '*':
      if left in (0, 0j) or right in (0, 0j):
        return 0
      if right in (1, 1.0):
        return left
      if left in (1, 1.0):
        return right
    elif op == '/':
      if left in (0, 0j):
        return 0
      if right in (1, 1.0):
        return left
      if left == right:
        return 1

    # 3. Cancel matching subexpressions
    if op == '-' and isinstance(left, AST) and left.operation in ('+', '-'):
      if left.right == right:
        return left.left
      if left.operation == '+' and left.left == right:
        return left.right
    if op == '+' and isinstance(left, AST) and left.operation == '-' and left.right == right:
      return left.left

    # 4. Combine nested constant offsets on additive chains
    if op in ('+', '-') and isinstance(right, (int, complex)) and isinstance(left, AST):
      delta = right if op == '+' else -right
      if left.operation == '+' and isinstance(left.right, (int, complex)):
        return AST('+', left.left, left.right + delta).simplify()
      if left.operation == '-' and isinstance(left.right, (int, complex)):
        return AST('+', left.left, delta - left.right).simplify()

    # 5. Rearrange '=' with AST on left
    if op == '=' and type(left) == AST:
      if has_or_is_ID(left.left):
        if left.operation in ('+', '-'):
          rhs = AST(inverts[left.operation], right, left.right).simplify()
          return AST('=', left.left, rhs).simplify()
        if left.operation == '*':
          rhs = AST('/', right, left.right).simplify()
          return AST('=', left.left, rhs).simplify()
        if left.operation == '/':
          rhs = AST('*', right, left.right).simplify()
          return AST('=', left.left, rhs).simplify()
      elif has_or_is_ID(left.right):
        if left.operation == '+':
          rhs = AST('-', right, left.left).simplify()
          return AST('=', left.right, rhs).simplify()
        if left.operation == '-':
          rhs = AST('-', left.left, right).simplify()
          return AST('=', left.right, rhs).simplify()
        if left.operation == '*':
          rhs = AST('/', right, left.left).simplify()
          return AST('=', left.right, rhs).simplify()
        if left.operation == '/':
          rhs = AST('/', left.left, right).simplify()
          return AST('=', left.right, rhs).simplify()

    return AST(op, left, right)


expressions = []


for l in af.lines():
  key, _, *rest = l.split(' ')
  if rest[0] == 'at':
    x,y = rest[1].split(',')
    expressions.append(AST('=', key, complex(int(x), int(y))))
  elif rest[0] == 'between':
    expressions.append(AST(
      '=', key, AST('/', AST('+', rest[1], rest[3]), 2)))
  else:
    x,y = rest[0].split(',')
    expressions.append(AST(
      '=', key, AST('+', rest[2], complex(int(x), int(y)))))


def replace_all(exprs, tok, ast, both:bool):
  for e in exprs:
    x = e.replace(tok, ast, both)
    if not x.identity():
      try:
        yield x.simplify()
      except:
        print(f'failed to simplify: {e}  into  {x}')
        raise


def compute(exprs):
  subst = []

  while exprs:
    print(len(exprs))
    exprs = sorted(exprs, key=lambda e: len(str(e)))
    first, *exprs = exprs

    if first.identity():
      print('  Dropping identity')
      pass
    elif name_value := first.identifier():
      name, value = name_value
      if len(exprs) < 300:
        print(first)
        print(f'  its an identifier ... {name} => {value}')
        input()
      exprs = list(replace_all(exprs, name, value, True))
      subst = list(replace_all(subst, name, value, False)) + [first]
    else:
      print('ERROR   ', first)
      input()


  return subst





assigns = compute(expressions)
valuez = {}

huh = ['PRRFB', 'RBVF']
for a in assigns:
  if a.left in ('SHOVEL', 'X'):
    print(a)
  if a.left in huh:
    print(a)
  valuez[a.left] = a.right

#for v in valuez:
  #print(f'{v} => {valuez[v]}')

#foo = AST('=', AST('+', 'X', 5), AST('+', 'Y', 6))
#print(foo)
#print(foo.simplify())