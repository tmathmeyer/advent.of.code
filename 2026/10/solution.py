from lib import inputs
from lib import grid

import heapq

def grids():
  ag = []
  for line in inputs.lines():
    if line:
      ag.append(line)
    else:
      yield grid.Grid(ag).replace({'#': '▉'})
      ag = []
  yield grid.Grid(ag).replace({'#': '▉'})


def allbot_distance(g):
  total = 0
  for robot in g.find('@'):
    path = g.bfs(robot, 'S', '▉')
    total += len(path)
  return total


def part1():
  gs = 1
  for g in grids():
    gs *= allbot_distance(g)
  print(gs)
part1()


def move_robots(g, robots, move):
  for r in robots:
    if g[r + move] == '.':
      yield r + move
    else:
      yield r


def solve_grid(g):
  ends:[complex] = list(g.find('S'))
  distances:map[complex, int] = {k:v for k,v in g.distance_map(ends, {'▉'})}

  init_robots = frozenset([*g.find('@')])
  arrangements = {init_robots: 0}
  binheap = [(max(distances[r] for r in init_robots), 0, init_robots)]

  # We calculated the distances, now trash the robots and zones
  for trash in g.find('@'):
    g[trash] = '.'
  for trash in g.find('S'):
    g[trash] = '.'

  while len(binheap):
    dist,moves,robots = heapq.heappop(binheap)
    if dist == moves:
      return dist
    if moves > arrangements[robots]:
      continue # We've seen this before with a lower score
    for move in [1, -1, 1j, -1j]:
      newrobots = frozenset(move_robots(g, robots, move))
      if arrangements.get(newrobots, 9999999) > moves + 1:
        arrangements[newrobots] = moves + 1
        max_dist = max(distances[r] for r in newrobots)
        heapq.heappush(binheap, (max_dist+moves+1, moves+1, newrobots))


def part2():
  total = 1
  for g in grids():
    min_solve = solve_grid(g)
    print(min_solve)
    total *= min_solve
  print(total)
    

part2()