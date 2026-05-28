# Hydrologic memory discounts rainfall thresholds for tail high-flow risk

## Abstract

Rainfall intensity is a central predictor of high-flow risk, but antecedent wetness can change how much rainfall is needed to reach a hazardous flow state. Here we define a rainfall-threshold discount for monthly high-flow risk and estimate it over a global GloFAS modelled-flow layer from 1981 to 2024, with GSIM and GRDC observed-flow anchors. In the validity-filtered full45 layer, 92 of 360 planned tiles are analysis-ready. At Q90 and target probability p=0.10, high antecedent root-zone wetness discounts the rainfall threshold by 0.3239 percentile units, with a positive bootstrap interval. The result is tail-specific: Q95 estimates remain positive, whereas Q80 is a negative boundary. Era, leave-region, within-month permutation and rainfall-intensity matched controls support the threshold-response interpretation. Wetness also adds modest risk-identification value beyond rainfall alone. These findings frame hydrologic memory as a bounded monthly threshold modifier for tail high-flow risk.

## Introduction

High-flow risk is often interpreted through rainfall amount. Yet rainfall does not act on a blank hydrologic surface. Root-zone wetness stores antecedent hydroclimatic memory and can alter the rainfall-to-flow transition by changing how much additional rainfall is required to reach a high-flow state. This state dependence is well recognized in local hydrology, but it is less often expressed as a global threshold-response quantity that can be compared across evidence layers and tested against practical event-risk identification.

We ask whether antecedent root-zone wetness discounts the monthly rainfall threshold required to reach tail high-flow risk. The object is not the timing of individual events, but the rainfall percentile needed to reach the same monthly high-flow probability under different wetness states. This framing turns hydrologic memory into an estimable threshold modifier: if high antecedent wetness lowers the rainfall threshold for a fixed high-flow probability, then rainfall-only risk framing misses a state-dependent part of the risk surface.

The study uses a mixed evidence hierarchy. A GloFAS modelled-flow layer over 1981-2024 carries the global full-period claim. GSIM and GRDC observed-flow analyses act as anchors for direction and practical value. We explicitly retain validity boundaries, including the 92/360 analysis-ready filter, the Pacific-margin zero-ready status and the Q80 negative result. The contribution is therefore bounded: hydrologic memory discounts monthly Q90/Q95 tail high-flow thresholds and improves monthly event-risk identification, without implying sub-monthly event timing or causal attribution.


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


## Discussion

The results support a threshold view of hydrologic memory. Antecedent wetness changes the rainfall percentile required to reach tail high-flow risk in the global modelled-flow layer, and the same direction appears in observed-flow anchors. A threshold discount is directly interpretable: under wet antecedent conditions, less rainfall is required to reach the same monthly Q90 high-flow probability.

The strongest evidence is not an unrestricted high-flow rule. Q80 is negative and must remain visible. The supported response is tail-specific, with Q90 and Q95 carrying the manuscript claim. This boundary makes the result sharper: hydrologic memory does not uniformly shift every high-flow definition, but becomes consequential in the upper tail where small distributional shifts change exceedance risk.

The main limitation is the evidence hierarchy. GloFAS provides global full-period modelled-flow coverage, while GSIM and GRDC provide observed-flow anchors rather than full global observed replication. The 92/360 validity filter and Pacific-margin zero-ready status also constrain spatial generality. These limitations do not erase the main result, because the primary estimate remains positive under era, leave-region, permutation and rainfall-matched controls; they set the correct claim ceiling.

The actionable-value test gives the result practical meaning without overstating it. Wetness adds modest but stable monthly risk-identification value beyond rainfall alone. That is sufficient for a water-risk threshold argument, but not for a sub-monthly operational warning claim. Future work should extend the observed-flow anchor window and test whether threshold discounts also appear in independent flood-footprint products or basin-specific forecasting systems.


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


## Data availability

This study uses derived analysis-ready tables from GloFAS, CHIRPS, GLEAM, GSIM and GRDC processing layers. Raw provider data are not redistributed. A bounded public release package containing selected derived figure source-data files, provenance manifests and release notes is available at [https://github.com/no838/flood-gnn-wetness-threshold-release](https://github.com/no838/flood-gnn-wetness-threshold-release). Full reruns still require obtaining provider-controlled source data from the official archives.

## Code availability

Selected Python scripts used to assemble the released manuscript figures, source-data maps and release manifests are available at [https://github.com/no838/flood-gnn-wetness-threshold-release](https://github.com/no838/flood-gnn-wetness-threshold-release). The public repository is a bounded Line A release package and does not include raw provider archives, large caches or unrestricted full-rerun inputs.

## Acknowledgements

This study was supported by the 2024 Science and Technology Major Special Project of the Shenzhen Municipal Science and Technology Innovation Bureau (project no. KJZD20240903103300002).

## Declaration of competing interests

The author declares no competing interests.

## Figure captions

### Figure 1
Figure 1. Threshold-discount estimand and evidence roles.
Panel A shows Q90, p=0.10 threshold-discount estimates and bootstrap p05-p95 intervals for the full45 modelled-flow layer, the GSIM observed anchor and the GRDC observed support layer. Panel B shows the selected reference and high-wetness rainfall thresholds that define the GloFAS discount. Panel C records the evidence hierarchy and Q80 boundary. The allowed claim is monthly threshold discount for tail high-flow risk.

### Figure 2
Figure 2. Global input and validity-filtered analysis-ready support.
Panel A shows all 360 input tiles in grey and the 92 analysis-ready tiles in colour. Panel B reports ready-tile share by region. Panel C summarizes the support boundary: 92/360 ready tiles, 6/7 represented regions, maximum ready-region share 0.337, and Pacific-margin zero-ready status. The figure supports a validity-filtered global modelled-flow claim.

### Figure 3
Figure 3. Tail-specific threshold response.
Panel A shows the Q80/Q90/Q95 by target-probability threshold-discount grid. Panel B isolates p=0.10 and keeps Q80 negative as the boundary. Panel C shows the primary Q90 bootstrap interval and Q95 support across target probabilities. The claim is Q90/Q95 tail specificity, not every high-flow definition.

### Figure 4
Figure 4. Main reviewer controls.
Panel A shows positive era-specific Q90 discounts. Panel B shows positive leave-region estimates, with the full45 estimate marked by a dashed line. Panel C compares the observed Q90 estimate with the within-month wetness-permutation null. Panel D shows that rainfall-intensity matching retains a positive Q90 discount (0.3049; bootstrap p05-p95 0.1946-0.3850).

### Figure 5
Figure 5. Monthly event-risk identification value.
Panel A reports modelled-flow blocked-validation gains for rainfall-plus-wetness and rainfall-by-wetness models. Panel B reports observed-anchor gains for the rainfall-plus-wetness model. Panel C records validation support for the rainfall-plus-wetness specification: 7 blocked tests, AUC positive share 0.86, Brier positive share 1.00, and top-risk capture gain 0.053.
