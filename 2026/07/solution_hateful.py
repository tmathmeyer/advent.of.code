from dataclasses import dataclass, field
from lib import af

Node = int | complex | str | "AST"


def _is_zero(val: Node) -> bool:
  return isinstance(val, (int, complex)) and val == 0


def _is_one(val: Node) -> bool:
  return isinstance(val, (int, complex)) and val == 1


def _num_add(a: int | complex, b: int | complex) -> int | complex:
  res = a + b
  if isinstance(res, complex) and res.imag == 0:
    return int(res.real) if res.real.is_integer() else res.real
  return res


def _num_mul(a: int | complex, b: int | complex) -> int | complex:
  res = a * b
  if isinstance(res, complex) and res.imag == 0:
    return int(res.real) if res.real.is_integer() else res.real
  return res


def _canonical_key(node: Node) -> tuple:
  if isinstance(node, int):
    return ("int", node)
  if isinstance(node, float):
    return ("int", int(node)) if node.is_integer() else ("float", node)
  if isinstance(node, complex):
    if node.imag == 0:
      return _canonical_key(node.real)
    return ("complex", node.real, node.imag)
  if isinstance(node, str):
    return ("str", node)
  if isinstance(node, AST):
    child_keys = [_canonical_key(c) for c in node.children]
    if node.operation in {"+", "*"}:
      child_keys.sort()
    return ("ast", node.operation, tuple(child_keys))
  return ("other", repr(node))


@dataclass
class AST:
  operation: str
  children: list[Node] = field(default_factory=list)

  def __post_init__(self):
    if self.operation not in {"+", "-", "*", "/"}:
      raise ValueError(f"Unsupported operation: {self.operation!r}")

  def __repr__(self) -> str:
    if self.operation == "-" and len(self.children) == 1:
      return f"(-{self.children[0]})"
    sep = f" {self.operation} "
    return f"({sep.join(str(c) for c in self.children)})"

  def __eq__(self, other: object) -> bool:
    if not isinstance(other, AST):
      return False
    return self.operation == other.operation and self.children == other.children

  def __hash__(self) -> int:
    return hash((self.operation, tuple(self.children)))

  def ContainsVar(self, var: str) -> bool:
    for child in self.children:
      if child == var:
        return True
      if isinstance(child, AST) and child.ContainsVar(var):
        return True
    return False

  def Replace(self, var: str, expr: Node) -> Node:
    return AST(
        self.operation,
        [
            expr if child == var else (child.Replace(var, expr) if isinstance(child, AST) else child)
            for child in self.children
        ],
    )

  def simplify(self) -> Node:
    op = self.operation
    kids = [c.simplify() if isinstance(c, AST) else c for c in self.children]

    if op in {"+", "*"}:
      return self._simplify_associative(op, kids)
    if op == "-":
      return self._simplify_sub(kids)
    if op == "/":
      return self._simplify_div(kids)
    return AST(op, kids)

  def _simplify_associative(self, op: str, kids: list[Node]) -> Node:
    identity = 0 if op == "+" else 1
    flat: list[Node] = []
    for k in kids:
      if isinstance(k, AST) and k.operation == op:
        flat.extend(k.children)
      else:
        flat.append(k)

    if op == "*":
      for k in flat:
        if _is_zero(k):
          return 0

    num_acc: int | complex = identity
    counts: dict[Node, int] = {}
    order: list[Node] = []

    for k in flat:
      if isinstance(k, (int, complex)):
        if _is_zero(k) and op == "+":
          continue
        if _is_one(k) and op == "*":
          continue
        num_acc = _num_add(num_acc, k) if op == "+" else _num_mul(num_acc, k)
      else:
        if k not in counts:
          counts[k] = 0
          order.append(k)
        counts[k] += 1

    terms: list[Node] = []
    for term in order:
      cnt = counts[term]
      if op == "+":
        terms.append(term if cnt == 1 else AST("*", [cnt, term]).simplify())
      else:
        terms.append(term if cnt == 1 else AST("*", [term] * cnt))

    if op == "+":
      if not _is_zero(num_acc):
        terms.append(num_acc)
      if not terms:
        return 0
      return terms[0] if len(terms) == 1 else AST("+", terms)

    if _is_zero(num_acc):
      return 0
    if not _is_one(num_acc):
      terms.insert(0, num_acc)
    if not terms:
      return 1
    return terms[0] if len(terms) == 1 else AST("*", terms)

  def _simplify_sub(self, kids: list[Node]) -> Node:
    if len(kids) == 1:
      x = kids[0]
      if _is_zero(x):
        return 0
      if isinstance(x, (int, complex)):
        return -x
      if isinstance(x, AST) and x.operation == "-":
        if len(x.children) == 1:
          return x.children[0]
      return AST("-", [x])

    head = kids[0]
    neg_tail: list[Node] = []
    for sub in kids[1:]:
      if _is_zero(sub):
        continue
      if isinstance(sub, (int, complex)):
        neg_tail.append(-sub)
      elif isinstance(sub, AST) and sub.operation == "-" and len(sub.children) == 1:
        neg_tail.append(sub.children[0])
      else:
        neg_tail.append(AST("-", [sub]))

    if not neg_tail:
      return head
    return AST("+", [head, *neg_tail]).simplify()

  def _simplify_div(self, kids: list[Node]) -> Node:
    if len(kids) != 2:
      raise ValueError("Division requires exactly two operands")
    num, den = kids
    if _is_zero(den):
      raise ZeroDivisionError("Division by zero in AST")
    if _is_zero(num):
      return 0
    if _is_one(den):
      return num
    if num == den:
      return 1
    if isinstance(num, (int, complex)) and isinstance(den, (int, complex)):
      if isinstance(num, int) and isinstance(den, int) and num % den == 0:
        return num // den
      quot = num / den
      if isinstance(quot, float) and quot.is_integer():
        return int(quot)
      return quot
    return AST("/", [num, den])


def get_variables(thing: Node) -> set[str]:
  if isinstance(thing, str):
    return {thing}
  if isinstance(thing, (int, complex)):
    return set()
  result: set[str] = set()
  for child in thing.children:
    result |= get_variables(child)
  return result


def replace_in(target: Node, key: Node, value: Node) -> Node:
  if target == key:
    return value
  if isinstance(target, AST):
    return AST(
        target.operation,
        [replace_in(child, key, value) for child in target.children],
    )
  return target


equivalencies: list[tuple[str, Node]] = []
for line in af.lines():
  parts = line.strip().split(" ")
  if len(parts) < 3:
    continue
  key, _, *rest = parts
  if rest[0] == "at":
    x, y = rest[1].split(",")
    equivalencies.append((key, complex(int(x), int(y))))
  elif rest[0] == "between":
    equivalencies.append((key, AST("/", [AST("+", [rest[1], rest[3]]), 2])))
    equivalencies.append((rest[1], AST("-", [AST("*", [key, 2]), rest[3]])))
    equivalencies.append((rest[3], AST("-", [AST("*", [key, 2]), rest[1]])))
  else:
    x, y = rest[0].split(",")
    equivalencies.append((key, AST("+", [rest[2], complex(int(x), int(y))])))
    equivalencies.append((rest[2], AST("-", [key, complex(int(x), int(y))])))

equimap: dict[str, set[Node]] = {}
for k, v in equivalencies:
  equimap.setdefault(k, set()).add(v)


def values_or_coords(values: set[Node], identity: str) -> tuple[complex | None, list[Node]]:
  other: list[Node] = []
  for value in values:
    if isinstance(value, complex):
      return value, []
    if value != identity:
      other.append(value)
  return None, other


def expand_expression_set(exprs: set[Node], name: str, values: list[Node]):
  seen: set[tuple] = set()
  for expr in exprs:
    if not isinstance(expr, AST) or not expr.ContainsVar(name):
      key = _canonical_key(expr)
      if key not in seen:
        seen.add(key)
        yield expr
    else:
      for val in values:
        if isinstance(val, AST) and val.ContainsVar(name):
          continue
        reduced = expr.Replace(name, val)
        if isinstance(reduced, AST):
          reduced = reduced.simplify()
        key = _canonical_key(reduced)
        if key not in seen:
          seen.add(key)
          yield reduced


def expand_expression_map(
    exprs: dict[str, set[Node]], name: str, values: list[Node]
) -> dict[str, set[Node]]:
  new_exprs: dict[str, set[Node]] = {}
  for k, exprs_set in exprs.items():
    if k != name:
      new_exprs[k] = set(expand_expression_set(exprs_set, name, values))
  return new_exprs


def compute(exprs: dict[str, set[Node]]):
  subst: list[tuple[str, complex]] = []
  while exprs:
    print(len(exprs))
    name = next(iter(exprs))
    #print(name)
    values = exprs.pop(name)
    #print(values)
    coord, filtered_values = values_or_coords(values, name)

    if coord is not None:
      print(f"Setting {name} -> {coord}")
      subst.append((name, coord))
    else:
      exprs = expand_expression_map(exprs, name, filtered_values)
      #print(name in exprs)
      #if exprs:
      #  print(next(iter(exprs)))
  return subst


compute(equimap)
