from lib import inputs
from lib import grid
import dataclasses
import collections


def ComputeScores(g:grid.Grid):
  w, h = g.width(), g.height()
  walls = {'#'}
  boundary = set()

  for x in range(w):
    if g[0 + x*1j] not in walls:
      boundary.add(0 + x*1j)
    if g[(h - 1) + x*1j] not in walls:
      boundary.add((h - 1) + x*1j)
  for y in range(h):
    if g[y + 0j] not in walls:
      boundary.add(y + 0j)
    if g[y + (w - 1)*1j] not in walls:
      boundary.add(y + (w - 1)*1j)

  scorez = collections.defaultdict(list)
  for start in boundary:
    dist_map = dict(g.distance_map([start], walls))
    for end, dist in dist_map.items():
      if start != end and end in boundary:
        scorez[start].append((end, dist))

  return dict(scorez)


@dataclasses.dataclass
class Room:
  recursive: grid.Grid|None = None
  mundane: grid.Grid|None = None
  bestpaths: list[(int, map)]|None = None
  roomsize: int = 0 # The maps are all square, so whatever

  def __repr__(self):
    bar = '-' * self.recursive.width()
    return f'{bar}\n{self.recursive}\n{bar}\n{self.mundane}\n{bar}\n\n'

  def Append(self, g:grid.Grid) -> Room:
    if self.recursive is None:
      assert self.mundane is None
      assert self.bestpaths is None
      return Room(g)
    if self.mundane is None:
      assert self.recursive is not None
      assert self.bestpaths is None
      scores = ComputeScores(g)
      roomsize = g.width()
      assert roomsize == g.height()
      assert roomsize == self.recursive.width()
      return Room(self.recursive, g, [(roomsize, scores)], roomsize)
    raise ValueError('state fucked')

  def ComputeRecursivePaths(self, N, roomz:map[str, Room], depth:int):
    mapsize, distmap = self.bestpaths[depth]
    #print(f'{mapsize=}')

    openings = set()
    for coord,R in self.recursive:
      exp_roomsize, distances = roomz[R].bestpaths[depth]
      dXYs = list((d.imag, d.real) for d in distances)
      if not distances or len(distances) == 0:
        continue
      Y, X = coord.real, coord.imag
      if X == 0:
        for (dX, dY) in dXYs:
          if dX == 0:
            openings.add(complex(Y*mapsize + dY, 0))
      if coord.imag == self.roomsize-1:
        nX = self.roomsize * mapsize - 1
        for (dX, dY) in dXYs:
          if dX == mapsize - 1:
            nY = Y*mapsize + dY
            openings.add(complex(nY, nX))

      if Y == 0:
        for (dX, dY) in dXYs:
          if dY == 0:
            openings.add(complex(0, X*mapsize + dX))
      if Y == self.roomsize-1:
        nY = self.roomsize * mapsize - 1
        for (dX, dY) in dXYs:
          if dY == mapsize - 1:
            nX = X*mapsize + dX
            openings.add(complex(nY, nX))

    #print('openings', f'R<{N}>', len(openings), openings)
    def get_neighbors(yx):
      cell_y, off_y = divmod(yx.real, mapsize)
      cell_x, off_x = divmod(yx.imag, mapsize)
      cell = cell_y + 1j*cell_x
      offset = off_y + 1j*off_x
      
      if off_x == 0 and cell_x > 0:
        yield yx-1j, 1
      if off_x == mapsize-1 and cell_x < self.roomsize-1:
        yield yx+1j, 1
      if off_y == 0 and cell_y > 0:
        yield yx-1, 1
      if off_y == mapsize-1 and cell_y < self.roomsize-1:
        yield yx+1, 1
      bestpaths = roomz[self.recursive[cell]].bestpaths
      assert len(bestpaths) > depth
      _,subdists = bestpaths[depth]

      for target,dist in subdists.get(offset, []):
        real = cell.real * mapsize + target.real
        imag = cell.imag * mapsize + target.imag
        yield complex(real, imag), dist
    g = grid.JitGrid(get_neighbors)

    distances = collections.defaultdict(list)
    for position in openings:
      for loc,dist in g.explore(position):
        if loc in openings:
          distances[position].append((loc, dist))
    distances = dict(distances)

    '''
    print('distances', f'R<{N}>', len(distances))
    for k,v in distances.items():
      print(f'    {k}: {v}')
    print()
    '''

    self.bestpaths.append((self.roomsize * mapsize, distances))


def update_rooms(rooms, depth):
  for _, room in rooms.items():
    room.ComputeRecursivePaths(_, rooms, depth)


def importer():
  rooms = {}
  active = None
  current_grid = []

  for line in inputs.lines():
    if line.startswith('Room'):
      active = line[6:7]
      rooms[active] = Room()
    elif line == '' and len(current_grid):
      rooms[active] = rooms[active].Append(grid.Grid(current_grid))
      current_grid = []
    elif line:
      current_grid.append(line)

  rooms[active] = rooms[active].Append(grid.Grid(current_grid))
  return rooms



rooms = importer()

def compute_answer(R, N):
  roomsize, bestpaths = R[N].bestpaths[-1]
  answer = None
  print(f'Final roomsize = {roomsize}x{roomsize}')
  for coord,dists in bestpaths.items():
    if coord.imag != 0:
      continue
    for end,distance in dists:
      if end.imag == roomsize-1:
        if answer is None or distance < answer:
          answer = distance
  return answer



print(rooms['T'])
print(compute_answer(rooms, 'T'))

for i in range(9):
  update_rooms(rooms, i)
  print(compute_answer(rooms, 'T'))
