from lib import inputs
import dataclasses

ops = {
  '>': (lambda a,b: a>b),
  '<': (lambda a,b: a<b),
}

def part1():
  acc = 2026
  for line in inputs.lines():
    l,o,r,*c = line.split(' ')[2:]
    
    if len(c) == 4:
      #IF <cl> <co> <cr>
      cl,co,cr = c[1:]
      assert cl == 'acc'
      if not ops[co](acc, int(cr)):
        continue

    if l == 'acc':
      assert o == '+'
      acc += int(r)
    else:
      assert r == 'acc'
      assert o == '-'
      acc = int(l) - acc

  print('part1: ', acc)
part1()



@dataclasses.dataclass(frozen=True)
class Range:
  # Inclusive - low==high is a range of length 1!
  low:int
  high:int

  def __post_init__(self) -> None:
    assert self.low <= self.high

  def __repr__(self):
    return f'[{self.low} to {self.high}]'




def get_input_range_for_output_range_unconditional(OR, l, o, r):
  if l == 'acc':
    # assert o == '+'
    right = int(r)
    return Range(OR.low - right, OR.high-right)
  else:
    # assert r == 'acc'
    # assert o == '-'
    left = int(l)
    return Range(left-OR.high, left-OR.low)



def get_inputs_for_output(OR, l, o, r, *c):
  IR = get_input_range_for_output_range_unconditional(OR, l, o, r)

  if len(c) == 4:
    #IF <cl> <co> <cr>
    cl,co,cr = c[1:]
    # assert cl == 'acc'
    cond_right = int(cr)

    # IR is the range of inputs that generate our outputs if there were
    # not a conditional - so it must be filtered to only a subrange that
    # would have passed the check
    if co == '>' and IR.high > cond_right:
      # some high-end subset of this range would pass the check.
      yield Range(max(cond_right + 1, IR.low), IR.high)

    if co == '<' and IR.low < cond_right:
      # some low-end subset of this range would pass the check
      yield Range(IR.low, min(cond_right - 1, IR.high))

    # There's also the possibility that some parts of the OR range would not
    # have passed the check, and those parts are also possible inputs
    if co == '>' and OR.low <= cond_right:
      yield Range(OR.low, min(cond_right, OR.high))

    if co == '<' and OR.high >= cond_right:
      yield Range(max(cond_right, OR.low), OR.high)

  else:
    # no condition, just get the range!
    yield IR


def combine(ranges:[Range]) -> set[Range]:
  result = []
  for R in sorted(ranges, key=lambda r:r.low):
    if len(result) and R.low - 1 <= result[-1].high:
      result[-1] = Range(result[-1].low, max(R.high, result[-1].high))
    else:
      result.append(R)
  return set(result)


def count_ranges(rs:[Range]) -> int:
  total = 0
  for r in rs:
    total += ((r.high - r.low) + 1)
  return total



def part2():
  targets = {Range(2026, 2026)}

  lines = list(inputs.lines())
  for line in lines[::-1]:
    targets,outputs = [],targets
    print(f'({count_ranges(outputs)}  ==>  ""{line}""')

    l,o,r,*c = line.split(' ')[2:]
    for out in outputs:
      for option in get_inputs_for_output(out, l, o, r, *c):
        targets.append(option)

    #print('precombine: ', targets)
    targets = combine(targets)

    #print('postcombine: ', targets)
    #input()
  print('part2: ', count_ranges(targets))

part2()


