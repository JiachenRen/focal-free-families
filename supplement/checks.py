from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import comb

def bits(mask):
    return tuple(i for i in range(mask.bit_length()) if mask >> i & 1)


@lru_cache(None)
def weight(mask):
    return bin(mask).count("1")


def subsets(n, size):
    return tuple(sum(1 << i for i in indices)
                 for indices in combinations(range(n), size))


def shell_rates():
    """Strict rational certificates for both the finite and rate bounds."""
    def certify(*terms):
        # Reduce every logarithm to [1, 2] before bounding the series.
        result = exponent = 0
        for c, x in terms:
            x = F(x)
            assert x > 0
            while x < 1:
                exponent -= c
                x *= 2
            while x > 2:
                exponent += c
                x /= 2
            result += c*log_bounds(x)[int(c < 0)]
        assert result+exponent*log_bounds(F(2))[int(exponent < 0)] > 0

    def H(p, sign):
        return [(-sign*p, p), (-sign*(1-p), 1-p)]

    def shell(p, z, j):
        if z:
            # j > [p(1-p)-z(1-z)]/[1+2 sqrt(z(1-z))], with the sign checked.
            Z = z*(1-z)
            gap = p*(1-p)-Z-j
            assert 0 < j < p < F(1, 2) and 0 < z < p
            assert gap > 0 and gap**2 < 4*j*j*Z
        else:
            assert j == p*(1-p)
        return H(p, 1) + (H(z, -1) if z else [])

    for d in range(3, 19):
        k, s = d//2, d-d//2
        target = F('0.37044') if d == 3 else F('1.111')/d
        if d == 3:
            p, z, j = map(F, ('0.07326', '0.000622', '0.06408'))
        elif d == 4:
            p, z, j = map(F, ('0.136', '0.00125', '0.109'))
        else:
            p = F(130 if d % 2 == 0 else [95,106,113,117,121,123,125][(d-5)//2], 1000)
            z, j = 0, p*(1-p)
        t, v = 1-p, 1-p-j
        b = v/s
        certify(*shell(p, z, j), (-k*target, 2))
        certify((b-target, 2), (-t, t), (t-b, t-b), (v, v), (b-v, v-b))
    p = F(13, 100)
    t = 1-p
    certify(*H(p, 2), (-F('1.111'), 2))
    certify((1-F('1.111')*10/(19*t*t), 2), (-1, 1+10*p/(9*t)))
    print('d=3 >0.37044, all d>=3 >1.111/d  verified')
    for p, z, j, target in [(F('0.145'), 0, F('0.145')*F('0.855'), '1.1629'),
                            (F('0.16'), F('0.00111'), F('0.125'), '1.1706')]:
        t, v = 1-p, 1-p-j
        certify(*shell(p, z, j), (v-F(target), 2), (v, v/t))
        print(f'large-d coefficient >{target} at p={p}, z={z}, j={j}')
    n, a, l = 4096, 293, 272
    b = (n-a-l)//2
    J = n*(l+1)//(n*(l+1)-a*(n-a))
    assert (b, J) == (1765, 284)
    ratio = F(J, comb(n, a)) + F(2*comb(n-a, b), 2**b*comb(n-a-l, b))
    assert 1 <= 2**1506*ratio < 2
    print(f'n=4096 d=3 a={a} l={l} b={b} J<={J}  storage >=1506 bits')


def shell_audit():
    """Use actual neighborhoods, including nonregular induced graphs and ties."""
    cases = questions = 0
    for u, a in [(4, 2), (5, 2)]:
        masks = subsets(u, a)
        # An independent check by direct largest-subset search.
        for l in range(a+1):
            J = max(len(C) for j in range(len(masks)+1) for C in combinations(masks, j)
                    if all(weight(x ^ y) > 2*l for x, y in combinations(C, 2)))
            if l+1 > F(a*(u-a), u):
                assert J <= F(u*(l+1), u*(l+1)-a*(u-a))
            for idx in range(1, 1 << len(masks)):
                A = tuple(masks[i] for i in bits(idx))
                neighborhoods = [tuple(y for y in A if weight(y ^ x) <= 2*l) for x in A]
                for x, S in zip(A, neighborhoods):
                    assert x in S and all(weight(x | y) <= a+l for y in S)
                total = sum(F(1, len(S)) for S in neighborhoods)
                assert total <= J
                for L in (1, 2, 4, 8):
                    assert sum(len(S) <= L for S in neighborhoods) <= L*J
                # The labels need not respect linear structure.
                labels = {x: (13*x+5) % (1 << u) for x in A}
                bad = sum(len({weight(w & labels[x]) % 2 for x in S}) == 1
                          for w in range(1 << u) for S in neighborhoods)
                assert bad <= (1 << u)*total
                cases += 1
                questions += 1 << u
    print(f'shell/subfamily/radius cases={cases}, parity tests={questions}')


@lru_cache(None)
def log_bounds(x):
    """Rational bounds for ln(x) by the atanh series and a geometric tail."""
    assert x >= 1
    r = (x-1)/(x+1)
    count = 64
    lo = 2*sum(r**(2*i+1)/(2*i+1) for i in range(count))
    return lo, lo+2*r**(2*count+1)/((2*count+1)*(1-r*r))


if __name__ == '__main__':
    assert 240**115200 > 2**42509 * (17**17 * 223**223)**480
    assert 2**(3*223**2-42509) * (223**223 * 257**257)**223 > 480**(480*223)
    shell_rates()
    shell_audit()
