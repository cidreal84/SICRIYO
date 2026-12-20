# NeuroTouch — Strategic Research Direction: Artificial Sensory Communication & Next-Generation HCI

**Status:** Strategic assessment only — **no simulation code, parameters, or models modified.**  
**Baseline:** Verified single-compartment Hodgkin–Huxley (1952) engine, directed multi-neuron E/I networks, reduced-order SA-I/RA-I touch demos, PySide6 Neuron Laboratory (`128` passing tests).  
**Companion review:** `docs/research/phase2_scientific_foundation.md`.

---

## 1. Existing Technologies Attempting Alternative Sensory HCI

Alternative sensory HCI is already an active field spanning non-invasive sensory substitution, haptic displays, and invasive neuroprostheses.

| System / Paradigm | Modality Mapping | Status & Key Evidence | Primary Limitation for General HCI |
|---|---|---|---|
| **Tongue Display Unit (TDU) / BrainPort** (Bach-y-Rita lab) | Visual camera $\rightarrow$ electrotactile grid on the tongue | Commercialized/clinical SSD; consistent electrode-tongue impedance and high tactile acuity (**PMC5523951**; usability comparison DOI: `10.1080/17483107.2026.2699832`) | Invasive-feeling oral form factor; device-specific spatial-to-electrical mapping rather than general information coding |
| **Sound-to-Touch Vest / Wristband** (Novich & Eagleman, 2015; **Eagleman & Perrotta, 2022/2023**) | Environmental audio $\rightarrow$ compressed vibrotactile motor arrays on torso/wrist | Commercialized (Neosensory); users learn to distinguish environmental sounds and speech cues over days–months (DOI: `10.3389/fnhum.2022.1055546`) | Skin spatial resolution limits raw bandwidth; relies on hand-engineered frequency-to-motor compression |
| **Vibrotactile & Electrotactile Displays** (**Kaczmarek et al., 1991**) | Digital cues $\rightarrow$ mechanical/electrocutaneous patterns | Classic engineering baseline for sensory substitution displays (DOI: `10.1109/10.68204`) | Often designed around actuator convenience instead of receptor-level temporal coding limits |
| **Biomimetic Intraneural Prostheses** (**Valle et al., 2018**; **George et al., 2019**) | Force sensors on bionic hand $\rightarrow$ temporally patterned peripheral nerve stimulation | Demonstrated faster object discrimination in amputees: **24%** faster size discrimination and **44%** faster compliance discrimination with biomimetic vs. intensity-only feedback (**George et al., 2019**, DOI: `10.1126/scirobotics.aax2352`; **Valle et al., 2018**, DOI: `10.1016/j.neuron.2018.08.033`) | Invasive surgical implants; tailored to restoring missing limb feedback, not general-purpose computing I/O |
| **Patterned Cortical Microstimulation (ICMS)** (**PMC11994950**) | Virtual shapes/motion $\rightarrow$ sequential spatiotemporal ICMS in somatosensory cortex | Sequential letter tracing outperformed simultaneous activation (`49 ± 17%` vs `37 ± 21%`) and reduced spatial blurring | Invasive BCI; limited to clinical research participants |

**Note on patents & commercial prior art:** Biomimetic sensory-encoding algorithms for prostheses, electrotactile tongue displays, and sound-to-touch haptic wearables are well represented in academic and commercial prior art. Because this assessment did not perform a formal USPTO/EPO patent clearance search, **no patentability or freedom-to-operate claim is made here**—any future claim of novelty around a specific encoder must undergo a dedicated patent search first.

---

## 2. What Is Already Publicly Established in Artificial Sensory Communication

1. **Biomimetic temporal patterning outperforms static intensity mapping:** Mimicking natural phasic onset transients and dynamic firing improves object discrimination speed and perceived naturalness in bidirectional prostheses (**Valle et al., 2018**; **George et al., 2019**).
2. **Whole-hand population simulation is publicly available:** **TouchSim** (**Saal et al., 2017**, *PNAS*, DOI: `10.1073/pnas.1704856114`; `https://github.com/hsaal/touchsim`) simulates SA-I, RA-I, and PC populations across the human glabrous hand. Validated firing-rate correlations reach $R^2 = 0.91 \pm 0.04$ (sinusoidal), $0.92 \pm 0.11$ (bandpass noise), and $0.85 \pm 0.08$ (diharmonic), with 3–8 ms spike-timing precision for SA-I/RA and millisecond-scale precision for PC.
3. **Spike timing carries more tactile information than rate alone:** In **Mackevicius et al. (2012)** (*J. Neurosci.*, DOI: `10.1523/JNEUROSCI.2161-12.2012`), temporal codes explained **94%** of variance in perceived vibrotactile dissimilarity, compared to **5%** for mean firing rate alone.
4. **Information-theoretic evaluation is established for haptics:** **Tan et al. (2020)** (*Proc. IEEE*, `https://engineering.purdue.edu/~hongtan/pubs/PDFfiles/Tan-etal_PIEEE2020.pdf`) formalizes mutual information $I_T$, stimulus/response entropies ($I_S, I_R$), finite-trial bias correction, and channel-capacity limits for absolute-identification haptic interfaces. Prior tactile interleaving studies also benchmark practical transfer rates around **12 bits/sec** (*Front. Virtual Real.*, 2022, DOI: `10.3389/frvir.2022.894575`).
5. **Sequential spatiotemporal patterns reduce sensory interference:** Sequential activation avoids spatial coalescing and reduces adaptation compared with simultaneous activation (**PMC11994950**).

---

## 3. Research Gaps That Remain

1. **Disconnect between *neuroscience simulators* and *digital information encoding*:** Simulators like TouchSim model *physical skin mechanics $\rightarrow$ afferent spikes*, while HCI haptic toolkits design *abstract digital symbols $\rightarrow$ motor cues*. There is far less open, unified software studying **arbitrary digital information $\rightarrow$ biologically constrained sensory spike codes $\rightarrow$ downstream network separability $\rightarrow$ information-theoretic capacity ($I_T$)**.
2. **Few systematic benchmarks comparing encoding schemes on identical neural constraints:** Most HCI studies evaluate one ad-hoc encoding scheme per device (e.g., amplitude modulation vs. one chosen pulse map) without testing rate, temporal, adaptation-based, and population-distributed encodings head-to-head against a shared biophysical/network bottleneck.
3. **Limited open evaluation of *circuit-level* transformations in sensory HCI:** Existing peripheral simulators largely stop at the afferent nerve (first-order spikes). How convergence, conduction delay, and lateral inhibition transform—preserve, compress, or degrade—**encoded digital message separability** is rarely quantified inside an HCI-oriented testbed.
4. **Reproducible, hardware-free "virtual sensory communication" testbeds:** Because building custom hardware or running human trials is slow and expensive, researchers lack a lightweight, reproducible software benchmark to screen *which* sensory encodings maximize mutual information, latency, and robustness to noise **before** building hardware or running psychophysics.

---

## 4. Computational Approaches That Could Address Those Gaps

1. **Information-theoretic sensory encoding layer:** Define digital message alphabets (symbols, continuous scalars, temporal sequences, event streams) and evaluate competing encoders (rate-only, onset/offset transient, phase-locked frequency, spatiotemporal sequential).
2. **Biologically constrained channel model (receptor + sensory circuit):** Use receptor adaptation, finite refractory periods, conduction delays, and E/I network convergence as an explicit *communication channel* whose distortions (adaptation saturation, temporal jitter, spatial blurring, synaptic filtering) constrain achievable bitrate.
3. **Mutual information, confusion matrices & decoding metrics:** Implement **Tan et al. (2020)** style bias-corrected mutual information $I_T$ (bits/symbol and bits/sec), spike-timing metrics (ISI, CV, vector strength, adaptation index), and downstream decoders (evaluating separability and latency).
4. **Model-agnostic neuron backends:** Pair fast adaptive spiking models (e.g., AdEx) for population-scale encoding sweeps with the validated Hodgkin–Huxley model as a biophysical sanity check on selected channels.

---

## 5. What NeuroTouch Can Realistically Contribute

NeuroTouch **cannot** claim to surpass TouchSim at biomechanical skin modeling, nor can it claim to build a human neural interface in software. What it **can** realistically and credibly contribute is:

- An **open, reproducible computational testbed for Biologically Constrained Artificial Sensory Communication**—bridging digital-information encoding (HCI/information theory) and multi-layer spiking-network processing (computational neuroscience).
- **Controlled, head-to-head comparisons** of sensory encoding strategies (static/rate vs. phasic/dynamic vs. phase-locked temporal vs. sequential spatiotemporal) measured by **shared metrics**: mutual information ($I_T$), bits/sec, latency-to-decode, robustness to jitter/noise, and spike-count efficiency.
- **Explicit analysis of how circuit transformations (convergence, delay, E/I balance) shape communication capacity**—something single-stage peripheral simulators and hardware-bound HCI studies do not routinely expose.

---

## 6. Strongest Direction for an Original Research Contribution

> **Recommended Research Focus:** *Information-Theoretic Evaluation of Biologically Inspired Sensory Encoding Architectures Across Adaptive Neural Channels.*

This is the strongest original contribution path because it:
- Directly unites NeuroTouch's two pillars (**computational neuroscience** + **next-generation HCI**).
- Avoids competing head-on with invasive prostheses or high-cost FEM skin simulators.
- Produces **falsifiable, quantitative, reproducible findings** (confusion matrices, bits/symbol, bits/sec, decoding latency, noise robustness) without fabricating human-perception claims.
- Naturally defines clear **hypotheses** (e.g., *Under finite adaptation and synaptic low-pass filtering, do transient + phase-locked temporal encodings achieve higher bias-corrected mutual information and lower latency per spike than pure rate encodings?*)

---

## 7. How the Existing Neuron Engine Supports This Direction

NeuroTouch's current codebase maps cleanly onto this research direction **without rewriting it**:

- **`src/neurons/hodgkin_huxley.py` + `src/simulation/integrators.py`** — Serves as the **validated biophysical reference channel** (`128` passing tests, HH 1952 Table 4 reproduced within `0.8%`), ensuring our timing, refractory, and depolarization-block effects reflect genuine excitable-membrane dynamics.
- **`src/simulation/network.py`** — Serves as the **downstream sensory-processing bottleneck** (directed E/I convergence, conduction delays, synaptic rise/decay filtering) to test whether encoded signals survive circuit transmission.
- **`src/simulation/touch.py`** — Evolves naturally from illustrative indentation waveforms into a **pluggable Sensory Encoding Layer** (separating abstract digital messages $\rightarrow$ physical/virtual stimuli $\rightarrow$ receptor-class currents).
- **`src/simulation/analysis.py`** — Hosts both **electrophysiological coding metrics** (ISI, CV, adaptation index, vector strength) and future **information-theoretic HCI metrics** (confusion matrices, bias-corrected $I_T$, bits/sec, latency-to-decode).
- **`src/interface/` + `src/gui/`** — Remains decoupled and can later serve as an **experimental workbench** for comparing encoders side-by-side and exporting reproducible CSV/JSON runs.

---

## 8. Recommended Next Step (Awaiting Your Approval)

Before writing new simulation code, I recommend keeping the **original Milestone 4b** coding foundation (`SinusoidalVibration`, `RampHoldRelease`, multi-step sequences, `ISI`/`CV`/adaptation index/vector strength) **explicitly scoped as the measurement & stimulus layer** for this sensory-communication framework—and adding a minimal **Milestone 4c design spec** defining the first digital-symbol encoding benchmark (e.g., testing 4–8 synthetic symbols across rate vs. phasic/dynamic vs. temporal/frequency encoders with bias-corrected mutual information $I_T$ from Tan et al., 2020).

---

## 9. References

1. Eagleman, D. M., & Perrotta, M. V. (2022/2023). The future of sensory substitution, addition, and expansion via haptic devices. *Frontiers in Human Neuroscience*. `https://doi.org/10.3389/fnhum.2022.1055546`
2. George, J. A., Kluger, D. T., Davis, T. S., et al. (2019). Biomimetic sensory feedback through peripheral nerve stimulation improves dexterous use of a bionic hand. *Science Robotics*, 4(32), eaax2352. `https://doi.org/10.1126/scirobotics.aax2352`
3. Kaczmarek, K. A., Webster, J. G., Bach-y-Rita, P., & Tompkins, W. J. (1991). Electrotactile and vibrotactile displays for sensory substitution systems. *IEEE Transactions on Biomedical Engineering*, 38(1), 1–16. `https://doi.org/10.1109/10.68204`
4. Mackevicius, E. L., Best, M. D., Saal, H. P., & Bensmaia, S. J. (2012). Millisecond precision spike timing shapes tactile perception. *Journal of Neuroscience*, 32(44), 15309–15317. `https://doi.org/10.1523/JNEUROSCI.2161-12.2012`
5. Saal, H. P., Delhaye, B. P., Rayhaun, B. C., & Bensmaia, S. J. (2017). Simulating tactile signals from the whole hand with millisecond precision. *Proceedings of the National Academy of Sciences*, 114(28), E5693–E5702. `https://doi.org/10.1073/pnas.1704856114` (Code: `https://github.com/hsaal/touchsim`)
6. Tan, H. Z., et al. (2020). Methodology for Maximizing Information Transmission of Haptic Devices. *Proceedings of the IEEE*. `https://engineering.purdue.edu/~hongtan/pubs/PDFfiles/Tan-etal_PIEEE2020.pdf`
7. Valle, G., Mazzoni, A., Iberite, F., et al. (2018). Biomimetic intraneural sensory feedback enhances sensation naturalness, tactile sensitivity, and manual dexterity in a bidirectional prosthesis. *Neuron*, 100(1), 37–45.e7. `https://doi.org/10.1016/j.neuron.2018.08.033`
8. Tongue Display Unit (TDU) overview: `https://pmc.ncbi.nlm.nih.gov/articles/PMC5523951/`
9. Usability comparison of BrainPort and Colorophone (2026): `https://doi.org/10.1080/17483107.2026.2699832`
10. Patterned ICMS tactile edges and motion: `https://pmc.ncbi.nlm.nih.gov/articles/PMC11994950/`
11. Psychophysical studies of interleaving narrowband tactile stimuli (2022): `https://doi.org/10.3389/frvir.2022.894575`
