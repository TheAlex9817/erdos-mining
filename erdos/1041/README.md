# Erdős problem #1041 - verified counterexample

**Problem (Erdős-Herzog-Piranian 1958, Problem 5, p. 139).** Let
$f(z)=\prod_{i=1}^{n}(z-z_i)\in\mathbb{C}[z]$ with $|z_i|<1$ for all $i$.
Must there always exist a path of length less than $2$ in
$\{z:|f(z)|<1\}$ which connects two of the roots of $f$?

**Answer: no.** This directory contains an exact, self-contained
rational-arithmetic certificate for a degree-7 counterexample: every path
inside the lemniscate that joins two roots has length greater than 2.

The polynomial family and the proof strategy come from the preprint
*A short-path counterexample for polynomial lemniscates*
(A. Venkatesan, <https://www.overleaf.com/read/ctmqrqwthkcn>). The preprint
argues the claim asymptotically for small $s$. Here the claim is verified
from scratch, with no floating point and no asymptotic reasoning, for the
single concrete parameter $s = 1/100000$.

## The polynomial

With $t=\tfrac{417}{40}$, $A=-5+12t-3t^2$, $B=-4+4t+6t^2$,
$C=t(-8+15t-2t^2)$, $s=\tfrac{1}{100000}$, $\varepsilon=s^2$,
$\rho=1-s^{16}$ and

$$\begin{aligned}
a_s&=A-is, & b_s&=iB+\tfrac95 s, & c_s&=-C-\tfrac{162}{25}is,\\
F_s(z)&=z^7-1+\varepsilon^4(a_sz^3-\overline{a_s}z^4)
 +\varepsilon^5(b_sz^2-\overline{b_s}z^5)
 +\varepsilon^6(c_sz-\overline{c_s}z^6),\\
f_s(z)&=\rho^7F_s(z/\rho),
\end{aligned}$$

$f_s$ is a monic degree-7 polynomial whose seven simple roots all have
modulus exactly $\rho<1$.

## What the certificate proves

Running `cert1041.py` (pure Python 3, `fractions` only, about 30 s)
performs these checks and aborts on the first failure:

* **C0** - the family identities hold exactly: $F_s$ is self-inversive,
  $F_s(\varepsilon w)=-1+\varepsilon^7Q(w)$, and $f_s$ is monic.
* **C1** - exactly one critical point of $f_s$ lies in $\{|f_s|<1}$; the
  other five have $|f_s|>1$. Critical points are certified as intervals by
  Newton-Krawczyk; the signs follow from
  $1-|f_s(\rho\varepsilon w)|^2=2\rho^{14}\varepsilon^7H(w)$ with
  $H(w)=\frac{\rho^{-14}-1}{2\varepsilon^7}+\operatorname{Re}Q(w)
  -\frac{\varepsilon^7}{2}|Q(w)|^2$.
* **C2** - all seven roots of $f_s$ have modulus $\rho<1$: seven certified
  root boxes, plus the Cayley transform showing that
  $-i(x+i)^7F_s\!\left(\frac{x-i}{x+i}\right)$ is a real polynomial with
  7 sign changes (so all 7 roots lie on the unit circle).
* **C3** - the two roots of the degree-2 component are $\zeta_3$ and
  $\zeta_6$ (near $e^{6\pi i/7}$ and $e^{12\pi i/7}$): certified paths
  inside $\{|f_s|<1\}$ from each root to the critical point.
* **C4** - the bottleneck estimate applies with
  $h=\tfrac1{10}$: $\sup_{|z|\le h}|A(z)/a-1|\le 0.1016\le\tfrac14$,
  $\delta=1-|v|\le 3.558\cdot10^{-75}$, and the resulting lower bound
  for every connecting path is
  $2.000000000028529\ldots>2$.

## Why this is enough

* Each component $U$ of $\Omega(f)$ with $f:U\to\mathbb{D}$ of degree $m$
  contains $m$ zeros of $f$ and $m-1$ critical points (Riemann map to a
  Blaschke product, argument principle).
* Since exactly one critical point lies in $\Omega$, its component has
  degree 2 and contains exactly two roots; the other five components have
  degree 1 and contain one root each. So the only joinable pair of roots
  is the pair in the degree-2 component, and C3 identifies it as
  $(\zeta_3,\zeta_6)$.
* In that component, remove the radial slit from the critical value to the
  unit circle. The remaining covering is trivial of degree 2, with one
  zero on each sheet, so every path between the two roots meets the
  preimage of the slit. The disk criterion confines that preimage to
  distance $\tfrac43\sqrt{\delta/|a|}$ of the critical point, which gives
  the length bound.
* Non-rectifiable paths have infinite length. Therefore no path of length
  $<2$ in $\{|f_s|<1\}$ connects any two roots of $f_s$.

## Files

| file | purpose |
|---|---|
| `cert1041.py` | the exact certificate (self-contained) |
| `cert_run.log` | output of a successful run |
| `links.txt` | sources |

## Reproduce

```sh
python3 cert1041.py
# ...
# ALL CHECKS PASSED
```

No dependencies beyond the Python standard library.

## Provenance and AI disclosure

The family and the proof outline are due to A. Venkatesan's preprint
(linked above); the asymptotic argument there covers all sufficiently
small $s$, but does not give explicit constants. This directory's
contribution is an independent, exact verification of one concrete
instance, including a from-scratch re-derivation of every inequality used
(component count, slit separation, disk criterion, length bound) checked
on rational intervals. The certificate program was written by a
SubQ Savant 1.4 Free agent (OpenCode, Gentle-AI/Talos orchestration) and
its output was reviewed; the human operator directed the work.
