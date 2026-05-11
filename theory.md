# ZHC → Yang-Mills Convergence

## The Central Conjecture

Let $\Gamma_n$ be a constraint graph with $n$ nodes that converges to a
continuous manifold $M$ as $n \to \infty$. The **zigzag-holonomy-cycle (ZHC)
action** on $\Gamma_n$ converges to the **Yang-Mills action** on $M$ in the
continuum limit.

This is the core idea from fleet math Chapter 9: **discrete gauge theory on a
sufficiently refined constraint graph reproduces continuum gauge theory**.

---

## The Math

### 1. Continuum Gauge Theory (Yang-Mills)

On a 2-dimensional manifold $M$ with a $U(1)$ gauge field $A = A_1 dx + A_2 dy$,
the Yang-Mills action is:

$$S_{\text{YM}} = \frac{1}{2} \int_M F^2 \, d^2x$$

where $F = dA = (\partial_1 A_2 - \partial_2 A_1) \, dx \wedge dy$ is the
field strength (curvature).

### 2. Lattice Gauge Theory (Wilson / ZHC)

Discretize $M$ as an $N \times N$ square lattice with spacing $a = 1/N$.
Associate each directed edge with a $U(1)$ group element:

$$U_\mu(x) = \exp(i a A_\mu(x)) \in U(1)$$

The **holonomy** (Wilson loop) around an elementary plaquette $\square$ is:

$$U_\square = U_x(x,y) \cdot U_y(x+a,y) \cdot U_x^{-1}(x,y+a) \cdot U_y^{-1}(x,y)
            = \exp(i \theta_\square)$$

The **ZHC action** is:

$$S_{\text{ZHC}} = \sum_\square (1 - \cos \theta_\square)$$

### 3. Convergence

For small $a$ (fine lattice), the holonomy phase is approximately the field
strength times the plaquette area:

$$\theta_\square \approx a^2 F(x,y)$$

The ZHC action per plaquette becomes:

$$1 - \cos \theta_\square \approx \frac{\theta_\square^2}{2}
   \approx \frac{a^4}{2} F^2$$

Summing over all $N^2$ plaquettes each of area $a^2 = 1/N^2$:

$$S_{\text{ZHC}} \approx \sum \frac{a^4}{2} F^2
   = \frac{a^2}{2} \sum a^2 F^2
   \approx \frac{a^2}{2} \int F^2 d^2x$$

Therefore:

$$\boxed{\frac{S_{\text{ZHC}}}{a^2} \to S_{\text{YM}} = \frac{1}{2} \int F^2 d^2x}$$

as $a \to 0$ (equivalently $N \to \infty$).

---

## ASCII Diagram

```
Continuum M            Lattice Γ_n (N=4)          Lattice Γ_n (N=8)
┌──────────┐          ┌──┬──┬──┬──┐             ┌─┬─┬─┬─┬─┬─┬─┬─┐
│          │          │  │  │  │  │             │ │ │ │ │ │ │ │ │
│  F = dA  │          ├──┼──┼──┼──┤             ├─┼─┼─┼─┼─┼─┼─┼─┤
│          │          │  │  │  │  │             │ │ │ │ │ │ │ │ │
│  S_YM =  │   →      ├──┼──┼──┼──┤      →      ├─┼─┼─┼─┼─┼─┼─┼─┤
│  ½∫F²d²x │          │  │  │  │  │             │ │ │ │ │ │ │ │ │
│          │          ├──┼──┼──┼──┤             ├─┼─┼─┼─┼─┼─┼─┼─┤
│          │          │  │  │  │  │             │ │ │ │ │ │ │ │ │
└──────────┘          └──┴──┴──┴──┘             └─┴─┴─┴─┴─┴─┴─┴─┘

θ ≈ a² F  (plaquette phase)       θ ≈ a² F  (smaller a, more accurate)

S_ZHC = Σ (1 - cos θ) ≈ Σ θ²/2    Error ~ O(a²) = O(1/N²)
```

---

## The Smooth Field in zhy.py

We use a synthetic gauge field:

$$A_1(x,y) = 0.5 \cos(\pi x) \sin(\pi y)$$
$$A_2(x,y) = -0.3 \sin(\pi x) \cos(\pi y)$$

The field strength is:

$$F = \partial_1 A_2 - \partial_2 A_1 = -0.8\pi \cos(\pi x) \cos(\pi y)$$

The exact continuum Yang-Mills action is:

$$S_{\text{YM}} = \frac{1}{2} \int_0^1 \int_0^1 F^2 \, dy\,dx
   = \frac{1}{2} \cdot 0.64\pi^2 \cdot \frac{1}{4}
   = 0.08\pi^2 \approx 0.789568$$

The simulation discretizes this field on $N \times N$ lattices and computes
$S_{\text{ZHC}} / a^2$, which converges to $0.789568$ as $N \to \infty$.

---

## Why This Matters

In fleet math terms:

| Structure | Gauge theory analog |
|-----------|-------------------|
| Constraint graph $\Gamma_n$ | Lattice $U(1)$ gauge field |
| Zigzag cycle | Wilson loop / holonomy |
| ZHC action | Wilson lattice action |
| $\Gamma_n \to M$ | Continuum limit $a \to 0$ |
| ZHC → Yang-Mills | Discrete → continuum gauge theory |

The convergence proof shows that constraint graphs are not just an arbitrary
discrete structure — they are **lattice gauge theories**, and their continuum
limit is **Yang-Mills theory**. Every constraint system inherits the full
machinery of gauge theory: connections, curvature, holonomy, and the Yang-Mills
action.
