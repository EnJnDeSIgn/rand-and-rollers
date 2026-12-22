# Heaven’s Operator — verification and discrepancies

## Finding

**The final controlled-gate circuit works as a reversible response classifier. The earlier claimed unitary matrix does not implement that circuit and is not unitary.** The interference discussion also uses a response-only map that does not preserve normalization.

Source: *Heavens mistakes* (2026), supplied 17-page PDF, `.academia-profile/pdfs/academia-166209626.pdf`. References below use PDF page numbers. The response table on p. 12 and circuit drawings on pp. 15–17 were checked visually, as well as against extracted text.

![Verification at a glance](verification_at_a_glance.png)

## What was verified

Register order is **A, C, B, R1, R2**. A means same person, C different people, B third ask. Response codes are **00 stable/valid; 01 shifted; 10 confusion**. The response starts at 00 for classification.

| Input ACB | Stated interpretation | Final circuit output | Result |
|---|---|---|---|
| 100 | Same person, first/second ask | 00 stable | Pass |
| 101 | Same person, third ask | 01 shifted | Pass |
| 010 | Different people, before third | 00 valid | Pass |
| 011 | Different people, third ask | 10 confusion | Pass |

The paper sometimes labels 010 as “first ask”; the circuit itself distinguishes only third versus not third, not first versus second.

- The Boolean derivation on pp. 4–5 is correct: `(A AND NOT C AND NOT B) OR (NOT A AND C AND NOT B) = NOT B AND (A XOR C)`. All eight Boolean inputs were checked exactly.
- The final circuit on pp. 16–17 satisfies `UᵀU = I`, `U² = I`, and `U = Uᵀ`, using integer matrix arithmetic on the complete 32-state basis.
- Both gate orders agree on all 32 basis states. Nonzero initial response registers were included, extending the paper’s zero-initialized examples.
- The p. 14 matrix has **rank 30, nullity 2**, and Frobenius unitarity defect `||MᵀM − I||F = 2`. It differs from the final circuit in **six of 32 columns**.
- Normalized in-phase and opposite-phase context superpositions were tested. The response-only map produces output norm squared **2** and **0**; the final circuit gives **1** in both cases.
- A 65-point relative-phase sweep verifies `||Tψ||² = 1 + cos(φ)` for the response-only map and stable probability 1 for the final circuit.
- Stable/confused mixtures were checked at weights 0, ¼, ½, ¾, and 1, including both limiting pure states.

## Page-specific discrepancy list

### D1 — Critical: the p. 14 “permutation matrix” is not a permutation

The manuscript sends `|10100⟩ → |10101⟩`, but then declares identity on every other unlisted basis state. Consequently `|10101⟩ → |10101⟩` too. Two orthogonal inputs have the same output. The pair `|01100⟩` and `|01110⟩` has the same defect.

For example,

`M (|10100⟩ − |10101⟩)/√2 = 0`.

A normalized vector is mapped to zero, which is impossible for a unitary. The displayed ket–bra expression has the same problem; it is not just a missing prose qualification.

**Correction:** replace this identity completion by the controlled-X completion below. Merely adding reverse arrows for the two specified transitions makes a different unitary, but still would not reproduce the final circuit on all response states.

### D2 — Critical: the p. 12–13 response-only map is not deterministic quantum evolution

The algebra `T(α|100⟩ + β|010⟩) = (α+β)|S⟩` follows from the stated linear map. Its interpretation as stronger stable probability does not follow: orthogonal contexts are merged, and the norm changes. For `α = β = 1/√2`, the squared norm is 2; for `α = −β = 1/√2`, it is 0.

**Correction:** retain the input context, as the later circuit does:

`U(α|100,00⟩ + β|010,00⟩) = α|100,S⟩ + β|010,S⟩`.

The two joint states remain orthogonal. The response is stable with probability 1 for every relative phase, not enhanced beyond 1. A separately specified probabilistic operation could have different behavior, but no such operation is defined in the paper.

### D3 — Major: the first circuit drawing conflicts with its controls; the final drawing repairs it

On p. 15, the first drawing begins with a filled A control in the left-hand group, whereas its prose calls that group the confusion case, requiring **A=0**. Controls are also split across columns and targets do not form an unambiguous pair of aligned multi-controlled gates. It should not be read as a valid gate-level specification.

The refined p. 16 circuit and compact p. 17 version agree with the stated rules: confusion uses `(A,C,B)=(0,1,1)` targeting R1; shift uses `(1,0,1)` targeting R2. The verification uses this final version, not a guessed interpretation of the malformed drawing.

### D4 — Major: “confusion/collapse” is a label, not implemented decoherence

The final circuit is unitary. It writes a reversible code; it contains no measurement, environment model, or decoherence channel. In the stable/confused superposition on p. 13, the final joint state retains the contexts. Tracing those contexts out gives

`ρR = |γ|² |S⟩⟨S| + |δ|² |X⟩⟨X|`,

not the pure response ket `γ|S⟩ + δ|X⟩`. The manuscript’s stated measurement probabilities are consistent with this mixture; its response-only coherence interpretation is not.

**Correction:** describe X as a confusion *code*, unless an actual measurement/channel is specified.

### D5 — Major: invalid contexts are indistinguishable from stable in the output code

On pp. 3–4, the Boolean expression returns false when `A=C`. The final circuit, with response 00, leaves these inputs at 00—the same code used for stable/valid. Thus equivalence between Boolean validity and a 00 response holds only on the admissible domain `A XOR C = 1`.

“Mutually exclusive” alone excludes 11 but does not exclude 00; the later basis restriction on p. 11 assumes **exactly one**. The four out-of-domain ACB inputs 000, 001, 110, 111 all remain at response 00 under the final circuit.

**Correction:** explicitly require `A XOR C = 1` and validate it, or separately encode invalid inputs. Do not silently count them as stable.

### D6 — Scope: the circuit does not calculate an answer shift or count asks

The opening response rule is `R(P,3)=A+δ` with `δ ≠ 0`. The final response code 01 reports “shifted”; it stores neither A nor δ and cannot verify their values or that two answers actually differ. Likewise “different answers but valid” is combined with “same answer” in code 00. A Boolean stability/validity flag is not an answer register.

B is an externally supplied third-ask flag; no counter or history mechanism is provided. The original piecewise rule gives no values beyond n=3, while a bare “not third” flag would also cover n≥4 unless the domain is limited.

**Correction:** call this a classifier for supplied conditions on asks 1–3, not a dynamical answer model. The model cannot establish the human-response claims empirically.

### D7 — Mathematical qualification: no calculus discontinuity or divergent limit has been established

On pp. 1–2, n and k index discrete questions/people. A changed third value is not by itself a calculus discontinuity, and an undefined third item does not establish divergence of a sequence. A limit as integer k approaches the finite isolated value 3 has no ordinary punctured accumulation process. Declaring a value undefined neither proves nor disproves the limit of a separately defined continuous extension.

**Correction:** use “third-step change” and “undefined third response,” or define a continuous extension and a genuine limit problem before making calculus claims. There is no defensible numerical limiting-case calculation for that undefined extension.

### D8 — Boundary behavior: a controlled NOT toggles; it does not overwrite

The intended classifications require an initially zero response register. With a nonzero response register, the gates XOR the codes: `10101 → 10100` removes a previous shift flag; `01101 → 01111` can reach the nominally unused 11 code. These are necessary reversible behaviors, not errors in the final gate construction.

**Correction:** state the 00 initialization requirement prominently and avoid calling 11 unreachable on the full 32-dimensional space.

## Corrected operator and proof

For bits a,c,b define

`f1=(1−a)cb` and `f2=a(1−c)b`.

The final circuit is exactly

`U|a,c,b,r1,r2⟩ = |a,c,b,r1 XOR f1,r2 XOR f2⟩`.

Since the control bits never change, the second application uses identical masks. XORing a bit twice with the same mask returns the original bit. Therefore **U²=I** on every basis state. This gives a bijection of the basis and hence a permutation matrix, so **U†U=I**. By linearity and inner-product preservation, this holds for arbitrary superpositions, not only classical inputs.

With `Pabc=|abc⟩⟨abc|` on the three input qubits, an explicit correct completion is

`U = (I8−P101−P011) ⊗ I4 + P101 ⊗ (I2⊗X) + P011 ⊗ (X⊗I2)`.

In particular it swaps all four pairs

- `10100 ↔ 10101`
- `10110 ↔ 10111`
- `01100 ↔ 01110`
- `01101 ↔ 01111`

and fixes all other basis states. This is the precise replacement for the p. 14 identity-on-all-other-states clause.

## Reproducibility and limits

`operator_verification.ipynb` contains executed code, captured outputs, the source-specific equations, exact finite-state checks, counterexamples, and the algebraic proof. `verify_operator.py` regenerates the notebook and figure using Python, NumPy, and Matplotlib.

**SymPy and Lean/lake were not installed.** The notebook includes a faithful optional SymPy transcription of the Boolean and matrix checks, but that cell is explicitly reported as skipped here. A dependency installation was not available without creating an unrelated mini-app, so no successful SymPy execution or machine-checked proof-assistant result is claimed. All reported finite-state identities were instead checked exactly with integer matrices/exhaustive enumeration; the phase and density-matrix checks use floating-point arithmetic with NumPy tolerances. The nearby-case extension is the proof and exhaustive verification on nonzero response registers, together with arbitrary-superposition reasoning.

No external literature, empirical response data, or simulated human answers were needed. This audit checks internal mathematics and gate behavior, not whether repetition causes real-world answer shifts or confusion.
