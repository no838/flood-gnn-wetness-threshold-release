# Rainfall-Intensity Matched Control

Design: monthly rows are binned by `rain_pct` into ten equal-width bins. Dry and wet states are reweighted within each rainfall bin so their rainfall-intensity distributions match before estimating the Q90 x p=0.10 threshold discount.

- Matched lambda: `0.3049`.
- Bootstrap p05-p95: `[0.1946, 0.3850]`.
- Bootstrap positive share: `1.000`.
- Max raw rain-bin share difference: `0.0758`.
- Max weighted rain-bin share difference: `1.3878e-17`.

Gate: `PASS`.

Boundary: this is a distribution-matched control for rainfall intensity, not a causal identification design.
