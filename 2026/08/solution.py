from lib import inputs
import functools

Useed, Ustart, Ulength = inputs.lines()

seed = Useed.split(':')[1].strip()
start = int(Ustart.split(':')[1].strip())
length = int(Ulength.split(':')[1].strip())



# Deduce closed form:
'''
*input length is 8*, i'm pretty sure that's critical here

m:int    -  length original seed
  = 8

S_i:int  -  total string _before_ iteration #i
  S_1 = *seed*

L_i:int  -  total string length _before_ iteration #i
  L_1 = m
  L_2 = m + 1
  L_3 = L_2 + 2
  L_i = m + i*(i+1)/2

N_x:str  -  the character at position x in the string
            note that we can figure out which "chunk"
            that's in by solving for when L_i <= n <= L_i+1

m + (i+1)*i/2 <= n <= m + (i+1)(i+2)/2

i*(i+1) <= 2(n-m) <= (i+1)(i+2)

$ Call K = n-m

i^2 + i - 2K <= 0
i = [-1 +- sqrt(1 + 8K)] / 2

i^2 + 3i + 2 - 2K >= 0
i = [-3 +- sqrt(9 - 4(2-2K))] / 2
i = [-3 +- sqrt(1 + 8K)] / 2

$ overlao the intervals in the quadradic differences
  actually it turns out we only want the upper bound
  i think, which is from the first equation:

i = [-1 +- sqrt(1 + 8K)] / 2

$ and then floor it.

$ the character C at position Q in block I is:
C = 2i - (n - L_i)

$ and substitute L_i:
C = 2i - n + m + i(i+1)/2

'''

def dirty():
  SEED = seed  
  i = 0
  while len(SEED) < start+length:
    SEED += SEED[i:1+2*i][::-1]
    i += 1
  print(SEED)
  print(SEED[start-1:start+length-1])


@functools.cache
def nth_character(n):
  m = len(seed)
  while n >= m:
    # The gorup our character is in
    i = int(((8 * (n-m) + 1)**0.5 - 1) // 2)
    L = m + i * (i + 1) // 2
    n = 2 * i - (n - L)
  return seed[n]


def closed_form():
  passwd = ''
  for i in range(length):
    passwd += nth_character(i+start-1)
  print(passwd)


#dirty()
#print()
print('early password:')
closed_form()
print()

print('late password:')
start += 100000000000000
closed_form()
print()