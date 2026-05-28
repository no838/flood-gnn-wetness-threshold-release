# Supplementary Methods v1

Readiness: `SUPPLEMENTARY_METHODS_DRAFT_NOT_SUBMISSION_READY`. This document is a manuscript-facing draft for
review and hard-gate testing; it is not a final journal export and is not a
DOCX/PDF file.

## SM1. Study design

The analysis tests whether antecedent root-zone wetness changes the monthly
rainfall percentile required to reach a fixed high-flow probability. The
estimand is a threshold displacement rather than an event-timing statistic. For
high-flow threshold Qq and target monthly event probability p, the rainfall
threshold discount is defined as:

```text
lambda(q,p) = rc(Wref; Qq,p) - rc(Wwet; Qq,p)
```

where `rc` is the rainfall percentile at which the specified wetness state
reaches the target probability. Positive `lambda(q,p)` means that high
antecedent wetness reaches the same high-flow probability at a lower rainfall
percentile. The primary specification is Q90 at p=0.10. Sensitivity checks use
Q80, Q90 and Q95 at p=0.05, p=0.10 and p=0.15.

## SM2. Data layers and analysis-ready panel

The global layer uses monthly GloFAS modelled flow response from 1981-2024,
monthly CHIRPS rainfall and previous-month GLEAM root-zone soil moisture. The
unit of analysis is a tile-month. The analysis-ready panel contains tile,
region, year, month, rainfall total, rainfall percentile, previous-month
root-zone wetness, wetness state, same-month flow response and Q80/Q90/Q95
high-flow indicators.

The planned input grid contains 360 tiles. The manuscript evidence retains
92 analysis-ready tiles and 48,478 monthly records after
validity filtering. The represented analysis-ready regions are:
asia, australasia, europe_north_africa_west_asia, north_america, south_america, sub_saharan_africa. The Pacific margin is retained as a
zero-ready boundary. This supports a validity-filtered global modelled-flow
claim, not an unfiltered all-tile claim.

## SM3. Wetness state and high-flow thresholds

Antecedent wetness is represented by previous-month GLEAM root-zone soil
moisture. The manuscript comparison separates a reference-wetness state from a
high-wetness state and evaluates their rainfall thresholds for the same
monthly high-flow probability. High-flow indicators are derived from the
same-month GloFAS flow response. Q80, Q90 and Q95 are used to test whether the
wetness response is general across high-flow definitions or concentrated in
the upper tail.

## SM4. Threshold-discount estimation

For each `(q,p)` pair, event rates are evaluated as functions of rainfall
percentile within wetness states. The selected rainfall threshold is the
rainfall percentile at which the state reaches the target high-flow
probability, with support rows and event counts retained for audit. The primary
Q90, p=0.10 estimate is:

```text
lambda(0.90,0.10) = 0.3239
```

The selected reference-wetness rainfall threshold is
0.3580 and the selected high-wetness rainfall threshold
is 0.0341. Bootstrap p05-p95 bounds are
0.2460-0.3732, with positive-share
1.0000.

## SM5. Tail specificity and boundary result

The Q80 row is retained as a boundary result. At Q80 and p=0.10, the
threshold-discount estimate is -0.0246, which
blocks wording that all high-flow definitions have lower rainfall thresholds
under wet antecedent conditions. Q95 remains positive across target
probabilities: p=0.05: 0.3428; p=0.10: 0.7538; p=0.15: 0.3864. The main claim is therefore monthly Q90/Q95 tail
high-flow threshold discount.

## SM6. Bootstrap and support accounting

Uncertainty is estimated with tile-block bootstrap resampling, preserving the
tile as the resampling unit. The manuscript reports p05, p50 and p95 intervals
and positive-share diagnostics for the primary estimate and observed anchors.
Support accounting records rows, tiles, represented regions, high-flow event
counts and wetness-state support at the selected rainfall thresholds. The
validity summary records 92 analysis-ready
tiles out of 360 planned inputs.

## SM7. Era, leave-region and null controls

Temporal stability is evaluated with fixed era windows. Q90 threshold discounts
are positive in all three eras: 1981-1994: 0.1288; 1995-2009: 0.4151; 2010-2024: 0.3683. Spatial concentration is evaluated
with leave-region estimates; all 6 leave-region checks preserve a
positive sign, and the maximum ready-region share is
0.337.

Calendar-month confounding is tested with a within-tile calendar-month wetness
permutation. The observed Q90 estimate is 0.3239
and the permutation null p95 is 0.1819, so the observed estimate
exceeds the null upper tail.

## SM8. Rainfall-intensity matched control

Rainfall imbalance is tested by matching reference-wetness and high-wetness
months within 10 rainfall-percentile bins. The matched
Q90 threshold discount remains positive:

```text
lambda_matched(0.90,0.10) = 0.3049
```

The matched bootstrap p05-p95 interval is 0.1946-
0.3850. The maximum weighted rain-bin share difference is
0.000000. This control reduces the
possibility that the main wetness signal is only a rainfall-intensity
imbalance, while still not implying causal attribution.

## SM9. Observed-flow anchors

Observed-flow analyses are used as directional anchors. They do not replace the
GloFAS modelled-flow layer and do not constitute full global observed
replication. The anchor estimates are: GSIM219_basin_average (observed_main_anchor) lambda=0.1549, stations=210; GRDC1736_station_point (observed_larger_sample_support) lambda=0.1549, stations=1719. GSIM is treated as the
main observed-flow anchor; GRDC is larger-sample support.

## SM10. Monthly risk-identification value

The actionable-value test compares rainfall-only baselines with
rainfall-plus-wetness and rainfall-by-wetness specifications under blocked
validation summaries. For rainfall-plus-wetness, median AUC gain is
0.0246, median
Brier-score reduction is
0.0027, and
median top-risk event-capture gain is
0.0526.
These metrics support modest monthly event-risk identification value beyond
rainfall alone. They do not support daily operational warning claims.

## SM11. Figure and source-data traceability

The current figure source map contains 13 existing source-data
links. Each main figure has a mapped source table and a bounded visual claim.
The source-data manifest generated with this Supplementary Methods draft
records figure, claim, source file, existence status, row count and columns.

## SM12. Claim boundaries

All claims are monthly and threshold-based. The analysis does not infer
sub-monthly flood timing, worldwide causal attribution or direct soil-moisture
flood causation. The observed-flow layers are anchors, not full global
observed replication. The Q80 negative result remains in the main evidence
chain because it blocks a universal high-flow-threshold claim.
