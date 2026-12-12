import collections
import heapq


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

  def __hash__(self):
    return hash(str(self))

  def __eq__(self, o):
    if type(o) is not Grid:
      return False
    return str(o) == str(self)

  def width(self):
    return len(self.content[0])

  def height(self):
    return len(self.content)

  def size(self):
    return len(self.content) * len(self.content[0])

  def replace(self, cmap):
    for i in range(len(self.content)):
      for j in range(len(self.content[i])):
        self.content[i][j] = cmap.get(self.content[i][j], self.content[i][j])
    return self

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

  def surround(self, x:complex) -> [(T, complex)]:
    yield self.above(x)
    yield self.right(x)
    yield self.below(x)
    yield self.left(x)

  def adjacencies(self, x:complex) -> [complex]:
    if x.real > 0:
      yield x - 1
    if x.imag < len(self.content[0]) - 1:
      yield x + 1j
    if x.real < len(self.content) - 1:
      yield x + 1
    if x.imag > 0:
      yield x - 1j

  def map(self, xs:[complex]) -> [T]:
    return [self[c] for c in xs]

  def clone(self) -> Grid[T]:
    return Grid([[e for e in r] for r in self.content])

  def __iter__(self) -> [complex, T]:
    for i in range(len(self.content)):
      for j in range(len(self.content[i])):
        yield complex(i, j), self.content[i][j]

  def find(self, search:T) -> [complex]:
    for cx, v in self:
      if v == search:
        yield cx

  def bfs(self, start:complex, end:T, wall:set[T]) -> [complex]|None:
    visited = {start:None}
    pending = [start]

    def __walkback(V, F):
      while F:
        yield F
        F = V.get(F, None)

    while pending:
      pending,loop = [],pending
      for each in loop:
        for arbl in self.adjacencies(each):
          arbl_value = self[arbl]
          if arbl_value == end:
            return list(__walkback(visited, each))
          if arbl_value not in wall and arbl not in visited:
            pending.append(arbl)
            visited[arbl] = each
    return None

  def distance_map(self, starts:[complex], wall:set[T]) -> [(complex, int)]:
    visited = {start for start in starts}
    pending = [(start, 0) for start in starts]
    for start in starts:
      yield (start, 0)
    while pending:
      loop,pending = pending,[]
      for each,distance in loop:
        for arbl in self.adjacencies(each):
          arbl_value = self[arbl]
          if arbl_value not in wall and arbl not in visited:
            pending.append((arbl, distance+1))
            visited.add(arbl)
            yield (arbl, distance+1)


class JitGrid(collections.defaultdict):
  def __init__(self, fn):
    super().__init__()
    self.fn = fn

  def __missing__(self, key):
    val = list(self.fn(key))
    self[key] = val
    return val

  def explore(self, start:complex) -> [complex,int]:
    # gives pars of (coord, dist-from-start-to-coord)
    seen = set()
    queue = [(0, (start.real, start.imag))]

    while len(queue) > 0:
      dist, current = heapq.heappop(queue)
      value = complex(*current)
      if value in seen:
        continue
      seen.add(value)
      if value != start:
        yield value,dist
      for neighbor,away in self[value]:
        nei_key = (neighbor.real, neighbor.imag)
        if nei_key in seen:
          continue
        heapq.heappush(queue, (dist+away, nei_key))

