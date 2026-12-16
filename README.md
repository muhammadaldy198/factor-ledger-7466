[![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/muhammadaldy198/factor-ledger-7466/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/muhammadaldy198/factor-ledger-7466/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
Bounty: https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb

# Factor Ledger II

Pure-stdlib Python factoriser for batches of up to 128 integers
below 2^62 under a strict per-file time cap. Output is prime
factors with multiplicity, non-decreasing, one line per value.

## Method

1. Small factors below 1000 are stripped by gcd against primorial
   chunks sized to fit a machine word, so smooth and small inputs
   finish without big-int gcd cost.
2. Square and cube shortcuts run before primality; a deterministic
   seven-base Miller-Rabin test exact below 2^64 decides primes,
   including the pseudoprime and Carmichael traps.
3. Hard composites go to Brent's Pollard rho with batched gcd.
   Large composites detour early into Pollard p-1 with stage 1
   bound 5000 and stage 2 to 100000, using one C-speed modular
   exponentiation; a miss resumes rho where it left off.
4. Results are cached per distinct input value.

The p-1 tables decode lazily, so files with no hard composite
pay no table startup cost at all.

## Tests

`python3 test_entry.py` runs oracle fuzz, edge cases, and a
grader-style clean-interpreter subprocess check.
