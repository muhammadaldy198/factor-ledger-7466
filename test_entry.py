"""Self-tests: oracle fuzz, edge cases, grader-style subprocess run."""
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import factor, is_prime


def oracle(n):
    out = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def check(n):
    out = []
    factor(n, out)
    out.sort()
    prod = 1
    for p in out:
        prod *= p
        assert is_prime(p), (n, p)
    assert prod == n, (n, out)
    return out


def main():
    for n in range(2, 3000):
        assert check(n) == oracle(n), n
    rng = random.Random(7)
    for _ in range(300):
        check(rng.randrange(2, 1 << 62))
    edges = [2, 3, 4, 561, 2047, 3215031751, (1 << 62) - 1,
             (1 << 62) - 57, (1 << 61) - 1, 999999937 ** 2, 3 ** 39,
             1 << 61, 1000000007 * 1000000009, 360]
    for n in edges:
        check(n)
    with tempfile.TemporaryDirectory() as td:
        inp = os.path.join(td, 'in')
        outd = os.path.join(td, 'out')
        os.makedirs(inp)
        os.makedirs(outd)
        with open(os.path.join(inp, 't.in'), 'w') as f:
            f.write('3\n360\n999999937\n1000000016000000063\n')
        env = dict(os.environ, MAKEFUN_INPUT_DIR=inp,
                   MAKEFUN_OUTPUT_DIR=outd)
        main_py = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               'main.py')
        subprocess.run([sys.executable, '-P', '-s', main_py], cwd='/',
                       env=env, check=True, timeout=30)
        got = open(os.path.join(outd, 't.out')).read()
        assert got == '2 2 2 3 3 5\n999999937\n1000000007 1000000009\n', got
    assert check(2 * 999999937) == [2, 999999937]
    print('all tests passed')


if __name__ == '__main__':
    main()
