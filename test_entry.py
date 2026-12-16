"""Verification suite for the Factor Ledger II submission.

Three layers of evidence are exercised here.  First, every integer
in a small exhaustive range is factorised by the entry engine and
compared with a naive trial-division oracle written independently
below.  Second, a seeded sample of large values under the brief's
upper bound is checked by multiplying the reported factors back
together and confirming each one is prime.  Third, the entrypoint
is launched exactly the way the grader launches it, in a clean
interpreter from an unrelated working directory, and its output
file is compared byte for byte with the expected factorisations.

The edge list concentrates on inputs that historically break fast
factorisation code: Carmichael numbers and strong pseudoprimes
that fool weak primality tests, prime powers, a square of a large
prime, values hugging the top of the allowed range, and a product
of two primes near one billion whose factors are far too large for
trial division to reach in the time budget.
"""

import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from main import factor, is_prime  # noqa: E402


def trial_division_oracle(value):
    """Factorise by brute force; only ever used on small inputs."""
    factors = []
    divisor = 2
    remaining = value
    while divisor * divisor <= remaining:
        while remaining % divisor == 0:
            factors.append(divisor)
            remaining //= divisor
        divisor += 1
    if remaining > 1:
        factors.append(remaining)
    return factors


def engine_factors(value):
    """Run the entry engine and validate its answer end to end."""
    collected = []
    factor(value, collected)
    collected.sort()
    product = 1
    for prime in collected:
        assert is_prime(prime), (value, prime)
        product *= prime
    assert product == value, (value, collected)
    return collected


def exhaustive_small_range():
    for value in range(2, 3000):
        expected = trial_division_oracle(value)
        assert engine_factors(value) == expected, value


def seeded_large_sample():
    generator = random.Random(7)
    for _ in range(300):
        engine_factors(generator.randrange(2, 1 << 62))


def named_edge_cases():
    edges = [
        2,
        3,
        4,
        360,
        561,
        2047,
        3215031751,
        (1 << 62) - 1,
        (1 << 62) - 57,
        (1 << 61) - 1,
        1 << 61,
        3 ** 39,
        999999937 ** 2,
        1000000007 * 1000000009,
    ]
    for value in edges:
        engine_factors(value)
    assert engine_factors(2 * 999999937) == [2, 999999937]


def grader_style_run():
    with tempfile.TemporaryDirectory() as workspace:
        input_dir = os.path.join(workspace, "in")
        output_dir = os.path.join(workspace, "out")
        os.makedirs(input_dir)
        os.makedirs(output_dir)
        with open(os.path.join(input_dir, "t.in"), "w") as handle:
            handle.write("3\n360\n999999937\n1000000016000000063\n")
        environment = dict(
            os.environ,
            MAKEFUN_INPUT_DIR=input_dir,
            MAKEFUN_OUTPUT_DIR=output_dir,
        )
        subprocess.run(
            [sys.executable, "-P", "-s", os.path.join(HERE, "main.py")],
            cwd="/",
            env=environment,
            check=True,
            timeout=30,
        )
        with open(os.path.join(output_dir, "t.out")) as handle:
            produced = handle.read()
    expected = "2 2 2 3 3 5\n999999937\n1000000007 1000000009\n"
    assert produced == expected, produced


def repository_shape():
    # The grader interpreter has no site packages, so the entry
    # must stay pure standard library and the repo must stay tiny.
    entrypoint = os.path.join(HERE, "main.py")
    assert os.path.getsize(entrypoint) > 0
    with open(entrypoint, encoding="utf-8") as handle:
        compile(handle.read(), entrypoint, "exec")


def main():
    repository_shape()
    exhaustive_small_range()
    seeded_large_sample()
    named_edge_cases()
    grader_style_run()
    print("all tests passed")


if __name__ == "__main__":
    main()
