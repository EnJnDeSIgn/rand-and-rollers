# Heaven’s Operator: implementation requirements

## Assessment

**The final upgraded Heaven’s Operator is implementable on superconducting and trapped-ion gate-model processors using established gates.** It requires five data qubits and no extra ancilla in a straightforward exact synthesis. That synthesis uses **28 CNOT-equivalent entanglers before routing**. An alternative synthesis developed and checked for this assessment uses **17 entanglers with one clean work qubit**, returned to zero.

These are constructive resource estimates, **not minimum-gate proofs, backend compilation results, or hardware measurements**. All-to-all trapped-ion connectivity avoids logical SWAP routing within the selected register. Sparse superconducting connectivity generally requires routing or topology-aware resynthesis. Faster native gates, ion transport, concurrency, calibration, and readout must be considered before ranking execution time or fidelity.

**Implementability is established at the gate-model level; practical usefulness is not.** The current operator computes a small Boolean classification that is straightforward classically. A useful quantum role would require an application in which retaining coherent inputs matters and a comparison against an appropriate classical or quantum alternative.

## 1. Specification and evidence boundary

The specification is the **final upgraded circuit**, as established by the existing [verification report](../Verify%20the%20Heaven%E2%80%99s%20Operator/discrepancy_report.md) and [executed notebook](../Verify%20the%20Heaven%E2%80%99s%20Operator/operator_verification.ipynb). Earlier matrix and response-only formulations are distinct developmental stages and are not the implementation target. Their limitations are not attributed to this final circuit.

For register order `A,C,B,R1,R2`, the target is

```text
U |a,c,b,r1,r2⟩ = |a,c,b,r1 ⊕ (¬a)c b, r2 ⊕ a(¬c)b⟩.
```

The original gate structure is two three-controlled X gates, each with one negative control:

- `C³X(¬A,C,B → R1)`;
- `C³X(A,¬C,B → R2)`.

The classification convention requires `R1R2=00`: `00` stable/valid, `01` shifted, `10` confusion. Meaningful classification additionally assumes **exactly one of A and C is true**. The full operator is nevertheless defined on every input and response state; full-domain implementations below preserve that behavior.

This assessment reuses the previous behavioral verification. New numerical checks concern **equivalence of decompositions and resource accounting**, not a repeat of the manuscript audit. No QPU was accessed, no provider compiler was run, and no experimental fidelity or advantage was measured. Qiskit is not installed here; its published elementary-gate templates were transcribed and checked with NumPy.

## 2. Gate synthesis, qubits, and depth

### Resource comparison before routing

`CX` means CNOT; `CCX` means Toffoli. A phase gate is `P(θ)=diag(1,e^{iθ})`.

| Implementation | Data + clean work qubits | CX count | One-qubit gates before native rebasing | CX-layer depth | Total basis-gate depth |
|---|---:|---:|---|---:|---:|
| Direct final circuit: two exact C³X decompositions | 5 + 0 | **28** | 30 × P(±π/8), 4 H, 4 X | 28 | 55 |
| Standard clean-work construction, separately for each branch | 5 + 1 | 24 | 30 × P(±π/4), 12 H, 4 X | 24 | 56 |
| Shared-work resynthesis described below | 5 + 1 | **17** | 15 × P(±π/4), 6 H | 16 | 31 |
| Promised-domain simplification, retaining C as an idle input | 5 + 0 | 12 | 14 × P(±π/4), 4 H, 2 X | 12 | 21 |

**Depth convention:** dependencies follow the written elementary-gate sequence; disjoint gates may run concurrently, but no commuting, gate cancellation, or backend-specific optimization is applied. Total basis depth assigns one layer to each H, X, P, or CX. CX-layer depth gives one-qubit gates zero duration while retaining their dependency constraints. These are depths of the specified constructions, not circuit lower bounds or elapsed times. Preparation, measurement, reset, and application-level operations are excluded.

### A. Exact five-qubit implementation: no extra ancilla

A negative control is implemented by conjugating that control with X. The two negative controls therefore add four X gates, not extra entanglers.

The published exact C³X template uses 14 CX gates, 15 phase gates at ±π/8, and two H gates on its four participating wires [1,2]. Applying it independently to the two branches gives the first row. **The two high-level gates share all three controls**, so their commutation does not mean they can simply execute simultaneously.

This is the simplest width-preserving reference implementation. Its 28-CX count is an upper bound from a known construction, not evidence that the operator intrinsically costs 28 entanglers.

### B. One clean work qubit: standard and shared-work options

For a single C³X with controls `x,y,z`, compute `w=x AND y`, apply `CCX(z,w → target)`, and uncompute w. Using exact CCX throughout would cost 18 CX per branch. Using a matched relative-phase Toffoli and its inverse for compute/uncompute reduces the branch to **3 + 6 + 3 = 12 CX**, hence 24 for both branches [2,3]. Here the work qubit is a control during the middle operation; the paired phases cancel. An arbitrary relative-phase replacement without this cancellation would not preserve coherent behavior.

A more compact **full-domain** construction shares the Boolean work between both outputs. In chronological order:

```text
Start with w=0.
1. CX(A → C)                    # C temporarily holds d = A XOR C
2. RCCX(B,C → w)                # w = B*d, with relative phase
3. CX(w → R1)
4. CX(R1 → R2)
5. CCX(A,w → R1)                # exact Toffoli
6. CX(R1 → R2)
7. RCCX(B,C → w)†               # cancel phase and return w to 0
8. CX(A → C)                    # restore C
```

The middle four operations update the responses by

```text
R1 → R1 XOR (1−A)*w
R2 → R2 XOR A*w.
```

Since `w=B(A XOR C_original)`, these are precisely the original masks `(1−A)CB` and `A(1−C)B`. A, the temporary C, and B are unchanged between the relative-phase compute and its inverse; w is only used as a control. Thus the phase cancels and the work qubit is restored. This argument applies to arbitrary response states and coherent superpositions, not just initialized classification examples.

The count is two three-CX relative-phase Toffolis, one six-CX exact Toffoli, and five explicit CX gates: **17 CX**. The 64-dimensional elementary-gate matrix was checked on all **32 basis inputs with w=0**, including nonzero response registers; maximum amplitude error against `U|ψ⟩⊗|0⟩` was below `5×10⁻¹⁶`. No equivalence is claimed when w starts at one or in an unknown state. The direct and standard clean-work decompositions were also checked, with errors below `1.2×10⁻¹⁵`.

**Trade-off:** a sixth qubit reduces the displayed entangling cost, but adds initialization and connectivity requirements. After routing, it is not guaranteed to outperform the five-qubit construction.

### C. A cheaper circuit under an explicit input promise

If the input is guaranteed to lie in the subspace `A XOR C=1`, then

```text
f1 = (NOT A)*B
f2 = A*B.
```

Two CCX gates, with X conjugation around the negative A control, then cost 12 CX. This remains correct for superpositions **within the promised subspace**, and for arbitrary response states there. Its phase-sensitive matrix action was checked on the 16 promised basis states.

**It is not the full five-qubit operator:** on invalid contexts, it can write a response where the original leaves the response unchanged. If C is omitted altogether and reconstructed when needed, the promised problem uses four data qubits. That is a change of encoding with associated preparation/interface obligations, not a four-qubit realization of the unrestricted five-qubit map.

## 3. Native gates by architecture

| Architecture | Representative native basis | Translation of these constructions | Main qualification |
|---|---|---|---|
| Superconducting, CZ-based | `RZ, SX, X, CZ`, as in IBM Heron examples [4] | `CX(c,t)=H(t) CZ(c,t) H(t)`; H uses one SX and virtual Z rotations, up to global phase | Physical couplers constrain interacting pairs |
| Superconducting, ECR-based | `RZ, SX, X, ECR` on appropriate IBM backends [4] | An ideal ECR is locally equivalent to CX; one ECR plus local rotations realizes one CX | Use the backend’s supported directions and calibrated local-gate convention |
| Trapped ion, IonQ Forte | `GPi, GPi2, ZZ`; Z rotations tracked through phase updates [5] | One fully entangling ZZ plus local rotations realizes CZ/CX | Logical all-to-all connectivity does not guarantee unlimited parallel gates |
| Trapped ion, MS/XX-based | Local rotations and a fully entangling two-ion MS/XX gate [5] | One such entangler plus local rotations realizes one CX | Confirm the actual device and interface; IonQ’s guide distinguishes Aria’s MS from Forte’s ZZ |
| Transport-based trapped ion, e.g. Quantinuum QCCD | Local rotations, virtual RZ, ZZMax/ZZPhase [7] | Same one-entangler CX-equivalence route; variable-angle compilation may simplify further | Logical connectivity is supplied through transport and scheduled interaction zones |

A useful identity, with `RZZ(θ)=exp(−iθ Z⊗Z/2)`, is

```text
CZ = exp(−iπ/4) [RZ(−π/2) ⊗ RZ(−π/2)] RZZ(π/2).
```

Consequently, before routing, the **28-, 24-, and 17-CX constructions have corresponding 28-, 24-, and 17-entangler native implementations** in these representative gate sets. Local gates and frame updates remain necessary. Parameter and sign conventions must be converted to the provider interface; for example, IonQ expresses native angles in turns [5]. Native C³X support is not required.

For a concrete, unoptimized local rebase using `H ≃ RZ(π/2) SX RZ(π/2)` and `CX=H–CZ–H`:

| Full-domain construction | CZ gates | SX pulses | X pulses | Pulse/entangler unit-layer depth |
|---|---:|---:|---:|---:|
| Five-qubit direct | 28 | 60 | 4 | 80 |
| Six-qubit shared-work | 17 | 40 | 0 | 44 |

Here RZ frame changes have zero duration, while each SX, X, or CZ has unit duration. No local cancellation is applied. This makes the depth accounting explicit, **not hardware timed**. A ZZ-ion translation can use analogous single-pulse equatorial rotations with phase tracking, but its actual schedule must respect the device’s laser, zone, and transport constraints. ECR rebasing has different local overhead.

The ±π/8 phases in the direct construction are ordinary supported Z rotations in these native gate models; they are not a demand for a new gate technology. A fault-tolerant Clifford+T implementation is a different resource-estimation problem. None of the qubit counts here includes error-correcting codes, factories, or logical-operation overhead.

## 4. Connectivity and routing

### Sparse superconducting layouts

The direct template’s interaction graph is **K₅ minus the R1–R2 edge**: it uses all three pairs among A,C,B and each control–response pair. A static five-site line, square-grid patch, or triangle-free heavy-hex patch cannot supply those nine edges directly. One must route states, implement remote interactions, or resynthesize for the topology. This graph belongs to the chosen decomposition; it is not an intrinsic nine-coupler requirement of U.

To quantify the issue without pretending to compile a named device, the direct 28-CX template was routed on two explicitly defined toy graphs:

| Graph on physical sites 0–4 | Added adjacent SWAPs | CX count after replacing each SWAP by 3 CX | CX-layer depth of one resulting routing |
|---|---:|---:|---:|
| All-to-all | 0 | 28 | 28 |
| Branched tree: edges 01,12,23,24 | 6 | 46 | 43 |
| Line: edges 01,12,23,34 | 12 | 64 | 63 |

A shortest-path search over `(gate position, logical placement)` minimized the **number of SWAPs for this fixed elementary-gate order**, allowing any initial and final placement. It did not commute gates, resynthesize the operator, optimize noise, or minimize depth. Each displayed depth is for one minimum-SWAP solution. A real chip with additional routing sites, alternative decompositions, or calibration-aware placement may give different results. These are not measurements or claimed costs for any named IBM processor.

Output permutations must be tracked in software. If an enclosing coherent computation requires restoration to a particular physical layout, its additional routing cost must be included. Routing need not add clean logical ancillas; extra physical sites, when used, are a separate placement resource.

### Trapped-ion connectivity

IonQ documents direct entanglement between any pair within Forte’s register [6]. On that model the same five- or six-qubit constructions need **no logical SWAPs for pair accessibility**. Quantinuum’s QCCD documentation describes transport and interaction-zone scheduling [7]; all-to-all logical access does not make physical ion movement free.

Nor does all-to-all access remove dependencies: the direct template still has 28 entangling layers under the stated schedule, and the shared-work version has 16. Connectivity helps avoid overhead; it does not establish a quantum computational advantage.

## 5. Initialization, ancillas, measurement, and integration

- **Minimum extra workspace:** zero for the direct full operator. One *clean*, initially zero work qubit for the 24- and 17-CX constructions. Neither requires a dirty ancilla or mid-circuit measurement.
- **Responses:** both response qubits must start in zero for the intended labels. Nonzero responses are XOR-updated, not overwritten. Reusing an entangled response register by reset would change a coherent computation; use appropriate reversible cleanup instead.
- **Domain validation:** for classical inputs, enforce `A XOR C=1` before preparing qubits. A coherent validity flag can be computed into an extra zero qubit using two CX gates from A and C; its eventual uncomputation must be budgeted. Measuring that flag can project a superposition and is not automatically a harmless preprocessing step.
- **Readout:** terminal classification needs two response measurements. Checking the hardware implementation also calls for context checks and phase-sensitive tests; measuring responses alone cannot certify the unitary.
- **Preparation:** loading classical basis inputs is inexpensive. Preparing coherent input states can cost more than this small classifier and is outside the quoted counts.
- **Missing application resources:** B is a supplied third-ask flag, not a counter. Ask history, people identification, actual answer values, answer comparison, and any empirical response model remain external. Their resources cannot be inferred from this circuit.
- **No physical collapse requirement:** “confusion” is an output code. The implementation requires coherent controlled gates, not a new decoherence mechanism.

## 6. Noise and elapsed time: what remains unknown

A meaningful runtime estimate is a **weighted native critical path**, followed by preparation/readout/reset and repetition overhead:

```text
shot time ≈ preparation + scheduled native gates/delays/transport
            + readout/reset.
```

Queueing, compilation, and network time belong in end-to-end comparisons. Superconducting entanglers are generally faster than trapped-ion entanglers, but circuit depth alone cannot establish which implementation produces a reliable answer sooner. Conversely, fewer ion routing gates do not by themselves establish higher output fidelity.

For error sensitivity only, an independent stochastic event model gives `(1−p₂)^N₂` as the probability that no two-qubit error event occurs. With 28 entanglers this is about 97.2% at `p₂=0.1%` and 86.9% at `p₂=0.5%`; with 46 it is 95.5% and 79.4%. **These are hypothetical calculations, not predictions of output success or process fidelity.** They omit local errors, SPAM, memory, leakage, coherent accumulation, crosstalk, and transport; reported benchmarking infidelities cannot simply be substituted as literal independent event probabilities.

A defensible hardware comparison therefore needs a named backend and calibration snapshot, native compiled circuits, actual scheduling, multiple placements/compiler seeds where relevant, raw and mitigated statistics, and uncertainty estimates. None is supplied by the previous ideal verification or by this assessment.

## 7. Implementability versus usefulness

| Question | Supported conclusion |
|---|---|
| Can established quantum hardware express U? | **Yes.** Explicit exact decompositions are available. |
| Does it demand a new native primitive or special quantum material? | **No.** Local rotations and standard pairwise entanglers suffice. |
| Has the final operator been run successfully on a QPU here? | **No.** There is ideal verification and synthesis-level evidence only. |
| Does it add computational expressiveness beyond standard gates? | **No.** It is a composite reversible Boolean circuit. |
| Does it establish a speedup or practical task advantage? | **No evidence yet.** |
| Is a quantum-specific use conceivable? | **Yes, conditionally:** as a coherent response-label subroutine in a larger algorithm. No beneficial application is currently demonstrated. |

For supplied classical bits, compute `(¬a)c b` and `a(¬c)b` directly or use a tiny lookup table. A quantum run adds preparation, entangling gates, readout, and sampling without a demonstrated compensating benefit. On a classical input distribution, output sampling can also be reproduced classically from that distribution. The verified lack of phase-dependent enhancement in the response measurement gives no separate interference-based advantage.

A genuinely quantum application would need to retain coherent context, use the flags within a specified algorithm, and include compute–use–uncompute costs. Simply composing U twice is the identity; a phase-sensitive test needs an intermediate operation or suitable basis analysis, not only an identity round trip. A computational-basis truth table cannot detect all unwanted relative phases.

**Recommendation:** retain the five-qubit/28-entangler construction as the width-preserving reference and the six-qubit/17-entangler construction as a resource-reduction candidate. Compare both on a named sparse superconducting target and an all-to-all ion target before selecting hardware. Treat the promised-domain version separately. Describe any first hardware run as a demonstration of coherent reversible classification—not as evidence of useful quantum advantage or of human-response behavior.

## Sources and reproducibility notes

The behavioral baseline is the existing local verification report and executed notebook linked above. External sources were consulted on **25 December 2026**; product interfaces and availability can change.

1. **IBM Quantum, C3XGate API documentation.** Documents the 14-CNOT exact construction. [Documentation](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.C3XGate).
2. **Qiskit 0.45.3, standard X-family gate definitions.** Version-pinned elementary definitions for C³X, exact CCX, relative-phase RCCX, and clean v-chain synthesis. Used for the resource transcription; no claim that these are the latest compiler’s preferred circuits. [Source](https://github.com/Qiskit/qiskit/blob/0.45.3/qiskit/circuit/library/standard_gates/x.py).
3. **Qiskit 2.3.0, X-family gate documentation/source.** Confirms the distinction between exact Toffoli and relative-phase replacements and their use with uncomputation. [Source](https://github.com/Qiskit/qiskit/blob/2.3.0/qiskit/circuit/library/standard_gates/x.py).
4. **IBM Quantum, View backend details.** Supported gates, coupling maps, Target instruction properties, calibration, and timing access. [Documentation](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/qpu-information).
5. **IonQ, Native Gates.** Distinguishes Forte ZZ from Aria MS, specifies GPi/GPi2 and phase tracking, and gives CNOT-to-XX conversion. The MS row above describes a gate family, not a claim that Aria is presently available. [Documentation](https://docs.ionq.com/features/getting-started-with-native-gates); [backend availability](https://docs.ionq.com/user-manual/backends).
6. **IonQ, Forte system description.** Source for within-register all-to-all pair connectivity, not for an application-performance claim. [System page](https://www.ionq.com/quantum-systems/forte).
7. **Quantinuum, H2 Operation and hardware FAQs.** Source for native ZZ-family gates, transport-based connectivity, layering, and transport-time qualifications. The pages’ detailed text was available through search indexing; direct prose extraction returned only the documentation shell. [H2 guide](https://docs.quantinuum.com/systems/user_guide/hardware_user_guide/h2.html); [FAQs](https://docs.quantinuum.com/systems/support/faqs.html).

**Accounting recipes:** the direct count is `2×(14 CX + 15 P + 2 H) + 4 X`; the standard clean-work count is `4 RCCX + 2 CCX + 4 X`; the shared-work count is `RCCX + RCCX† + CCX + 5 CX`. RCCX uses 3 CX, 4 phase gates, and 2 H; exact CCX uses 6 CX, 7 phase gates, and 2 H. All quoted gate counts and depths were computed from explicit elementary sequences. Phase-sensitive decomposition checks used full complex matrices, with tolerance `10⁻¹²`, and passed. These checks supplement the baseline only at the implementation-synthesis level; they do not constitute hardware validation or a formal optimality proof.
