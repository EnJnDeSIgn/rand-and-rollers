# Heaven’s Operator: comparison on named hardware targets

## Decision summary

**Retain the five-qubit construction as the width-preserving reference and prioritize the six-qubit construction for a resource-reduction trial. Do not select a hardware platform from these results alone.**

In this bounded offline study, the six-qubit candidate retains its advantage after routing on selected patches of **IBM `ibm_fez` (Heron r2)**: **29 CZ gates versus 46**, compared with the unrouted 17-CX and 28-CX constructions. On the **IonQ `qpu.forte-1` all-to-all model**, the counts remain **17 ZZ gates versus 28**, without routing SWAPs.

This is an **independent routing, native-gate translation, and ideal matrix-equivalence study**. It is not a Qiskit or IonQ provider compilation, a full-chip optimization, a noisy simulation, or a hardware execution. IBM timing estimates below use a historical **26 February 2025** snapshot, not current calibration. Detailed Forte characterization was inaccessible without authentication; its public status response also reported `unavailable` at the time checked.

## 1. Scope and targets

Both main candidates implement the full final upgraded map

```text
|a,c,b,r1,r2⟩ → |a,c,b,r1 XOR (1−a)c b, r2 XOR a(1−c)b⟩.
```

The constructions, elementary templates, and ancilla-cleanup argument are specified in the existing [implementation assessment](implementation_assessment.md). Earlier developmental formulations are not the target. No findings about them are transferred to the final circuit.

| Target | Source and model used | Important limit |
|---|---|---|
| IBM `ibm_fez`, Heron revision 2 | Public, version-pinned fake-provider configuration and properties: 156-qubit coupling map, `CZ/RZ/SX/X` basis, historical gate durations | Only the explicit five- and six-site patches below were routed; no global search over all device patches or current IBM service access |
| IonQ `qpu.forte-1` | Public backend response: 36 qubits and native `gpi/gpi2/zz`; documented Forte all-to-all connectivity | No authenticated characterization, provider compiler, or measured timing/fidelity; connectivity modeled as complete on the selected register |

The IBM files were pinned to repository commit `521961de60c5ebf905bef8b8fd43ba1f4d028dcb` (24 July 2026). The properties file’s `last_update_date` is **2025-02-26T15:16:25−05:00**; individual gate parameters are dated separately. A repository commit date is not a new calibration date.

The public Forte backend response had `last_updated=2026-12-25T23:00:49Z`, status `unavailable`, and characterization ID `9485a7f5-6936-4d7c-8af1-a6d29383d212`. The characterization endpoint returned HTTP 401. No authentication workaround or job submission was attempted. That status is a time-specific availability observation, not a statement about intrinsic implementability.

## 2. Main results

All counts exclude state preparation, terminal analysis rotations, measurement, reset, and any enclosing application. Native local-gate cancellation was deliberately not performed, so these are transparent constructive costs rather than optimized provider outputs.

| Target / construction | Data + clean work qubits | Added SWAPs | Native entanglers | Native non-Z local pulses | Entangler-layer depth | Pulse/entangler unit-layer depth |
|---|---:|---:|---:|---|---:|---:|
| Fez patch: reference | 5 + 0 | 6 | **46 CZ** | 96 SX + 4 X | 43 | 111 |
| Fez patch: shared-work candidate | 5 + 1 | 4 | **29 CZ** | 64 SX | 28 | 70 |
| Forte model: reference | 5 + 0 | 0 | **28 ZZ** | 60 GPi2 + 4 GPi | 28 | 80 |
| Forte model: shared-work candidate | 5 + 1 | 0 | **17 ZZ** | 40 GPi2 | 16 | 44 |

**Depth definitions:** entangler-layer depth gives local operations zero duration but preserves dependency constraints. Pulse/entangler depth gives each non-Z local pulse and each two-qubit entangler unit duration; disjoint operations may overlap. Virtual Z/frame updates have zero duration. These depth metrics are neither elapsed hardware times nor guarantees that a provider permits the assumed concurrency.

The candidate reduces the displayed routed Fez entangler count by **37.0%** and the Forte-model entangler count by **39.3%**. These are circuit-resource reductions, **not measured fidelity gains, application speedups, or quantum advantage**.

### Historical Fez gate-duration model

For the selected edges and sites, the pinned snapshot gives **84 ns per CZ** and **24 ns per SX or X**. Scheduling the explicit native sequences as soon as their qubit dependencies permit gives:

| Construction | Modeled native gate critical path | Sum of gate durations if fully serialized |
|---|---:|---:|
| Five-qubit reference on its Fez patch | **5.244 μs** | 6.264 μs |
| Six-qubit candidate on its Fez patch | **3.360 μs** | 3.972 μs |

The candidate’s modeled critical path is 35.9% shorter in this construction and snapshot. These are **gate-only arithmetic estimates**, not QPU latency measurements or confidence intervals. They omit spectator constraints, enforced delays, crosstalk restrictions, readout/reset, state preparation, queueing, and service overhead. They do not predict today’s Fez performance. No corresponding Forte time is assigned: substituting a generic trapped-ion gate time would not constitute a named-device comparison.

## 3. Physical patches, routing, and placement

### Selected Fez patches

The five-site reference patch is `{2,3,4,5,16}`, with undirected couplers

```text
2—3—4—5
  |
 16
```

The six-site candidate patch adds site 1 and coupler 1–2:

```text
1—2—3—4—5
    |
   16
```

These are actual subgraphs of the pinned Fez coupling map. They were chosen as a simple low-index nested pair with a branch, **not selected for favorable calibration**. Every emitted CZ edge was checked against the configuration and properties files.

Routing used an exact shortest-path search over `(position in elementary-gate sequence, logical-to-physical permutation)`. A legal adjacent SWAP costs one; execution of the next gate costs zero when its required pair is adjacent. All initial and terminal permutations were allowed: 120 placements for the five-site patch and 720 for the six-site patch. Each SWAP was then expanded into three CX gates, and every CX into one CZ plus local gates.

Thus 6 and 4 are minimum SWAP counts **for the fixed respective gate sequences on these patches under these rules**. They are not minimum costs for the operator, globally optimized Fez circuits, or minimum-depth routings. No commuting, alternate gate-template search, calibration-aware objective, or remote-gate resynthesis was used. Depths and timing refer to one minimum-SWAP solution in each case.

### Explicit logical placements

The entries below list physical sites in logical order `A,C,B,R1,R2[,w]`.

| Construction | Initial placement | Final placement |
|---|---|---|
| Five-qubit reference | `2,3,4,16,5` | `2,16,4,5,3` |
| Six-qubit candidate | `16,3,1,4,5,2` | `16,3,1,4,5,2` |

For the candidate, work site 2 must start in zero and is returned to zero. For the reference, response readout/analysis and subsequent gates must follow the final placement. Its reported cost **does not restore the original physical layout**. An enclosing computation that requires fixed placement must budget restoration or accept the tracked permutation.

### Equal-patch sensitivity check

The reference was also allowed to route across the **same six-site patch** as the candidate, using the sixth site as a routing buffer rather than a clean computational ancilla. Searching all 720 initial placements still gave **6 SWAPs and 46 CZ gates**; the selected solution left the buffer untouched. For this patch and fixed sequence, the candidate’s advantage therefore did not arise merely from denying the reference access to that sixth site.

This is a sensitivity check, not a claim that additional sites elsewhere on Fez cannot help. Nor does it make the reference a six-data-qubit circuit: its logical computation still has five data qubits.

## 4. Native translation and coherent correctness

### Fez

The independent translation used

```text
CX(c,t) = H(t) CZ(c,t) H(t)
H ≃ RZ(π/2) SX RZ(π/2)
P(θ) ≃ RZ(θ),
```

where `≃` allows a global phase. The reference generates 222 explicit RZ frame updates; the candidate generates 143. Those updates do not add physical pulses or duration in this model. A production compiler can simplify this deliberately literal translation.

### Forte

Forte uses the documented `GPi/GPi2/ZZ` native family, not an Aria MS target. Each CZ-equivalent interaction was translated to `ZZ(0.25)` in IonQ’s turn convention, with local phase updates; SX-equivalent rotations became phase-adjusted GPi2 pulses and X became GPi. Phase parameters were propagated explicitly.

**The Forte counts assume a frame-tracked module boundary.** Residual terminal Z frames were retained in the mathematical equivalence check. They must be propagated into subsequent coherent gates or analysis rotations. Merely dropping them would not give the same unitary, even though computational-basis measurement probabilities would be unchanged. The counted native pulse streams are therefore not presented as standalone submission-ready payloads without their boundary-frame information.

### Checks actually executed

Using explicit complex matrices and a tolerance of `10⁻¹²`:

- Routed Fez circuits, with input and output placements accounted for, matched their unrouted constructions. Maximum difference in the checked columns was zero at numerical precision.
- Fez native rebasing matched its routed circuits up to one global phase, with maximum amplitude error below `5.1×10⁻¹⁵`.
- Forte native rebasing, **including retained terminal frames**, matched the target constructions up to global phase, with maximum amplitude error below `1.4×10⁻¹⁴`.
- The reference checks included all 32 basis columns; its six-site buffer sensitivity check included all 64 columns, without assuming a clean buffer. Candidate checks included all 32 columns with `w=0`, including arbitrary initial response states.
- Candidate correctness was not assumed for an unknown or initially one work qubit.

Checking the complete relevant matrix columns tests relative phases as well as bit mappings and establishes ideal action on their linear span. It is **not experimental process characterization**. The behavioral specification remains the previously verified final operator; these checks address its implementation transformations.

## 5. What can be selected now?

### Circuit candidate: yes, provisionally

The six-qubit shared-work version is the stronger **first resource-reduction candidate** in both models tested. It uses fewer native entanglers and local pulses, and its Fez gate-duration model is shorter. Retain the five-qubit version as the required reference because it avoids a clean work qubit and preserves the original logical width.

### Hardware winner: no

A platform decision is still unsupported because:

1. Fez data are historical, from a limited selected patch, without a provider-native compilation or current operational check.
2. Forte detailed timing and fidelity characterization was not accessible, and the checked backend status was unavailable.
3. Actual scheduling, local optimization, readout, idling, initialization, and native-interface choices can change the comparison.
4. No shots, error bars, noise-model validation, or end-to-end service timings were collected.

In particular, comparing **29 CZ with 17 ZZ** does not rank the two devices’ speed or accuracy. Their operations, durations, errors, concurrency limits, and service conditions differ.

## 6. Separate promised-domain track

The `A XOR C=1` simplification remains a **separate 12-CX logical construction**; if C is omitted, it also changes the encoding. It is excluded from every hardware-selection table above. No named-target routed/native cost is claimed for that version in this study.

If evaluated later, preparation must enforce the promise, and comparisons must include encoding and validation costs consistently. Invalid-context behavior must not be counted as an implementation failure of the full circuit or silently discarded to improve its apparent performance.

## 7. First-hardware-run decision gate

Before a platform is selected, obtain a current IBM Target and an accessible Forte characterization, run the providers’ supported compilation paths for both circuits, and preserve mappings, compilation settings, native counts, timing assumptions, and raw results. Do not infer provider-optimized costs from this independent translator.

A first experimental comparison should include:

- all eight ACB inputs with zero responses, reporting invalid-context rows separately;
- nonzero-response cases to test reversible XOR behavior;
- a limited, explicitly specified set of coherent-input and phase-sensitive analysis circuits, not only output-code histograms or `U²` round trips;
- ancilla cleanup and final-mapping/frame checks for the candidate;
- comparable shot budgets, uncertainty intervals, and separate raw/mitigated results;
- a clearly stated boundary between standalone gate demonstration and application performance.

This is a commissioning checklist, not a claim of full process tomography. Preparation and analysis gates must be included in experimental resource reports.

**Appropriate claim after a successful first run:** “The final Heaven’s Operator was demonstrated as a coherent reversible classifier on the specified device, within the tested preparations and observables.”

**Unsupported claims:** useful quantum advantage, a faster solution to a practical task, a physical model of confusion/collapse, or evidence about human responses to repeated questions.

## Sources and reproducibility boundary

Sources were consulted on **25 December 2026**.

- **Behavioral and synthesis baseline:** [implementation assessment](implementation_assessment.md), with links to the prior verification report and executed notebook. The same elementary gate templates and full-domain specification were used here.
- **Pinned Fez configuration:** [conf_fez.json](https://raw.githubusercontent.com/Qiskit/qiskit-ibm-runtime/521961de60c5ebf905bef8b8fd43ba1f4d028dcb/qiskit_ibm_runtime/fake_provider/backends/fez/conf_fez.json).
- **Pinned Fez historical properties:** [props_fez.json](https://raw.githubusercontent.com/Qiskit/qiskit-ibm-runtime/521961de60c5ebf905bef8b8fd43ba1f4d028dcb/qiskit_ibm_runtime/fake_provider/backends/fez/props_fez.json). Gate durations, not a generic processor-family speed, supplied the Fez timing arithmetic.
- **IonQ backend:** [public qpu.forte-1 response](https://api.ionq.co/v0.4/backends/qpu.forte-1); this endpoint is live, so later responses may differ from the timestamped observation above.
- **IonQ characterization interface:** [documentation](https://docs.ionq.com/api-reference/v0.4/backends/get-a-characterization); [specific characterization endpoint](https://api.ionq.co/v0.4/backends/qpu.forte-1/characterizations/9485a7f5-6936-4d7c-8af1-a6d29383d212), which required authentication when checked.
- **Forte native matrices and angle conventions:** [IonQ native-gate documentation](https://docs.ionq.com/features/getting-started-with-native-gates).
- **Forte all-to-all pair access:** [system description](https://www.ionq.com/quantum-systems/forte).

The independent calculations used Python/NumPy, not installed Qiskit, pytket, provider authentication, or QPU access. Routing objectives, patch edges, placements, gate-count recipes, source versions, and verification tolerances are stated above so that a future provider compilation can be compared against a clearly bounded baseline. No hardware winner or practical-usefulness result is implied.
