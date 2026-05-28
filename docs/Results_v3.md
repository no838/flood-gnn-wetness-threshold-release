## Results

### Antecedent wetness discounts the monthly Q90 rainfall threshold

The primary test estimates whether antecedent root-zone wetness changes the rainfall percentile required to reach the same monthly high-flow probability. In the full45 Global Flood Awareness System (GloFAS) modelled-flow layer, 92 of 360 planned tiles passed the analysis-ready filter, contributing 48,478 monthly tile records over 1981-2024. At Q90 and target probability p=0.10, the rainfall-threshold discount was 0.3239, with bootstrap p05-p95 bounds of 0.2460-0.3732. The selected rainfall thresholds were 0.3580 for the reference-wetness state and 0.0341 for the high-wetness state. The GSIM and GRDC observed-flow anchors showed the same direction (GSIM219 basin average = 0.1549; GRDC1736 station point = 0.1549; Fig. 1).

![Figure 1. Threshold-discount estimand and evidence roles](../main_text_v3_figures/figures/Figure1_v3_threshold_discount_evidence.png)

### The global layer is validity-filtered, not unbounded

The full45 design is global in planned input, but the manuscript evidence is filtered by data readiness. The retained analysis layer includes 92/360 tiles and 6/7 represented regions, with a maximum ready-tile regional share of 0.337. The Pacific margin has zero analysis-ready tiles in this package. This boundary is part of the result: the global claim is a validity-filtered modelled-flow claim, not a claim that every planned tile independently supports the threshold discount (Fig. 2).

![Figure 2. Global input and validity-filtered analysis-ready support](../main_text_v3_figures/figures/Figure2_v3_input_and_ready_support.png)

### Threshold discount is concentrated in the upper tail

The Q80 row blocks a broad high-flow-threshold claim. At p=0.10, Q80 is negative (-0.0246), whereas Q90 is positive and Q95 remains positive across target probabilities (p=0.05: 0.3428, p=0.10: 0.7538, p=0.15: 0.3864). We therefore interpret the response as a tail-specific threshold discount. The supported claim is Q90/Q95 monthly tail high-flow risk, with Q80 retained as an explicit negative boundary (Fig. 3).

![Figure 3. Tail-specific threshold response](../main_text_v3_figures/figures/Figure3_v3_tail_specificity.png)

### Controls reduce seasonality, regional-concentration and rainfall-imbalance alternatives

The Q90 discount was positive in each era (1981-1994: 0.1288, 1995-2009: 0.4151, 2010-2024: 0.3683) and after leaving out each represented region. A within-month wetness permutation produced a null p95 of 0.1819, below the observed Q90 estimate of 0.3239. Rainfall-intensity matching retained a positive discount of 0.3049, with bootstrap p05-p95 bounds of 0.1946-0.3850. These controls reduce the main artifact explanations while stopping short of causal attribution (Fig. 4).

![Figure 4. Main reviewer controls](../main_text_v3_figures/figures/Figure4_v3_reviewer_controls.png)

### Wetness adds modest monthly event-risk identification value

The rainfall-plus-wetness specification improved monthly event-risk identification relative to rainfall-only baselines. In blocked validation summaries, median AUC gain was 0.0246, median Brier-score reduction was 0.0027, and median top-risk event-capture gain was 0.0526. Observed-anchor validation was directionally supportive but remains an anchor rather than a replacement for the global modelled-flow layer (Fig. 5).

![Figure 5. Monthly event-risk identification value](../main_text_v3_figures/figures/Figure5_v3_actionable_value.png)
