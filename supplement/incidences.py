"""Exercise both parts of Theorem 2 with the same masks and the same coloring."""
from itertools import combinations, product
from math import comb
from random import Random


def masks(domain, count):
    return tuple(sum(choice) for choice in combinations(domain, count))


def packed(changes, d, used=0, start=0):
    """Does this center have d disjoint changes to opposite colors?"""
    if not d:
        return True
    return any(not (used & changes[i]) and
               packed(changes, d - 1, used | changes[i], i + 1)
               for i in range(start, len(changes) - d + 1))


def audit(n, k, a, radius, s, words):
    u = n // k
    d = k + s
    b = (n - k * (a + radius)) // s
    assert 1 <= a <= u // 2 and 0 <= radius <= a
    # Only the following layers are used. Distance four between pairs
    # means disjoint pairs. A full-radius graph is complete.
    if (a, radius) == (2, 1):
        J = u // 2
    else:
        assert radius == a
        J = 1
    positions = tuple(1 << i for i in range(n))
    layers = [masks(positions[g*u:(g+1)*u], a) for g in range(k)]
    original = tuple(product(*layers))
    N = len(words)
    assert N & (N - 1) == 0 and len(set(words)) == N
    # Labels are all binary strings of length log2(N), assigned in list order.
    # Run over every linear functional, then include distinct colors separately.
    nontrivial = padded = 0
    for palette in (range(N), (None,)):
        scale = len(palette) * len(original)
        failures = residual = private = deficient = 0
        for w in palette:
            colors = {x: i if w is None else bin(w & i).count("1") % 2
                      for i, x in enumerate(words)}
            for x in words:
                changes = sorted((x ^ y for y in words if colors[x] != colors[y]),
                                 key=lambda m: bin(m).count("1"))
                lacks = not packed(changes, d)
                deficient += int(lacks)
                priv = tuple(B for B in masks(positions, b)
                             if not any(delta & ~B == 0 for delta in changes))
                for chosen in original:
                    E = sum(chosen)
                    private += sum(not (B & E) for B in priv)
                    S = E
                    for layer, e in zip(layers, chosen):
                        f = next((f for f in layer if bin(e ^ f).count("1") <= 2*radius
                                  and x ^ e ^ f in colors and colors[x ^ e ^ f] != colors[x]), None)
                        if f is None:
                            failures += 1
                            break
                        S |= f
                    else:
                        if not lacks:
                            continue
                        residual += 1
                        assert (S & E) == E and bin(S).count("1") <= k*(a+radius)
                        if bin(S).count("1") < k*(a+radius):
                            padded += 1
                        for bit in positions:
                            if bin(S).count("1") == k*(a+radius):
                                break
                            S |= bit
                        count = sum(not (B & S) for B in priv)
                        assert s*count >= comb(n-k*(a+radius), b)
        left = comb(n-k*(a+radius), b)
        expected = (1 << (n-b))*comb(n-k*a, b)
        assert failures*comb(u, a) <= scale*k*(1 << n)*J
        assert residual*left <= s*private <= s*scale*expected
        assert deficient*len(original) <= failures + residual
        nontrivial += residual
    print(f"n={n} k={k} b={b} colorings={N+1} mask tuples={len(original)} "
          f"deficient successes={nontrivial} padded={padded}")
    return nontrivial, padded


if __name__ == "__main__":
    rng = Random(3602)
    counts = []
    for n, k, a, radius, s, size in ((8, 1, 2, 1, 2, 32), (6, 2, 1, 1, 2, 32),
                                     (5, 2, 1, 1, 2, 16), (7, 1, 2, 2, 2, 32)):
        counts.append(audit(n, k, a, radius, s, rng.sample(range(1 << n), size)))
    assert all(sum(col) > 0 for col in zip(*counts))
