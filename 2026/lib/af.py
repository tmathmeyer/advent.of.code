
import inspect
import pathlib
import sys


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