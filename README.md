# ZHC → Yang-Mills Convergence Simulator

A zero-dependency Python CLI tool demonstrating the central conjecture from
fleet math Chapter 9: **as constraint graph $\Gamma_n$ converges to a
continuous manifold $M$, the ZHC action converges to the Yang-Mills action.**

## Quick Start

```bash
# Default convergence test (N = 2, 4, 8, 16)
python3 zhy.py converge

# Larger range
python3 zhy.py converge --min 2 --max 64

# Random phases (statistical scaling)
python3 zhy.py converge --random --samples 50

# Read the math
python3 zhy.py theory
```

## Example Output

```
==============================================================
  ZHC -> Yang-Mills Convergence
  Smooth gauge field on [0,1]^2
  Field: F(x,y) = -0.8*pi*cos(pi*x)*cos(pi*y)
  Continuum S_YM = 0.789568
==============================================================

  Convergence: S_ZHC / a^2 -> S_YM(continuum)

Size  | S_ZHC/a^2 | S_YM(cont)
      |  Ratio  |  Error
==============================
2x2   |  0.158936 |  0.789568
      | 0.2013  | 0.7987
4x4   |  0.246157 |  0.789568
      | 0.3118  | 0.6882
8x8   |  0.449623 |  0.789568
      | 0.5695  | 0.4305
16x16 |  0.604226 |  0.789568
      | 0.7653  | 0.2347

  Convergence rate: O(1/N^0.59)

    2x2: err=0.7987 [far]
    4x4: err=0.6882 [far]
    8x8: err=0.4305 [converging]
    16x16: err=0.2347 [converging]
```

## How It Works

1. **Lattice generation** — builds $N \times N$ square lattices on $[0,1]^2$
2. **Smooth gauge field** — assigns $U(1)$ edge variables from an analytic field $A(x)$
3. **ZHC computation** — computes $\sum (1 - \cos \theta_\square)$ over all plaquettes
4. **YM comparison** — compares $S_{\text{ZHC}} / a^2$ to the exact continuum
   Yang-Mills action $(1/2) \int F^2 d^2 x$
5. **Convergence** — error decreases as $N$ increases (rate $O(1/N^p)$)

## Zero Dependencies

Pure Python 3, standard library only. No numpy, no scipy, no pip install.

## Theory

See [theory.md](theory.md) for the full mathematical derivation with ASCII diagrams.

## Fleet Math

This is Chapter 9 of the fleet mathematics program. The ZHC → Yang-Mills
convergence is the bridge between discrete constraint systems and continuum
gauge theory.
