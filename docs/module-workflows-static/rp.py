import sys
def apply(f, R):
    s = open(f).read()
    for a, b in R:
        assert a in s, (f, a[:80]); s = s.replace(a, b)
    open(f, 'w').write(s)
