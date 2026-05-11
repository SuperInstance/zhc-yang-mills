#!/usr/bin/env python3
"""
zhy.py — ZHC to Yang-Mills Convergence Simulator

Demonstrates the central conjecture from fleet math Chapter 9:
as constraint graph Gamma_n converges to a continuous manifold M,
the ZHC action converges to the Yang-Mills action.

Two modes:
  (1) Smooth background field (default): synthetic gauge field on [0,1]^2,
      shows S_ZHC / a^2 → continuum S_YM as N increases.
  (2) Random phases: statistical convergence of ZHC/YM with
      Wilsonian scaling beta = 1/a^2.

Usage:
  python3 zhy.py converge [--min 2] [--max 16]
  python3 zhy.py converge --random [--samples 100] [--min 4] [--max 32]
  python3 zhy.py theory
"""

import argparse
import math
import random
import sys

_SEED = 42


# ==========================================================================
# Smooth background gauge field A = (A1, A2) on [0,1]^2
# ==========================================================================

def A1_field(x, y):
    """A1(x,y) = 0.5 * cos(pi*x) * sin(pi*y)"""
    return 0.5 * math.cos(math.pi * x) * math.sin(math.pi * y)


def A2_field(x, y):
    """A2(x,y) = -0.3 * sin(pi*x) * cos(pi*y)"""
    return -0.3 * math.sin(math.pi * x) * math.cos(math.pi * y)


def field_strength(x, y):
    """F = dA2/dx - dA1/dy = -0.8 * pi * cos(pi*x) * cos(pi*y)"""
    return -0.8 * math.pi * math.cos(math.pi * x) * math.cos(math.pi * y)


# ==========================================================================
# Lattice generation (N x N on [0,1]^2)
# ==========================================================================

def gen_lattice(N):
    """
    Generate an NxN square lattice on [0,1]^2.

    Nodes: row-major, node k = (col/N, row/N) where k = row*N + col.
    Returns (nodes, edges, plaqs).
    """
    a = 1.0 / N
    nodes = []
    for row in range(N):
        for col in range(N):
            nodes.append((col * a, row * a))

    edges = []
    # Horizontal (x-direction): same row, adjacent cols
    for row in range(N):
        for col in range(N - 1):
            u = row * N + col
            v = row * N + (col + 1)
            edges.append(((u, v), 'x'))
    # Vertical (y-direction): same col, adjacent rows
    for row in range(N - 1):
        for col in range(N):
            u = row * N + col
            v = (row + 1) * N + col
            edges.append(((u, v), 'y'))

    # Plaquettes: [bl, br, tr, tl]
    plaqs = []
    for row in range(N - 1):
        for col in range(N - 1):
            bl = row * N + col
            br = row * N + (col + 1)
            tr = (row + 1) * N + (col + 1)
            tl = (row + 1) * N + col
            plaqs.append([bl, br, tr, tl])

    return nodes, edges, plaqs


# ==========================================================================
# Edge variables
# ==========================================================================

def compute_edge_phases_smooth(nodes, edges):
    """U(1) phases from smooth background field: phase = A.midpoint.dot(dl)."""
    phases = {}
    for e_idx, ((u, v), direction) in enumerate(edges):
        x1, y1 = nodes[u]
        x2, y2 = nodes[v]
        xm = (x1 + x2) * 0.5
        ym = (y1 + y2) * 0.5
        if direction == 'x':
            phases[e_idx] = A1_field(xm, ym) * (x2 - x1)
        else:
            phases[e_idx] = A2_field(xm, ym) * (y2 - y1)
    return phases


def compute_edge_phases_random(edges):
    """Random U(1) phases: theta in [-pi, pi]."""
    random.seed(_SEED)
    phases = {}
    for e_idx in range(len(edges)):
        phases[e_idx] = random.uniform(-math.pi, math.pi)
    return phases


# ==========================================================================
# Holonomy and actions
# ==========================================================================

def find_edge(u, v, edges):
    """Find edge index between nodes u and v."""
    for e_idx, ((a, b), _) in enumerate(edges):
        if (a == u and b == v) or (a == v and b == u):
            return e_idx
    raise ValueError("No edge between {} and {}".format(u, v))


def compute_plaquette_holonomy(plaq, edges, phases):
    """
    Wilson loop around plaquette [bl, br, tr, tl].

    theta = phase(bottom) + phase(right) - phase(top) - phase(left)
    """
    bl, br, tr, tl = plaq
    e_bottom = find_edge(bl, br, edges)
    e_right = find_edge(br, tr, edges)
    e_top = find_edge(tl, tr, edges)
    e_left = find_edge(bl, tl, edges)

    theta = (phases[e_bottom] + phases[e_right]
             - phases[e_top] - phases[e_left])
    theta = theta % (2 * math.pi)
    if theta > math.pi:
        theta -= 2 * math.pi
    return theta


def compute_zhc(edges, phases, plaqs):
    """S_ZHC = sum (1 - cos(theta))."""
    total = 0.0
    actions = []
    holos = []
    for plaq in plaqs:
        theta = compute_plaquette_holonomy(plaq, edges, phases)
        s = 1.0 - math.cos(theta)
        total += s
        actions.append(s)
        holos.append(theta)
    return total, actions, holos


def compute_ym_total(plaqs, edges, phases, N):
    """
    S_YM = sum theta^2 / (2 a^2) where a = 1/N.
    (discrete approximation of (1/2) integral F^2 d^2x)
    """
    a2 = 1.0 / (N * N)
    total = 0.0
    plaq_ym = []
    for plaq in plaqs:
        theta = compute_plaquette_holonomy(plaq, edges, phases)
        s = (theta * theta) / (2.0 * a2)
        total += s
        plaq_ym.append(s)
    return total, plaq_ym


def compute_ym_exact():
    """
    Exact continuum S_YM = (1/2) integral_0^1 integral_0^1 F^2 d^2x

    F = -0.8*pi*cos(pi*x)*cos(pi*y)
    F^2 = 0.64 * pi^2 * cos^2(pi*x) * cos^2(pi*y)

    integral_F^2 = 0.64 * pi^2 * (1/2)*(1/2) = 0.16 * pi^2
    S_YM = 0.08 * pi^2
    """
    return 0.08 * math.pi * math.pi


# ==========================================================================
# Running simulations
# ==========================================================================

def run_smooth(min_N=2, max_N=16):
    """Smooth background field: ZHC density converges to continuum YM."""
    exact_ym = compute_ym_exact()

    sizes = []
    n = min_N
    while n <= max_N:
        sizes.append(n)
        n *= 2

    results = []
    for N in sizes:
        nodes, edges, plaqs = gen_lattice(N)
        phases = compute_edge_phases_smooth(nodes, edges)
        n_plaqs = len(plaqs)

        zhc_total, _, _ = compute_zhc(edges, phases, plaqs)
        ym_total, _ = compute_ym_total(plaqs, edges, phases, N)

        a2 = 1.0 / (N * N)
        zhc_density = zhc_total / a2

        results.append({
            'N': N,
            'n_plaqs': n_plaqs,
            'avg_zhc': zhc_total / n_plaqs,
            'avg_ym': ym_total / n_plaqs,
            'zhc_total': zhc_total,
            'ym_total': ym_total,
            'zhc_density': zhc_density,
            'exact_ym': exact_ym,
            'ratio_cont': zhc_density / exact_ym if exact_ym else 0,
            'error_cont': abs(zhc_density - exact_ym) / exact_ym if exact_ym else 0,
        })
    return results, exact_ym


def run_random(min_N=2, max_N=16, samples=10):
    """Random phases: statistical Wilsonian scaling."""
    sizes = []
    n = min_N
    while n <= max_N:
        sizes.append(n)
        n *= 2

    results = []
    for N in sizes:
        nodes, edges, plaqs = gen_lattice(N)
        n_plaqs = len(plaqs)

        sum_zhc_density = 0.0
        sum_ratio = 0.0

        edges_only = edges
        for _ in range(samples):
            phases = compute_edge_phases_random(edges_only)
            zhc_total, _, holos = compute_zhc(edges_only, phases, plaqs)
            ym_total, _ = compute_ym_total(plaqs, edges_only, phases, N)

            a2 = 1.0 / (N * N)
            zhc_density = zhc_total / a2
            sum_zhc_density += zhc_density
            sum_ratio += zhc_total / ym_total if ym_total else 0

        avg_density = sum_zhc_density / samples
        avg_ratio = sum_ratio / samples

        results.append({
            'N': N,
            'n_plaqs': n_plaqs,
            'zhc_density': avg_density,
            'ratio': avg_ratio,
        })
    return results


# ==========================================================================
# Formatting
# ==========================================================================

def format_smooth(results, exact_ym):
    """Format smooth field convergence table."""
    h1 = "{:^5s} | {:>9s} | {:>9s}".format("Size", "S_ZHC/a^2", "S_YM(cont)")
    h2 = "{:^5s} | {:^7s} | {:^7s}".format("", "Ratio", "Error")
    sep = "=" * max(len(h1), len(h2))
    lines = [h1, h2, sep]
    for r in results:
        sz = "{}x{}".format(r['N'], r['N'])
        lines.append("{:<5s} | {:>9.6f} | {:>9.6f}".format(
            sz, r['zhc_density'], exact_ym))
        err_str = "{:.4f}".format(r['error_cont'])
        ratio_str = "{:.4f}".format(r['ratio_cont'])
        lines.append("{:^5s} | {:^7s} | {:^7s}".format(
            "", ratio_str, err_str))
    return "\n".join(lines)


def format_random(results):
    """Format random phase table."""
    h = ("{:^8s} | {:^5s} | {:>11s} | {:^7s}".format(
        "Size", "Plaq", "S_ZHC_density", "Ratio"))
    sep = "=" * len(h)
    lines = [h, sep]
    for r in results:
        sz = "{}x{}".format(r['N'], r['N'])
        lines.append("{:<8s} | {:>5d} | {:>11.4f} | {:>7.4f}".format(
            sz, r['n_plaqs'], r['zhc_density'], r['ratio']))
    return "\n".join(lines)


# ==========================================================================
# CLI
# ==========================================================================

def cmd_converge(args):
    """Run convergence simulation."""
    if args.random:
        print("=" * 62)
        print("  ZHC -> Yang-Mills Convergence (Random Phases)")
        print("  Statistical sampling, {} samples per size".format(args.samples))
        print("=" * 62)
        results = run_random(args.min, args.max, args.samples)
        print(format_random(results))
        print()
        print("  Ratio decreases as 1/N^2 (Wilsonian scaling).")
        print("  S_ZHC / a^2 gives finite action density in continuum limit.")
    else:
        results, exact_ym = run_smooth(args.min, args.max)

        print("=" * 62)
        print("  ZHC -> Yang-Mills Convergence")
        print("  Smooth gauge field on [0,1]^2")
        print("  Field: F(x,y) = -0.8*pi*cos(pi*x)*cos(pi*y)")
        print("  Continuum S_YM = {:.6f}".format(exact_ym))
        print("=" * 62)
        print()
        print("  Convergence: S_ZHC / a^2 -> S_YM(continuum)")
        print()
        print(format_smooth(results, exact_ym))
        print()

        if len(results) >= 2:
            # Convergence rate
            xs = [r['N'] for r in results]
            ys = [r['error_cont'] for r in results]
            p = math.log(ys[-1] / ys[0]) / math.log(xs[0] / xs[-1])
            print("  Convergence rate: O(1/N^{:.2f})".format(p))
        print()

        for r in results:
            err = r['error_cont']
            if err < 0.05:
                status = "CONVERGED"
            elif err < 0.15:
                status = "approaching"
            elif err < 0.5:
                status = "converging"
            else:
                status = "far"
            print("    {}x{}: err={:.4f} [{}]".format(
                r['N'], r['N'], err, status))
    return 0


def cmd_theory(args):
    """Display theoretical background."""
    try:
        with open("theory.md", "r") as f:
            print(f.read())
    except FileNotFoundError:
        print("theory.md not found.")
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="ZHC -> Yang-Mills Convergence Simulator",
        epilog="Examples:\n  python3 zhy.py converge\n  python3 zhy.py converge --min 2 --max 32\n  python3 zhy.py converge --random --samples 50\n  python3 zhy.py theory",
        formatter_class=argparse.RawDescriptionHelpFormatter)

    sub = parser.add_subparsers(dest="command")

    cp = sub.add_parser("converge", help="Run convergence test")
    cp.add_argument("--min", type=int, default=2)
    cp.add_argument("--max", type=int, default=16)
    cp.add_argument("--random", action="store_true", help="Use random phases (statistical)")
    cp.add_argument("--samples", type=int, default=10, help="Samples per size (random mode)")

    sub.add_parser("theory", help="Show mathematical background")

    args = parser.parse_args()
    if args.command == "converge":
        return cmd_converge(args)
    elif args.command == "theory":
        return cmd_theory(args)
    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
