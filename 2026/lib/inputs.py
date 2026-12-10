
import inspect
import pathlib
import sys
from lib.grid import Grid


def sf(predicate):
  frame = inspect.currentframe()
  try:
    if frame is not None:
      frame = frame.f_back
    while frame is not None:
      module = inspect.getmodule(frame)
      if module is not None and predicate(module):
        return module
      frame = frame.f_back
    return None
  finally:
    del frame

def problem():
  return sf(lambda m: m.__file__.endswith('solution.py'))


def lines():
  file = pathlib.Path(problem().__file__).with_name('real.input')
  if 'test' in sys.argv:
    file = file.with_stem('mini')
  with open(file, 'r') as f:
    for line in f.readlines():
      yield line.strip()


def grid():
  return Grid([list(l) for l in lines()])


def pg(g):
  for r in g:
    print(''.join(r))