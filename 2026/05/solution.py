from lib import inputs


def getcmd(cmd):
  if cmd == 'oct':
    return lambda i: int(format(i, 'o'))
  if cmd == 'bksp':
    return lambda i: i // 10
  if cmd[0] == '/':
    return lambda i: i // int(cmd[1:])
  if cmd[0] == '*':
    return lambda i: i * int(cmd[1:])
  if '->' in cmd:
    x,y = cmd.split('->')
    return lambda i: int(str(i).replace(x, y))
  return lambda i: i * 10 + int(cmd)


ps = next(inputs.lines())
cmds = {x[1:-1]:getcmd(x[1:-1]) for x in ps.split(' ')}

numz = set()
for n1,o1 in cmds.items():
  for n2,o2 in cmds.items():
    for n3,o3 in cmds.items():
      v = o3(o2(o1(0)))
      numz.add(v)

print(f'sum of all possible 3 button presses = {sum(numz)}')


numz = set()
uncharted = set([0])

while uncharted:
  numz.update(uncharted)
  seq = uncharted
  uncharted = set()
  for v in seq:
    for _,o in cmds.items():
      possible = o(v)
      if possible < 10000 and possible not in numz:
        uncharted.add(possible)

print(f'sum of all possible reachable 4-or-fewew digit numbers = {sum(numz)}')





