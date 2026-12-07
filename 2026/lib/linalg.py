

class Rat:
  num: int
  den: int

  @staticmethod
  def Zero():
    return Rat(0)

  @staticmethod
  def One():
    return Rat(1)

  @staticmethod
  def NegOne():
    return Rat(-1)

  def __repr__(self):
    return f'{self.num}/{self.den}'

  def __init__(self, num, den=1):
    if den == 0:
      raise ValueError('Denominator cant be 0')

    if den < 0:
      den *= -1
      num *= -1

    div = Rat.GCD(abs(num), den)
    self.num = num // div
    self.den = den // div

  def __add__(self, o):
    if type(o) is int:
      return self + Rat(o)
    if type(o) is not Rat:
      raise ValueError('Cant add that!')
    return Rat(self.num * o.den + o.num * self.den, self.den * o.den)

  def __sub__(self, o):
    if type(o) is int:
      return self - Rat(o)
    if type(o) is not Rat:
      raise ValueError('Cant sub that!')
    return self + o.negate()

  def __mul__(self, o):
    if type(o) is int:
      return self * Rat(o)
    if type(o) is not Rat:
      raise ValueError('Cant mul that!')
    return Rat(self.num * o.num, self.den * o.den)

  def __truediv__(self, o):
    if type(o) is int:
      return self / Rat(o)
    if type(o) is not Rat:
      raise ValueError('Cant mul that!')
    return Rat(self.num * o.den, self.den * o.num)

  def negate(self):
    return Rat(-1 * self.num, self.den)

  def isZero(self):
    return self.num == 0

  @staticmethod
  def GCD(A, B):
    while B != 0:
      rem = A % B
      A,B = B,rem
    return A


class Affine:
  terms: map[str, Rat]
  const: Rat

  def __init__(self, terms, const):
    self.terms = terms
    self.const = const

  @staticmethod
  def Empty():
    return Affine({}, Rat.Zero())


class SysEq:
  bindings: map[str, Affine]

  def __init__(self):
    self.bindings = {}

  def value(self, var:str) -> Rat | None:
    binding = self.bindings.get(var, None)
    if not binding or len(binding.terms) > 0:
      return None
    return binding.const

  def addEquation(self, terms:list[(str, Rat)], rhs:Rat):
    norm = {}
    for var, coef in terms:
      self._AddCoefficient(norm, var, coef)

    expanded = self._expand(norm)
    remainder = rhs - expanded.const

    if len(expanded.terms) == 0:
      if not remainder.isZero():
        raise ValueError("equation contradicts!")
      return

    var, coef = SysEq._ChooseUnknown(expanded.terms)
    solution = Affine.Empty()
    for (other, otherCoef) in expanded.terms.items():
      if other != var:
        solution.terms[other] = (otherCoef / coef).negate()

    solution.const = remainder / coef
    self._bind(var, solution)

  def _bind(self, var:str, solution:Affine):
    for boundAff in self.bindings.values():
      if coef := boundAff.terms.get(var, None):
        del boundAff.terms[var]
        boundAff.const = boundAff.const + coef * solution.const
        for (other, otherCoef) in solution.terms.items():
          SysEq._AddCoefficient(boundAff.terms, other, coef * otherCoef)
    self.bindings[var] = solution

  def _expand(self, terms:map[str, Rat]) -> Affine:
    expanded = Affine.Empty()
    for var, coef in terms.items():
      binding = self.bindings.get(var, None)
      if binding is None:
        self._AddCoefficient(expanded.terms, var, coef)
      else:
        expanded.const = expanded.const + coef * binding.const
        for affVar, affCoef in binding.terms.items():
          self._AddCoefficient(expanded.terms, affVar, coef * affCoef)
    return expanded

  @staticmethod
  def _AddCoefficient(terms:map[str,Rat], var:str, coef:Rat):
    nextVar = terms.get(var, Rat.Zero()) + coef
    if nextVar.isZero():
      del terms[var]
    else:
      terms[var] = nextVar

  @staticmethod
  def _ChooseUnknown(terms:map[str,Rat]) -> (str, Rat):
    chosen = None
    for (name,value) in terms.items():
      chosen = (name, value)
      if value.den == 1 and value.num in (1, -1):
        break
    if chosen is None:
      raise ValueError('bad equation')
    return chosen
