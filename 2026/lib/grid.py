
class Grid[T]:
  content: list[list[T]]

  def __init__(self, c):
    self.content = [[e for e in r] for r in c]

  def __getitem__(self, x:complex) -> T:
    return self.content[int(x.real)][int(x.imag)]

  def __setitem__(self, x:complex, value:T):
    self.content[int(x.real)][int(x.imag)] = value

  def __repr__(self):
    return '\n'.join(''.join(e for e in r) for r in self.content)

  def size(self):
    return len(self.content) * len(self.content[0])

  def replace(self, cmap):
    for i in range(len(self.content)):
      for j in range(len(self.content[i])):
        self.content[i][j] = cmap.get(self.content[i][j], self.content[i][j])

  def above(self, x:complex) -> T|None:
    if x.real > 0:
      return self[x - 1]
    return None

  def below(self, x:complex) -> T|None:
    if x.real < len(self.content) - 1:
      return self[x + 1]
    return None

  def right(self, x:complex) -> T|None:
    if x.imag < len(self.content[0]) - 1:
      return self[x + 1j]
    return None

  def left(self, x:complex) -> T|None:
    if x.imag > 0:
      return self[x - 1j]
    return None

  def surround(self, x:complex) -> [complex]:
    yield self.above(x)
    yield self.right(x)
    yield self.below(x)
    yield self.left(x)

  def map(self, xs:[complex]) -> [T]:
    return [self[c] for c in xs]

  def clone(self) -> Grid[T]:
    return Grid([[e for e in r] for r in self.content])

  def __iter__(self) -> [complex, T]:
    for i in range(len(self.content)):
      for j in range(len(self.content[i])):
        yield complex(i, j), self.content[i][j]