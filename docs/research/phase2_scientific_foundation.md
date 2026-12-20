# NeuroTouch — Phase 2 Scientific Foundation & Literature Review

**Status:** Research & scientific evaluation only (no biological models modified or added).  
**Scope:** Establishes the literature base, mathematical formulations, candidate experimental datasets, computational model comparison, and recommended Milestone 5 architecture for NeuroTouch (`~/Documents/neurotouch`).  
**Baseline:** Validated single-compartment Hodgkin–Huxley (1952) squid giant axon model + directed exponential conductance synapses + reduced-order illustrative `IndentationProtocol` / `SAITransductionCurrent` / `RAITransductionCurrent` (128 passing tests).

---

## 1. Literature Review: Biological Tactile Mechanoreception

### 1.1 Low-Threshold Mechanoreceptor (LTMR) Classes in Glabrous Skin

In human glabrous skin, microneurography from the median nerve separates low-threshold mechanoreceptive units into four primary classes based on adaptation rate and receptive-field structure (**Johansson & Vallbo, 1979**, DOI: `10.1113/jphysiol.1979.sp012619`; **Abraira & Ginty, 2013**, DOI: `10.1016/j.neuron.2013.07.051`). Unit density increases steeply proximo-distally across the human hand—relative densities of **1 : 1.6 : 4.2** from palm to finger shaft to fingertip—with estimated absolute densities reaching **241 units/cm²** at the fingertip versus **58 units/cm²** in the palm (**Johansson & Vallbo, 1979**). This distal concentration is driven primarily by SA-I and RA-I units, which have small, well-defined receptive fields and support fine spatial acuity.

| Afferent Class | End Organ | Adaptation | Spatial Acuity / RF | Primary Coding Role |
|---|---|---|---|---|
| **SA-I** | Merkel cell–neurite complex | Slowly adapting | Small, sharply defined | Sustained indentation, edges, form, coarse texture |
| **RA-I** | Meissner corpuscle | Rapidly adapting | Small, well defined | Skin motion/velocity, low-frequency flutter, slip |
| **PC (RA-II)** | Pacinian corpuscle | Very rapidly adapting | Large, diffuse (no sharp hotspot) | High-frequency vibration, fine surface texture |
| **SA-II** | Ruffini-like ending | Slowly adapting | Large, diffuse | Skin stretch, lateral force (not primary focus of Milestone 4b/5) |

### 1.2 Slowly Adapting Type I (SA-I) Mechanoreceptors

- **Biology:** SA-I afferents innervate epidermal Merkel cell–neurite complexes. Both the Merkel cell and the sensory neurite participate in mechanosensation (**Woo et al., 2014**, *Nature*, DOI: `10.1038/nature13251` — abstract notes Piezo2 is required for Merkel-cell mechanotransduction; **Wellnitz et al., 2010**, *J. Neurophysiol.* 103:3378–3388, noted in review).
- **Firing behaviour:** SA-I units respond strongly to indentation onset (dynamic phase) and maintain sustained, often irregular firing throughout a static hold (static phase).
- **Multi-timescale adaptation:** Computational reconstruction of Merkel cell–neurite recordings (**Gerling et al., 2018**, *PLoS Comput. Biol.*, DOI: `10.1371/journal.pcbi.1006264`) showed that rapidly inactivating neurite currents alone cannot account for sustained SA-I encoding; multiple adaptive mechanisms operating across distinct timescales are required:
  - Rapidly inactivating (RI) component: fitted trace time constant $\tau_{\text{RI}}$ mean **8 ms** (SD **5 ms**) in Table 2 of Gerling et al. (2018).
  - Slowly inactivating (SI) component (isolated Merkel cell potentials): fitted trace time constant $\tau_{\text{SI}}$ mean **200 ms** (SD **150 ms**) in Table 3 of Gerling et al. (2018).
  - Ultra-slowly inactivating (USI) component: sustains prolonged firing beyond the SI decay window.
- **Implication for NeuroTouch:** Our current `SAITransductionCurrent` ($k_s x + k_d |v_x|$) captures only the *qualitative* static + dynamic distinction; it omits multi-timescale current decay, membrane-driven adaptation, and irregular ISI statistics.

### 1.3 Rapidly Adapting Type I (RA-I) Mechanoreceptors

- **Biology:** RA-I afferents terminate in Meissner corpuscles located superficially in dermal papillae. They act as mechanical high-pass filters sensitive to skin deformation velocity and dynamic indentation changes.
- **Firing behaviour:** RA-I units fire transient bursts at stimulus onset and offset (release) and fall silent during steady, sustained indentation. In flutter–vibration tasks (**Talbot et al., 1968**, *J. Neurophysiol.*, DOI: `10.1152/jn.1968.31.2.301`), RA-I afferents govern low-frequency flutter sensitivity and entrain (phase-lock) to periodic skin motion.
- **Implication for NeuroTouch:** Our drafted `RAITransductionCurrent` ($k_d |v_x|$) reproduces onset/offset firing with zero steady-hold drive, which is a reasonable phenomenological starting point—but real RA-I encoding also exhibits direction/compression asymmetries, frequency-dependent bandpass tuning, and cycle-by-cycle phase-locking jitter.

### 1.4 Pacinian Corpuscles (PC / RA-II)

- **Biology:** PCs are deeply seated encapsulated endings with concentric lamellae surrounding an unmyelinated nerve terminal. The layered capsule acts as a viscoelastic mechanical filter that strongly attenuates low-frequency sustained indentation while passing high-frequency vibrations (**Biswas et al., 2015a**, *IEEE Trans. Haptics*, DOI: `10.1109/TOH.2014.2369416`; **Biswas et al., 2015b**, *IEEE Trans. Haptics*, DOI: `10.1109/TOH.2014.2369422`).
- **Coding role:** PCs exhibit large receptive fields without sharp hotspots, high temporal precision (millisecond-scale spike timing), and strong phase-locking to high-frequency vibrotactile stimuli and fine surface textures (**Mackevicius et al., 2012**, *J. Neurosci.*, DOI: `10.1523/JNEUROSCI.2161-12.2012`).
- **Implication for NeuroTouch:** Modelling PCs requires frequency-selective mechanical filtering (bandpass/high-pass rather than pure $|v_x|$), which should be treated as a separate transduction class from RA-I.

### 1.5 Mechanotransduction and PIEZO2

- **Molecular basis:** **PIEZO2** is the principal mechanically activated cation channel required for light-touch sensation in mice (**Ranade et al., 2014**, *Nature*, DOI: `10.1038/nature13980`) and is required for Merkel-cell mechanotransduction (**Woo et al., 2014**, *Nature*, DOI: `10.1038/nature13251`).
- **Distinction from current code:** Current NeuroTouch simulations bypass mechanosensitive channel gating entirely and inject a prescribed current $I_{\text{touch}}(t)$ directly into a squid giant axon (`HodgkinHuxleyNeuron`). Modeling true PIEZO2 biophysics (tension/strain gating, inactivation, and non-selective cation reversal) requires an additional conductance state and mechanical strain coupling that should not be guessed without citing voltage-clamp / pressure-clamp recordings.

### 1.6 Tactile Vibration Encoding and Millisecond Spike Timing

- **Dual coding:** Classical primate studies established that tactile perception relies on both **firing rate** (intensity coding; **Muniak et al., 2007**, *J. Neurosci.*, DOI: `10.1523/JNEUROSCI.1486-07.2007`) and **precise spike timing** (**Talbot et al., 1968**; **Mackevicius et al., 2012**).
- **Quantitative evidence for timing:** In **Mackevicius et al. (2012)** (*J. Neurosci.* 32(44):15309–15317), incorporating millisecond-resolution spike timing (rather than mean firing rate alone) strongly improved stimulus classification—most dramatically for PC, intermediately for RA, and least for SA-I fibers. Crucially, a temporal code explained **94% of variance** in human perceived dissimilarity ratings between vibrotactile stimuli (such as a 150 Hz sinusoid vs. a 100/200 Hz diharmonic with similar mean rates), whereas a rate code explained only **5%**.
- **Design takeaway:** Any NeuroTouch analysis layer (Milestone 4b) must measure **temporal structure** (ISIs, CV, phase-locking, vector strength)—mean firing rate alone misses the dominant information channel of RA-I and PC afferents.

### 1.7 Sensory Afferent Electrophysiology

- Mammalian myelinated A$\beta$ tactile afferents differ substantially from the 1952 squid giant axon (`SQUID_AXON_HH1952`, $6.3\,^\circ\text{C}$): mammalian body temperature is much higher, spike widths are narrower, ion-channel complements include diverse voltage-gated $\text{Na}^+$ isoforms, $\text{K}^+$ channels, and adaptation currents, and action potential initiation occurs at specialized unmyelinated terminals/heminodes rather than an isopotential giant axon patch.
- Therefore, **all spike-timing and frequency-response outputs from NeuroTouch Milestone 4/4b must be labeled as properties of the squid HH model driven by illustrative tactile currents**, never as validated predictions of human A$\beta$ afferents.

---

## 2. Mathematical Foundations

### 2.1 Mechanoreceptor Transduction (Phenomenological vs. Multi-Timescale)

1. **Current reduced-order mapping (`simulation/touch.py`):**
   $$I_{\text{SA-I}}(t) = k_s\,x(t) + k_d\,|v_x(t)|, \qquad I_{\text{RA-I}}(t) = k_d\,|v_x(t)|$$
   where $x(t)$ is indentation depth ($\text{mm}$), $v_x(t) = dx/dt$ ($\text{mm/ms}$), $k_s$ ($\mu\text{A/cm}^2/\text{mm}$), and $k_d$ ($\mu\text{A/cm}^2/(\text{mm/ms})$).
   - *Assumptions:* Linear superposition, instantaneous transduction, zero skin viscoelasticity, no rectification asymmetry between indentation and release, and no saturation.
   - *Limitation:* Cannot reproduce adaptation decay over tens to hundreds of milliseconds or frequency-specific bandpass tuning.

2. **Multi-timescale linear-filter generator current (Gerling et al., 2018):**
   Combines rapidly inactivating (RI), slowly inactivating (SI), and ultra-slowly inactivating (USI) components summed to produce a generator current $I_{\text{gen}}(t)$ driven by the recent time history of stimulus magnitude and rate, with exponential decay time constants $\tau_{\text{RI}}, \tau_{\text{SI}}, \tau_{\text{USI}}$ ($\text{ms}$).
   - *Strength:* Captures dynamic overshoot and sustained adaptation in Merkel cell–neurite complexes with only a handful of interpretable time constants.

3. **Linear–nonlinear / integrate-and-fire cascade (TouchSim; Saal et al., 2017, PNAS):**
   Maps spatiotemporal skin indentation $\rightarrow$ continuum-mechanics stress/strain at each receptor location $\rightarrow$ weighted linear combination of indentation, velocity, and acceleration (plus biphasic filtering) $\rightarrow$ leaky integrate-and-fire (LIF) spiking neuron with afterhyperpolarization / adaptation currents.
   - *Reported precision:* Achieves **3–8 ms** spike-timing precision for SA-I and RA models and sub-millisecond/millisecond-scale precision for PC models across diverse literature conditions (**Saal et al., 2017**, DOI: `10.1073/pnas.1704856114`).

### 2.2 Spike Generation Models

1. **Hodgkin–Huxley (1952) conductance-based model (current baseline):**
   $$C_m \frac{dV}{dt} = I_{\text{ext}} - \bar{g}_{\text{Na}} m^3 h (V - E_{\text{Na}}) - \bar{g}_{\text{K}} n^4 (V - E_{\text{K}}) - g_{\text{L}}(V - E_{\text{L}})$$
   with $\frac{dx}{dt} = \phi(\alpha_x(V)(1-x) - \beta_x(V)x)$ for $x \in \{m, h, n\}$.
   - *Units:* `ms`, `mV`, `uF/cm²`, `mS/cm²`, `uA/cm²`.
   - *Limitation:* Biophysically faithful to *squid giant axon* (`6.3 °C`), 4 ODEs per neuron, computationally heavy for large populations.

2. **Leaky Integrate-and-Fire (LIF):**
   $$\tau_m \frac{dV}{dt} = -(V - E_L) + R_m I(t), \qquad \text{if } V \ge V_{\text{th}}: \text{ emit spike, } V \leftarrow V_{\text{reset}}$$
   - *Limitation:* No spike waveform or intrinsic adaptation without adding a second state variable.

3. **Adaptive Exponential Integrate-and-Fire (AdEx; Brette & Gerstner, 2005, *J. Neurophysiol.*, DOI: `10.1152/jn.00686.2005`):**
   $$C \frac{dV}{dt} = -g_L(V - E_L) + g_L \Delta_T \exp\!\left(\frac{V - V_T}{\Delta_T}\right) - w + I(t)$$
   $$\tau_w \frac{dw}{dt} = a(V - E_L) - w$$
   On spike ($V \ge V_{\text{peak}}$): $V \leftarrow V_{\text{reset}}$, $w \leftarrow w + b$.
   - *Strength:* Smooth spike initiation + explicit subthreshold resonance ($a$) and spike-triggered adaptation ($b, \tau_w$); Brette & Gerstner (2005) showed it accurately predicts spike timing of a detailed conductance-based model (96% of spikes within $\pm 2\,\text{ms}$) with far fewer parameters.

### 2.3 Neural Coding & Adaptation Metrics (for Milestone 4b)

1. **Inter-spike interval (ISI) statistics:**
   Given ordered spike times $\{t_1, t_2, \dots, t_N\}$ ($\text{ms}$):
   $$\text{ISI}_i = t_{i+1} - t_i, \quad \mu_{\text{ISI}} = \frac{1}{N-1}\sum_i \text{ISI}_i, \quad \text{CV}_{\text{ISI}} = \frac{\sigma_{\text{ISI}}}{\mu_{\text{ISI}}}$$
   - $\text{CV} \approx 0$ indicates regular pacemaker-like firing; $\text{CV} \approx 1$ indicates Poisson-like irregularity (real SA-I fibers show notably irregular sustained ISIs compared to deterministic HH repetitive firing).

2. **Adaptation index (AI):**
   Compares firing rate in an early dynamic/onset window ($r_{\text{onset}}$) against a late sustained hold window ($r_{\text{late}}$):
   $$\text{AI} = \frac{r_{\text{onset}} - r_{\text{late}}}{r_{\text{onset}} + r_{\text{late}}} \in [-1, 1]$$
   - $\text{AI} \to 1$: complete rapid adaptation (RA-I-like silence during hold).
   - $\text{AI} \approx 0$: non-adapting tonic firing.
   - $\text{AI} < 0$: facilitation/warm-up (rare, occurs only if rate increases over time).

3. **Phase locking & Vector Strength (VS; Goldberg & Brown, 1969; reviewed in *Biol. Cybern.* 2013, DOI: `10.1007/s00422-013-0561-7`):**
   For a periodic stimulus of frequency $f$ ($\text{Hz}$, period $T = 1000/f$ in $\text{ms}$) and spike times $\{t_j\}_{j=1}^N$ ($\text{ms}$):
   $$X = \frac{1}{N}\sum_{j=1}^N \cos\!\left(\frac{2\pi f t_j}{1000}\right), \qquad Y = \frac{1}{N}\sum_{j=1}^N \sin\!\left(\frac{2\pi f t_j}{1000}\right)$$
   $$\text{VS} = \sqrt{X^2 + Y^2} \in [0, 1], \qquad \bar{\theta} = \operatorname{atan2}(Y, X)$$
   - $\text{VS} = 1$ means every spike occurs at the exact same stimulus phase; $\text{VS} \approx 0$ means uniform/unlocked firing.
   - *Statistical caveat:* For small $N$, $\text{VS}$ has positive finite-sample bias ($E[\text{VS}] > 0$ under uniform random spikes); always report $N$ alongside $\text{VS}$. (A Rayleigh test $z = N \cdot \text{VS}^2$ can also indicate statistical significance of locking.)

4. **Population coding:**
   At the population level, tactile identity is encoded jointly by spatial activation profiles across densely tiled SA-I/RA-I receptive fields (**Johansson & Vallbo, 1979**) and millisecond-scale spike-train synchrony/timing across afferents (**Mackevicius et al., 2012**; **Saal et al., 2017**).

---

## 3. Experimental Literature & Candidate Validation Datasets

Only verified, published studies and publicly referenced repositories are listed below:

| Study / Resource | Species & Preparation | Stimulus Types | Relevant Measurements / Assets | Identifier / Link |
|---|---|---|---|---|
| **TouchSim** (Saal et al., 2017, *PNAS*) | Human glabrous hand (fitted to primate single-unit literature) | Arbitrary spatiotemporal indentation, vibration, edges, textures | Open-source Python simulator & validation suite for SA-I, RA-I, PC populations | DOI: `10.1073/pnas.1704856114` / GitHub: `https://github.com/hsaal/touchsim` |
| **Biomechanical filtering dataset** (Zenodo, 2025) | Human hand modeling + TouchSim | Spatiotemporal tactile inputs | Code and data companion to *J. R. Soc. Interface* (`10.1098/rsif.2025.0793`) | DOI: `10.5281/zenodo.17993054` |
| **Merkel cell–neurite dataset** (Gerling et al., 2018, *PLoS Comput. Biol.*) | Mouse SA-I afferents & Merkel cells | Ramp-and-hold mechanical steps | Fitted RI/SI/USI time constants and public data repository | DOI: `10.1371/journal.pcbi.1006264` / Figshare: `http://dx.doi.org/10.6084/m9.figshare.6452720` |
| **Muniak et al. (2007)**, *J. Neurosci.* | Primate single-unit tactile afferents | Sinusoidal & bandpass noise vibrations across amplitudes | Quantitative firing-rate vs. stimulus-intensity curves for SA-I, RA-I, PC | DOI: `10.1523/JNEUROSCI.1486-07.2007` |
| **Mackevicius et al. (2012)**, *J. Neurosci.* | Primate SA-I, RA, PC afferents + human psychophysics | Sinusoids & bandpass noise (e.g., 150 Hz vs. 100/200 Hz diharmonic) | Spike-timing precision, ISI histograms, perceptual dissimilarity correlation | DOI: `10.1523/JNEUROSCI.2161-12.2012` |
| **Johansson & Vallbo (1979)**, *J. Physiol.* | Conscious human median nerve microneurography (334 units) | Punctate skin indentation | Relative & absolute receptor densities (241/cm² fingertip, 58/cm² palm) | DOI: `10.1113/jphysiol.1979.sp012619` |
| **Talbot et al. (1968)**, *J. Neurophysiol.* | Primate hand afferents + human psychophysics | Sinusoidal flutter–vibration | Entrainment/phase-locking across flutter vs. vibration bands | DOI: `10.1152/jn.1968.31.2.301` |

---

## 4. Computational Model Comparison

| Model Class | Biological Realism | Parameter Count | Compute Cost (M2 Pro) | Best NeuroTouch Use Case |
|---|---|---|---|---|
| **Hodgkin–Huxley (1952, current)** | High for *squid axon* AP shape; low for mammalian touch | ~10 core params | Moderate (fine for 1–50 cells) | Action-potential biophysics, channel kinetics, Milestone 1–4b teaching & validation |
| **Leaky Integrate-and-Fire (LIF)** | Low (no AP waveform or intrinsic adaptation) | ~4–5 params | Very low (scales to 10³+ cells) | Fast large-population prototypes, baseline TouchSim-style transduction fitting |
| **Adaptive Exponential IF (AdEx)** | Medium (captures smooth AP onset + adaptation/bursting) | ~9 params | Low (2 ODEs/cell; scales well) | **Recommended next neuron family** for Milestone 5: supports spike-frequency adaptation and mammalian-like firing classes with few fittable parameters |
| **Mammalian sensory afferent conductance-based** | Highest (DRG/A$\beta$ $\text{Na}_v$/$\text{K}_v$ channels) | High (dozens+) | High (stiff ODEs, small `dt`) | Long-term specialized single-afferent mechanism studies (requires literature parameter curation) |
| **Linear–Nonlinear / Multi-filter mechanoreceptor** | Phenomenological receptor layer (skin → current) | Low–medium | Very low | **Front-end transduction layer** paired with any spiking model (LIF, AdEx, or HH) |

---

## 5. Recommended Parameters, Limitations & Validation Methodology

### 5.1 Parameter Discipline
- **Do not replace `SQUID_AXON_HH1952`** or invent "mammalian" conductance densities without citing a published voltage-clamp/modeling study.
- **Verified constants safe to cite for reference comparisons:**
  - Human fingertip LTMR density: **241 units/cm²**; palm: **58 units/cm²** (**Johansson & Vallbo, 1979**).
  - SA-I current decay timescales (mouse Merkel cell–neurite): $\tau_{\text{RI}} = 8 \pm 5\,\text{ms}$, $\tau_{\text{SI}} = 200 \pm 150\,\text{ms}$ (**Gerling et al., 2018**).
  - Target timing-prediction precision benchmarks from **Saal et al. (2017)**: 3–8 ms for SA-I/RA, ~1 ms for PC.
- For **Milestone 4b**, keep `SAITransductionCurrent` and `RAITransductionCurrent` gains explicitly documented as **illustrative demonstration values** for the squid HH cell.

### 5.2 Proposed Validation Methodology
1. **Milestone 4b (Internal numerical & coding-metric validation):**
   - Analytic unit tests for `SinusoidalVibration`, `RampHoldRelease`, multi-step sequences, ISI stats, CV, adaptation index, and vector strength (including perfect phase-locking $\text{VS} = 1.0$, antiphase cancellation $\text{VS} = 0.0$, and small-$N$ edge cases).
   - Reproducibility checks (deterministic checksums on CSV/JSON outputs).
   - Explicit disclaimer in every figure/summary that results characterize **squid HH driven by reduced-order currents**.
2. **Milestone 5+ (Biological cross-validation against TouchSim / published recordings):**
   - Compare simulated firing-rate vs. indentation-depth/amplitude curves against **Muniak et al. (2007)** or **TouchSim** outputs on matched stimuli.
   - Compare onset vs. hold adaptation ratios and spike-timing precision (e.g., Victor–Purpura / van Rossum distance or PSTH correlation) against **Gerling et al. (2018)** Figshare data and **Mackevicius et al. (2012)**.
   - Report goodness-of-fit metrics transparently rather than claiming qualitative similarity equals biological accuracy.

---

## 6. Recommended Architecture for Milestone 5 (For Future Approval)

After Milestone 4b completes, the scientifically cleanest **Milestone 5** architecture is a **model-neutral two-stage pipeline**:

1. **Decouple the simulation result from HH's 4-state `[V, m, h, n]` shape** so any neuron model exposing `rhs(t, y, i_ext)` and `resting_state()` (plus optional reset callback for hybrid IF models) runs through a shared runner.
2. **Stage 1 — Pluggable Mechanoreceptor Front-End (`simulation/touch.py`):**
   - Keep `IndentationProtocol`, `SinusoidalVibration`, and multi-step sequences as pure mechanical stimuli ($x(t), v_x(t)$).
   - Evolve transduction filters separately (e.g., multi-timescale RI/SI/USI exponential filter inspired by **Gerling et al., 2018**, and a bandpass filter for PC-like vibration).
3. **Stage 2 — Pluggable Spiking Neuron Models (`neurons/`):**
   - **Keep `HodgkinHuxleyNeuron` intact** as the biophysical reference.
   - Add **`AdExNeuron`** (**Brette & Gerstner, 2005**) as a second, lightweight, adaptation-capable model that can be systematically fitted to SA-I / RA-I / PC target spike trains without dozens of unidentifiable ion-channel parameters.
4. **Why this is scientifically appropriate:**
   - Avoids fabricating mammalian $\text{Na}_v/\text{K}_v$ parameters before a curated biophysical dataset is selected.
   - Directly supports **adaptation**, **irregular firing**, and **efficient population scaling** (tens to hundreds of tiled fingertip receptors on an M2 Pro).
   - Preserves strict separation between biological hypotheses, numerical solvers, sensory inputs, and GUI visualization.

---

## 7. Bibliography

1. Abraira, V. E., & Ginty, D. D. (2013). The sensory neurons of touch. *Neuron*, 79(4), 618–639. `https://doi.org/10.1016/j.neuron.2013.07.051`
2. Biswas, A., Manivannan, M., & Srinivasan, M. A. (2015a). Multiscale layered biomechanical model of the Pacinian corpuscle. *IEEE Transactions on Haptics*, 8(1), 31–42. `https://doi.org/10.1109/TOH.2014.2369416`
3. Biswas, A., Manivannan, M., & Srinivasan, M. A. (2015b). Vibrotactile sensitivity threshold: nonlinear stochastic mechanotransduction model of the Pacinian corpuscle. *IEEE Transactions on Haptics*, 8(1), 102–113. `https://doi.org/10.1109/TOH.2014.2369422`
4. Brette, R., & Gerstner, W. (2005). Adaptive exponential integrate-and-fire model as an effective description of neuronal activity. *Journal of Neurophysiology*, 94(5), 3637–3642. `https://doi.org/10.1152/jn.00686.2005`
5. Gerling, G. J., Wan, L., Hoffman, B. U., Wang, Y., & Lumpkin, E. A. (2018). Computation predicts rapidly adapting mechanotransduction currents cannot account for tactile encoding in Merkel cell-neurite complexes. *PLoS Computational Biology*, 14(6), e1006264. `https://doi.org/10.1371/journal.pcbi.1006264` (Data: `http://dx.doi.org/10.6084/m9.figshare.6452720`)
6. Goldberg, J. M., & Brown, P. B. (1969). Vector strength formulation reviewed in *Biological Cybernetics* (2013), 107, 385–396. `https://doi.org/10.1007/s00422-013-0561-7`
7. Johansson, R. S., & Vallbo, Å. B. (1979). Tactile sensibility in the human hand: relative and absolute densities of four types of mechanoreceptive units in glabrous skin. *Journal of Physiology*, 286, 283–300. `https://doi.org/10.1113/jphysiol.1979.sp012619`
8. Mackevicius, E. L., Best, M. D., Saal, H. P., & Bensmaia, S. J. (2012). Millisecond precision spike timing shapes tactile perception. *Journal of Neuroscience*, 32(44), 15309–15317. `https://doi.org/10.1523/JNEUROSCI.2161-12.2012`
9. Muniak, M. A., Ray, S., Hsiao, S. S., Dammann, J. F., & Bensmaia, S. J. (2007). The neural coding of stimulus intensity: linking the population response of mechanoreceptive afferents with psychophysical behavior. *Journal of Neuroscience*, 27(43), 11687–11699. `https://doi.org/10.1523/JNEUROSCI.1486-07.2007`
10. Ranade, S. S., Woo, S.-H., Dubin, A. E., et al. (2014). Piezo2 is the major transducer of mechanical forces for touch sensation in mice. *Nature*, 516(7529), 121–125. `https://doi.org/10.1038/nature13980`
11. Saal, H. P., Delhaye, B. P., Rayhaun, B. C., & Bensmaia, S. J. (2017). Simulating tactile signals from the whole hand with millisecond precision. *Proceedings of the National Academy of Sciences*, 114(28), E5693–E5702. `https://doi.org/10.1073/pnas.1704856114` (Code: `https://github.com/hsaal/touchsim`)
12. Talbot, W. H., Darian-Smith, I., Kornhuber, H. H., & Mountcastle, V. B. (1968). The sense of flutter-vibration: comparison of the human capacity with response patterns of mechanoreceptive afferents from the monkey hand. *Journal of Neurophysiology*, 31(2), 301–334. `https://doi.org/10.1152/jn.1968.31.2.301`
13. Woo, S.-H., Ranade, S., Weyer, A. D., et al. (2014). Piezo2 is required for Merkel-cell mechanotransduction. *Nature*, 509(7502), 622–626. `https://doi.org/10.1038/nature13251` (PubMed: `https://pubmed.ncbi.nlm.nih.gov/24717433/`)
