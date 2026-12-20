# NeuroTouch — Milestone 4c Specification
## Information-Theoretic Sensory Encoding Benchmark

**Status:** Revised specification (v1.1) after independent adversarial review — **ready for implementation approval.**  
**Scope:** Formalizes the research hypothesis, message representation, competing encoding architectures, controlled experimental protocol, information-theoretic metrics, bias correction, statistical validation, and implementation breakdown.  
**Important boundary:** All measurements characterize **simulated information transmission through NeuroTouch's artificial neural channels** (currently single-compartment squid Hodgkin–Huxley neurons + directed exponential synapses). They do **not** measure or establish human sensory perception or real-world human-computer communication.

---

## 1. Research Hypothesis & Core Distinctions

### 1.1 Primary Hypothesis ($H_1$)
> Under identical stimulus-window duration, matched channel count, matched total injected charge/RMS current budget, controlled noise/jitter, and downstream synaptic filtering, **hybrid phasic–tonic and temporal/frequency encodings** will achieve higher bias-corrected mutual information ($\hat{I}_{\text{MM}}$), higher information transmission rate (bits/s), and lower decoding latency than a **static amplitude/rate-only baseline**.

### 1.2 Null Hypothesis ($H_0$)
> No candidate encoding outperforms its channel-matched static amplitude/rate-only baseline on a **paired permutation test** of the per-encoder difference ($\Delta \hat{I}_{\text{MM}}$, $\Delta \text{ITR}$, $\Delta t_{90}$) after **Holm–Bonferroni correction** ($\alpha = 0.05$) under matched total charge/energy and duration constraints.

### 1.3 Three Quantities That Must Never Be Conflated
1. **Simulated neural information ($I(S; R)$):** Mutual information between input symbol $S$ and the *raw spike-train representation* $R$ emitted by the simulated population (upper bound on what a decoder can extract from $R$).
2. **Decoded information ($I(S; \hat{S})$):** Mutual information (and practical classification accuracy) between true symbol $S$ and a specific decoder's predicted symbol $\hat{S}$. By the Data Processing Inequality, $I(S; \hat{S}) \le I(S; R)$ (in expectation; finite-sample estimates can vary due to variance).
3. **Human sensory perception:** Subjective discriminability, learning, comfort, and usability experienced by a human observer. **Out of scope** for software-only benchmarks; requires future psychophysical or hardware studies.

---

## 2. Benchmark Architecture

```text
Digital Message S ∈ {0, ..., K-1}
        │
        ▼
  [Encoder E_m]          Maps symbol S → virtual stimulus x_S(t), v_S(t)
        │                (matched window T_win, bounded amplitude/energy)
        ▼
  [Transduction Layer]   Maps mechanical input → receptor currents I_r(t)
        │                (SA-I-like, RA-I-like, or mixed population)
        ▼
  [Noise / Jitter]       Controlled additive current noise +/or spike-time jitter
        │                (seeded PRNG; isolated conditions)
        ▼
  [Neural Channel]       Hodgkin–Huxley cell(s) + optional directed E/I network
        │                (fixed-step RK4, validated baseline)
        ▼
  [Spike Representation] Population spike times {t_k^{(c)}} → feature vector R
        │
        ├──► Direct MI estimator (Miller–Madow / Panzeri–Treves checks)
        └──► Held-out Decoder D → predicted symbol Ŝ
                  └──► Confusion matrix, accuracy, I(S; Ŝ), ITR, latency
```

---

## 3. Digital Message Representation

- **Discrete symbol alphabet:** $\mathcal{S} = \{0, 1, \dots, K-1\}$ with **uniform prior** $P(S = s) = 1/K$ so stimulus entropy is exact:
  $$I_S = -\sum_{s=0}^{K-1} P(s)\log_2 P(s) = \log_2 K \text{ bits}$$
- **Default benchmark alphabet sizes:**
  - $K = 4$ ($I_S = 2.0\text{ bits}$) — primary fast benchmark (matches 4-class tactile HCI evaluations).
  - $K = 8$ ($I_S = 3.0\text{ bits}$) — harder capacity-saturation sweep (probes Miller-scale limits and adaptation collisions).
- **Trial structure:** Fixed trial duration $T_{\text{trial}}$ (e.g., $T_{\text{pre}} = 10\text{ ms}$, active stimulus window $T_{\text{win}} = 80\text{ ms}$, post-stimulus tail $T_{\text{post}} = 20\text{ ms}$, total $110\text{ ms}$). All encoders share identical $T_{\text{trial}}$ and integration step $\Delta t = 0.01\text{ ms}$.
- **Total energy / charge normalization constraint:** Encoders must be constrained by a **total budget summed across all active channels**—not only per-cell peak $I_{\max}$—reporting both total injected charge $Q_s = \sum_c \int I_c(t)\,dt$ and total RMS current $I_{\text{rms},s} = \sqrt{\frac{1}{T_{\text{win}}} \sum_c \int I_c(t)^2\,dt}$ per symbol. Primary comparisons enforce matched mean $I_{\text{rms}}$ across compared encoders so multi-channel or sustained encoders cannot win via extra injected energy.

---

## 4. Candidate Encoding Architectures & Channel-Matched Comparisons

All encoders map $s \in \{0, \dots, K-1\}$ to a deterministic sensory stimulus waveform within $T_{\text{win}}$:

| ID | Encoding Scheme | Physical / Current Mechanism | Channels | Matched Baseline |
|---|---|---|---|---|
| **E0** | **Static Amplitude (Rate Baseline)** | Constant hold depth $x_s$ (smooth ramp, long hold) | 1 (SA-I-like) | — |
| **E1** | **Phasic Velocity / Transient** | Fixed depth, distinct press/release ramp speeds $v_s$ | 1 (RA-I-like) | vs. E0 (1-cell) |
| **E2** | **Vibrotactile Frequency / Phase** | Sinusoidal vibration at distinct frequencies $f_s$ (matched amplitude) | 1 (RA-I-like / dynamic) | vs. E0 (1-cell) |
| **E3** | **Hybrid SA-I + RA-I Dual-Channel** | Joint (depth $x_s$, ramp/vibration $f_s$) driving paired SA-I + RA-I cells | 2 (mixed) | vs. E0-2ch (2-cell static) |
| **E4** | **Sequential Spatiotemporal Pattern** | Fixed-duration pulses routed sequentially across $M$ spatial channels in distinct orders | $M$ (network) | vs. E0-$M$ch ($M$-cell static) |

*Channel-matching rule:* Primary hypothesis tests **never** compare raw $\hat{I}_{\text{MM}}$ of a 2-cell or $M$-cell encoder directly against a 1-cell encoder. Multi-channel encoders (E3, E4) are benchmarked against channel-matched static baselines (`E0-2ch`, `E0-Mch`) under the same total charge/RMS budget to isolate hybrid/spatiotemporal coding gains from raw dimensionality and SNR.

---

## 5. Mathematical Definitions & Evaluation Metrics

### 5.1 Confusion Matrix & Practical Classification Accuracy
From held-out test trials $(s_n, \hat{s}_n)$, build empirical counts $n_{i,j}$ (true $i$, predicted $j$) with total trials $n = \sum_{i,j} n_{i,j}$:
$$\text{Accuracy} = \frac{1}{n}\sum_{i=0}^{K-1} n_{i,i}$$
Report both **overall accuracy** and **per-symbol F1 / confusion matrix** so symmetric confusions (e.g., adjacent intensities) are visible.

### 5.2 Mutual Information (Bits) — Decoded & Neural
Using the confusion matrix empirical probabilities $\hat{P}(s_i, \hat{s}_j) = n_{i,j}/n$ (**Tan et al., 2020**):
$$\hat{I}_{\text{MLE}}(S; \hat{S}) = \sum_{i,j} \hat{P}(s_i, \hat{s}_j)\log_2 \frac{\hat{P}(s_i, \hat{s}_j)}{\hat{P}(s_i)\hat{P}(\hat{s}_j)}$$
Note that:
- $0 \le I(S; \hat{S}) \le I_S = \log_2 K$.
- High accuracy implies high $I(S; \hat{S})$, **but they are distinct**: a decoder that systematically swaps two symbols has `0%` accuracy on those symbols yet loses `0` bits of mutual information! Reporting both prevents misinterpretation.

### 5.3 Sampling-Bias Correction
Finite-sample plug-in entropy estimators are **systematically negatively biased** (**Miller, 1955**; **Paninski, 2003**; **Panzeri et al., 2007**, DOI: `10.1152/jn.00559.2007`), which causes plug-in mutual information $\hat{I}_{\text{MLE}}$ to be **positively biased** (especially when $n$ is small relative to the number of response states).

Milestone 4c specifies:
1. **Miller–Madow corrected estimator with exact stratified prior ($\hat{I}_{\text{MM}}$):**
   Because §6.1 enforces exact equal counts $n/K$ per class, $H(S) = \log_2 K$ has **zero sampling bias**. Do **not** apply Miller–Madow to the stratified $S$ marginal (which would artificially inflate $\hat{I}_{\text{MM}}$ by $\frac{K-1}{2n\ln 2}$ bits). Apply the correction only to the empirical $\hat{S}$ and $(S, \hat{S})$ entropies:
   $$\hat{H}_{\text{MM}}(X) = \hat{H}_{\text{MLE}}(X) + \frac{\tilde{K}_X - 1}{2n \ln 2} \quad (\text{bits})$$
   $$\hat{I}_{\text{MM}}(S; \hat{S}) = \log_2 K + \hat{H}_{\text{MM}}(\hat{S}) - \hat{H}_{\text{MM}}(S, \hat{S}) = \hat{I}_{\text{MLE}}(S; \hat{S}) - \frac{\tilde{K}_{S,\hat{S}} - \tilde{K}_{\hat{S}}}{2n\ln 2}$$
   where $\tilde{K}_X$ is the number of non-empty observed bins.
   - *Bound & reporting rule:* Report both the **raw** $\hat{I}_{\text{MM}}$ (unclamped, required for unbiased null-distribution centering) and the **display/ITR value** $\mathrm{clip}(\hat{I}_{\text{MM}}, 0, \log_2 K)$, explicitly flagging any run where raw $\hat{I}_{\text{MM}} > \log_2 K$ (possible in noiseless diagonal confusion matrices) or raw $\hat{I}_{\text{MM}} < 0$ (possible under the null).
   - *Sample-size rule:* Evaluate the pooled confusion-matrix estimator only when $n \ge 5 K^2$ ($n \ge 80$ for $K=4$, $n \ge 320$ for $K=8$; recommended defaults: $n = 200$ for $K=4$, $n = 400$ for $K=8$). Do **not** report unpooled per-fold $\hat{I}_{\text{MM}}$ when $n_{\text{fold}} < 5 K^2$.
2. **Estimator-floor permutation check:**
   Randomly permute predicted labels relative to true labels (1,000 permutations) to verify the raw $\hat{I}_{\text{MM}}$ null centers near `0` bits and record its 95th percentile as the empirical floor.
3. **High-dimensional spike-word caveat:**
   For direct spike-word $I(S; R)$, bin counts grow rapidly with window length, making naive $\hat{H}_{\text{MM}}$ unreliable when $n \sim m$ (**Panzeri et al., 2007**). Restrict direct binned $I(S; R)$ to compact low-dimensional features and use strictly held-out decoding for higher-dimensional spike trains.

### 5.4 Information Transmission Rate (ITR, bits/s)
Two distinct definitions must be reported clearly (using clamped $\hat{I}_{\text{MM}}$):
- **Window-normalized rate:** $\text{ITR}_{\text{win}} = \mathrm{clip}(\hat{I}_{\text{MM}}, 0, \log_2 K) / (T_{\text{win}} / 1000)$ (bits/s, upper bound without tail/reset).
- **Full-trial rate:** $\text{ITR}_{\text{trial}} = \mathrm{clip}(\hat{I}_{\text{MM}}, 0, \log_2 K) / (T_{\text{trial}} / 1000)$ (bits/s, includes recovery/tail window).

### 5.5 Decoding Latency ($t_{90}$)
Anchor $t = 0$ explicitly to **stimulus onset** (i.e., after $T_{\text{pre}} = 10\text{ ms}$). For each endpoint $t \in (0, T_{\text{win}} + T_{\text{post}}]$, compute cumulative held-out $\hat{I}_{\text{MM}}(t)$ using only spikes occurring at $\tau \le t$ (including $T_{\text{post}}$ so delayed synaptic spikes in E4 are captured).
- Define **$t_{90}$ (ms)** as the **earliest time** where $\hat{I}_{\text{MM}}(t) \ge 0.9\,\hat{I}_{\text{MM}}(T_{\text{final}})$ **and remains above that threshold** through $T_{\text{final}}$.
- Return **`None` / `NaN`** if $\hat{I}_{\text{MM}}(T_{\text{final}}) \le 0$ or fails to exceed the permutation null's 95th-percentile floor.

### 5.6 Electrophysiological Coding & Robustness Metrics
- **Spike-count efficiency:** $\mathrm{clip}(\hat{I}_{\text{MM}}, 0, \log_2 K)$ per evoked spike (`bits/spike`).
- **Noise robustness curve:** $\hat{I}_{\text{MM}}$ and accuracy versus additive Gaussian current noise $\sigma_I \in \{0, 0.5, 1.0, 2.0, 4.0\}\,\mu\text{A/cm}^2$.
- **Temporal jitter sensitivity:** Apply i.i.d. Gaussian spike-time jitter $\sigma_t \in \{0, 0.2, 0.5, 1.0, 2.0, 5.0\}\,\text{ms}$ **unclipped inside the full trial buffer** (so $T_{\text{pre}} = 10\text{ ms}$ absorbs negative shifts near onset without creating a pile-up at $t = 0$). Report the fraction of spikes crossing buffer boundaries if any occur, and note explicitly that re-sorting jittered spikes can destroy spike identity and produce sub-refractory ISIs.
- **Adaptation / history effects:** Compare isolated trials against back-to-back symbol sequences across inter-stimulus intervals chosen relative to the squid HH ($6.3\,^\circ\text{C}$) refractory timescale (e.g., $\text{ISI}_{\text{stim}} \in \{10, 20, 40\}\,\text{ms}$, noting any condition that falls inside the HH refractory window).

---

## 6. Controlled Experimental Protocol & Leakage Prevention

1. **Identical message distribution:** All encoders receive the exact same stratified sequence of $n$ symbols (equal counts $n/K$ per class).
2. **Deterministic seeding:** Every trial noise stream, jitter draw, and train/test split uses an explicit `numpy.random.default_rng(seed)` recorded verbatim in `config.json`.
3. **Strict train / test separation (zero leakage):**
   - Use **repeated stratified $k$-fold CV** (e.g., $5 \times 5$ repeats) for variance estimation across splits; report pooled OOF metrics while explicitly noting that OOF predictions share overlapping training sets ($\frac{k-2}{k-1}$ overlap).
   - Any feature scaling, bin-edge fitting, template centroids, or decoder weights are fitted **exclusively on the training fold**.
   - **Confusion matrices, accuracy, $\hat{I}_{\text{MLE}}$, and $\hat{I}_{\text{MM}}$ are computed exclusively on out-of-fold / held-out test predictions.**
4. **Simple, matched-capacity baseline decoders:**
   - **Rate-only decoder:** Nearest centroid / Gaussian Naive Bayes on per-cell spike counts.
   - **Temporal decoder:** Regularized linear / nearest-centroid classifier on compact timing features `(spike_count, first_spike_latency, mean_isi, vector_strength)` so decoder capacity differences do not confound encoder rankings.
5. **Reproducibility artifacts:** Every benchmark run writes `config.json`, `results.json` (raw + clamped MI, CIs, confusion matrices, pre-CV and post-decode permutation nulls), `summary.csv`, and diagnostic PNG plots.

---

## 7. Statistical Methodology

- **Uncertainty quantification:** Compute empirical spread across **repeated stratified CV splits** (or a block/fold-aware resampling procedure that refits decoders per resample) rather than naive bootstrapping of pooled OOF predictions.
- **Hypothesis testing:** Paired permutation tests comparing each candidate encoder against its **channel-matched baseline** (E1/E2 vs. E0; E3 vs. E0-2ch; E4 vs. E0-$M$ch) on matched trial sequences; report effect sizes ($\Delta \hat{I}_{\text{MM}}$ in bits, $\Delta t_{90}$ in ms) and Holm–Bonferroni corrected $p$-values ($\alpha = 0.05$).
- **Pre-CV leakage check (mandatory):** Randomly permute true labels $S$ **before** cross-validation, scaling, and decoder fitting. Leakage-free pipelines must yield accuracy near $1/K$ and raw $\hat{I}_{\text{MM}}$ centered near `0` bits.

---

## 8. Validation Requirements (Unit & Integration Tests)

Before trusting any benchmark number:
1. **Entropy & MI unit tests:** Known analytical joint distributions (identity matrix $\Rightarrow I = \log_2 K$ bits; independent uniform $\Rightarrow I = 0$ bits; deterministic permutation $\Rightarrow$ accuracy `0` but $I = \log_2 K$ bits).
2. **Bias-correction test:** Independent random labels across small/medium $n$ verify $\hat{I}_{\text{MM}} < \hat{I}_{\text{MLE}}$ and moves closer to `0`.
3. **Zero-leakage test:** Passing pure random noise features yields CV accuracy near $1/K$ and $\hat{I}_{\text{MM}} \approx 0$.
4. **Determinism test:** Running the benchmark twice with identical seed produces byte-for-byte identical `results.json` and `summary.csv`.
5. **Baseline preservation:** All existing `128` NeuroTouch tests continue to pass untouched.

---

## 9. Proposed Implementation Breakdown (Post-Approval)

| Step | File(s) | Scope | Depends On |
|---|---|---|---|
| **1** | `src/simulation/touch.py` | Add `SinusoidalVibration`, `RampHoldRelease`, and `MultiStepIndentation` (Milestone 4b) | None |
| **2** | `src/simulation/analysis.py` | Add `isi_stats`, `adaptation_index`, `vector_strength` (Milestone 4b) | None |
| **3** | `src/simulation/encoding.py` | New module: symbol alphabet, encoders E0–E4, noise/jitter helpers | Step 1 |
| **4** | `src/simulation/information.py` | New module: confusion matrix, `mutual_information_mle`, `mutual_information_mm`, bootstrap CI, permutation null, ITR, latency curve | None |
| **5** | `tests/test_touch.py`, `tests/test_information.py`, `tests/test_encoding_benchmark.py` | Full unit + leakage + determinism tests | Steps 1–4 |
| **6** | `experiments/09_tactile_stimulus_encoding.py` & `experiments/10_encoding_benchmark.py` | Sweep plots + full E0–E4 benchmark outputs | Steps 1–5 |
| **7** | `docs/equations.md`, `docs/architecture.md`, `docs/validation.md`, `README.md` | Document equations, measured results, and scope caveats | Step 6 |

---

## 10. Expected Limitations

1. **Squid giant axon channel:** Still uses HH (1952) parameters at $6.3\,^\circ\text{C}$, whose absolute spike latencies, firing rates, and refractory durations differ from mammalian A$\beta$ tactile afferents.
2. **Reduced-order transduction:** Illustrative static/dynamic mappings omit skin viscoelasticity, PIEZO2 channel kinetics, and multi-timescale Merkel adaptation (to be addressed in Milestone 5+).
3. **Finite-sample estimator limits:** Even with Miller–Madow correction, high-dimensional response spaces with limited trials remain bias-prone (**Panzeri et al., 2007**); therefore $n$ must scale appropriately with $K$ and feature dimensionality.
4. **No human-in-the-loop validation:** High $\hat{I}_{\text{MM}}$ in simulation proves only that the *artificial neural channel* preserves symbol distinguishability—not that a human could learn, perceive, or comfortably use that encoding.

---

## 11. References

1. Miller, G. A. (1955). Note on the bias of information estimates. *Information Theory in Psychology: Problems and Methods*, 95–100.
2. Paninski, L. (2003). Estimation of entropy and mutual information. *Neural Computation*, 15(6), 1191–1253.
3. Panzeri, S., Senatore, R., Montemurro, M. A., & Petersen, R. S. (2007). Correcting for the sampling bias problem in spike train information measures. *Journal of Neurophysiology*, 98(3), 1064–1072. `https://doi.org/10.1152/jn.00559.2007`
4. Tan, H. Z., et al. (2020). Methodology for Maximizing Information Transmission of Haptic Devices. *Proceedings of the IEEE*. `https://engineering.purdue.edu/~hongtan/pubs/PDFfiles/Tan-etal_PIEEE2020.pdf`
5. Mackevicius, E. L., Best, M. D., Saal, H. P., & Bensmaia, S. J. (2012). Millisecond precision spike timing shapes tactile perception. *Journal of Neuroscience*, 32(44), 15309–15317. `https://doi.org/10.1523/JNEUROSCI.2161-12.2012`
6. Saal, H. P., Delhaye, B. P., Rayhaun, B. C., & Bensmaia, S. J. (2017). Simulating tactile signals from the whole hand with millisecond precision. *PNAS*, 114(28), E5693–E5702. `https://doi.org/10.1073/pnas.1704856114`
