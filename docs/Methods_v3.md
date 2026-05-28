## Methods

### Study design and estimand

The study tests whether antecedent root-zone wetness changes the monthly rainfall threshold required to reach a fixed high-flow probability. The rainfall-threshold discount is defined as λ(q,p) = rc(Wref; Qq,p) - rc(Wwet; Qq,p), where rc is the rainfall percentile at which a wetness state reaches target monthly event probability p for high-flow threshold Qq. Positive λ means that high antecedent wetness reaches the same high-flow probability at a lower rainfall percentile. The primary estimand is Q90 at p=0.10; sensitivity analyses use Q80, Q90 and Q95 at p=0.05, 0.10 and 0.15.

### Data layers and sample construction

The global evidence layer joins GloFAS modelled monthly flow response for 1981-2024 with Climate Hazards Group InfraRed Precipitation with Station data (CHIRPS) monthly rainfall and previous-month Global Land Evaporation Amsterdam Model (GLEAM) root-zone soil moisture. The analysis-ready panel contains tile identifiers, region, year, month, rainfall total, rainfall percentile, previous-month root-zone wetness, wetness state, same-month flow response and Q80/Q90/Q95 high-flow indicators. GSIM is used as the main observed-flow anchor, and GRDC is used as larger-sample observed support.

### Validity filtering

The full45 input design contains 360 planned tiles. The analysis retains 92 analysis-ready tiles and 48,478 monthly records after joining and support filtering. Regions with no analysis-ready support remain visible in the audit; the Pacific margin is a zero-ready boundary. The evidence wording is therefore validity-filtered global modelled-flow evidence.

### Uncertainty and controls

Primary uncertainty is estimated with tile-block bootstrap resampling. Era stability is evaluated for 1981-1994, 1995-2009 and 2010-2024. Spatial support is tested with leave-region estimates. Calendar-month structure is tested with a within-month wetness permutation null. Rainfall-intensity imbalance is tested by matching reference-wetness and high-wetness months within 10 rainfall-percentile bins; after matching, the weighted rain-bin difference is 0.000000.

### Actionable-value comparison

Monthly high-flow risk identification is evaluated by comparing rainfall-only baselines with rainfall-plus-wetness and rainfall-by-wetness specifications under blocked validation summaries. Metrics are area under the receiver operating characteristic curve, Brier-score reduction and top-risk event-capture gain. The actionable-value analysis tests whether wetness adds practical monthly risk information beyond rainfall alone.

### Claim boundaries

The analysis is threshold-based and monthly. It is not designed to infer sub-monthly event timing or causal attribution. Observed-flow results are anchors for direction and practical consistency, not full global observed replication. The Q80 negative result is retained because it blocks an unrestricted high-flow-threshold claim. The dry-to-wet extension is not used as evidence for this threshold-discount estimand.
