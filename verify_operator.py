"""Reproduce the executed notebook, audit report, and verification figure."""
from pathlib import Path
import json, io, contextlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT = Path(__file__).parent
cells = []
def md(s): cells.append({'cell_type':'markdown','metadata':{},'source':s.splitlines(True)})
def code(s): cells.append({'cell_type':'code','metadata':{},'source':s.splitlines(True),'execution_count':None,'outputs':[]})
md('''# Heaven’s Operator: exact finite-state and numerical audit
Source: *Heavens mistakes* (2026), 17-page supplied PDF. Page numbers are PDF pages.

**Result:** the final circuit (pp. 16–17) implements the four intended classifications. The purported unitary matrix (p. 14) does not: it has rank 30 rather than 32. These are different operators.

Conventions: big-endian register order `A,C,B,R1,R2`; `00` = stable/valid, `01` = shifted, `10` = confusion. The response register is initialized to `00` for the paper’s intended classification. No empirical data or fabricated samples are used.

Verification consists of exhaustive Boolean/integer checks, floating-point superposition tests, an algebraic proof, and an optional SymPy cross-check. Lean/lake and SymPy were unavailable in the execution environment; the SymPy cell is explicitly marked skipped, not verified. No proof-assistant certification is claimed.
''')
code('''import itertools
import numpy as np

def bits(i): return tuple(map(int, f'{i:05b}'))
def index(x): return sum(int(b) << (4-k) for k,b in enumerate(x))
def masks(a,c,b): return ((1-a)*c*b, a*(1-c)*b)
def final_gate(x):
    a,c,b,r1,r2 = x
    f1,f2 = masks(a,c,b)
    return (a,c,b,r1^f1,r2^f2)

basis = [bits(i) for i in range(32)]
I = np.eye(32, dtype=np.int64)
U = np.zeros((32,32), dtype=np.int64)
for j,x in enumerate(basis): U[index(final_gate(x)),j] = 1
M = I.copy()  # p.14: two replacements, identity everywhere else
for source,target in [('10100','10101'),('01100','01110')]:
    j,k = int(source,2),int(target,2)
    M[:,j] = 0
    M[k,j] = 1
assert np.array_equal(U.T@U,I)
assert np.array_equal(U@U,I)
assert np.array_equal(U,U.T)
assert not np.array_equal(M.T@M,I)
assert np.linalg.matrix_rank(M) == 30
print('Final circuit: exact U.T U = I, U² = I, U = U.T; all 32 states checked.')
print('Published p.14 matrix: rank', np.linalg.matrix_rank(M), '; nullity 2.')
print('Published/final-circuit disagreements:',sum(not np.array_equal(M[:,j],U[:,j]) for j in range(32)), 'of 32 columns.')
print('Frobenius unitarity defect of published matrix:', np.linalg.norm(M.T@M-I))
''')
code('''# Exhaustively check the Boolean derivation and all eight input settings.
rows=[]
for a,c,b in itertools.product((0,1), repeat=3):
    sop = (a and not c and not b) or (not a and c and not b)
    factored = (not b) and bool(a^c)
    assert bool(sop) == bool(factored)
    out = final_gate((a,c,b,0,0))[-2:]
    valid = bool(a^c)
    if valid: assert bool(sop) == (out==(0,0))
    label = {(0,0):'stable/valid',(0,1):'shifted',(1,0):'confusion'}[out]
    rows.append((f'{a}{c}{b}',valid,''.join(map(str,out)),label))
print('ACB  admissible  R1R2  label')
for row in rows: print(*row)
print('Boolean factorization: all 8 cases pass.')
# Directly test the four intended outcomes, not just consistency of formulas.
expected={'100':'00','101':'01','010':'00','011':'10'}
for inp,out in expected.items():
    assert ''.join(map(str,final_gate(tuple(map(int,inp+'00')))[-2:])) == out
# The two controlled gates commute, including on nonzero response registers.
def g1(x):
    a,c,b,r1,r2=x
    return a,c,b,r1^((1-a)*c*b),r2
def g2(x):
    a,c,b,r1,r2=x
    return a,c,b,r1,r2^(a*(1-c)*b)
assert all(g1(g2(x))==g2(g1(x))==final_gate(x) for x in basis)
assert all(final_gate(final_gate(x))==x for x in basis)
print('All 4 intended rows pass; both gate orders and reversal pass on all 32 states.')
''')
code('''# Optional SymPy transcription: this branch executes only if SymPy is installed.
try:
    import sympy as sp
except ImportError:
    print('SKIPPED: SymPy is not installed. Exact finite-state checks above DID execute.')
else:
    a,c,b = sp.symbols('A C B')
    sop = sp.Or(sp.And(a,sp.Not(c),sp.Not(b)),sp.And(sp.Not(a),c,sp.Not(b)))
    factored = sp.And(sp.Not(b),sp.Xor(a,c))
    assert sp.simplify_logic(sp.Xor(sop,factored)) == sp.false
    Us,Ms=sp.Matrix(U.tolist()),sp.Matrix(M.tolist())
    assert Us.T*Us == sp.eye(32) and Us**2 == sp.eye(32)
    assert Ms.rank()==30 and Ms.T*Ms != sp.eye(32)
    alpha,beta = sp.symbols('alpha beta', complex=True)
    excess=sp.expand_complex(sp.Abs(alpha+beta)**2-sp.Abs(alpha)**2-sp.Abs(beta)**2)
    print('SymPy Boolean and exact matrix checks passed; extra interference term:', excess)
''')
code('''# Normalized counterexamples to the p.12–13 response-only map T.
# Restricted domain order: |100>, |010>, |101>, |011>.
T = np.array([[1,1,0,0],[0,0,1,0],[0,0,0,1]],dtype=float)
superposition_results=[]
for sign,label in [(1,'in phase'),(-1,'opposite phase')]:
    small=np.array([1,sign,0,0])/np.sqrt(2)
    full=np.zeros(32)
    full[int('10000',2)]=1/np.sqrt(2)
    full[int('01000',2)]=sign/np.sqrt(2)
    nT=float(np.vdot(T@small,T@small).real)
    nU=float(np.vdot(U@full,U@full).real)
    assert np.isclose(nT, 2 if sign==1 else 0)
    assert np.isclose(nU,1)
    superposition_results.append((label,nT,nU))
print('Input phases; response-only squared norm; final-circuit squared norm')
for row in superposition_results: print(row)
# Published p.14 has its own collisions even with inputs retained.
for source,target in [('10100','10101'),('01100','01110')]:
    v=(I[:,int(source,2)]-I[:,int(target,2)])/np.sqrt(2)
    assert np.isclose(np.linalg.norm(v),1) and np.allclose(M@v,0)
print('Two explicit normalized null vectors of the p.14 matrix verified.')
# Nearby case: relative phase sweep through a complete period.
for phase in np.linspace(0,2*np.pi,65):
    small=np.array([1,np.exp(1j*phase),0,0])/np.sqrt(2)
    assert np.isclose(np.linalg.norm(T@small)**2,1+np.cos(phase))
    full=np.zeros(32,dtype=complex)
    full[int('10000',2)]=small[0]; full[int('01000',2)]=small[1]
    y=(U@full).reshape(8,4)
    response_rho=y.T@y.conj()
    assert np.allclose(response_rho,np.diag([1,0,0,0]))
print('65 relative phases: response-only norm² = 1+cos(phase); unitary circuit P(stable)=1.')
# Stable/confused superposition: partial trace, not coherent response-only addition.
for p in [0,0.25,0.5,0.75,1]:
    v=np.zeros(32); v[int('01000',2)]=np.sqrt(p); v[int('01100',2)]=np.sqrt(1-p)
    y=(U@v).reshape(8,4)
    assert np.allclose(y.T@y.conj(),np.diag([p,0,1-p,0]))
print('Stable/confused mixture probabilities verified at p=0,.25,.5,.75,1.')
''')
md('''## Algebraic proof and corrected operator
Define `f1=(1-A)CB` and `f2=A(1-C)B`, with bits in `{0,1}`. The final circuit is

`U|A,C,B,r1,r2> = |A,C,B,r1 XOR f1,r2 XOR f2>`.

The controls never change. A second application XORs each unchanged mask twice, so `U²=I`. Therefore the basis map is bijective; its matrix is a permutation and `U†U=I`. This proves unitarity on **all** response-register initializations, not just `00`, and by linearity on every superposition. The two gates commute because their controls are unchanged and their targets are different.

Equivalently, with `Pabc=|abc><abc|` on the input register,

`U = (I8-P101-P011) ⊗ I4 + P101 ⊗ (I2⊗X) + P011 ⊗ (X⊗I2)`.

This is the operator implemented by the final circuit, not the p.14 operator with identity on all unlisted states. The final circuit additionally swaps `10100 ↔ 10101`, `10110 ↔ 10111`, `01100 ↔ 01110`, and `01101 ↔ 01111`.

For the response-only map `T`, `T(alpha|100>+beta|010>)=(alpha+beta)|S>` is a correct linear calculation but is **not** deterministic quantum evolution: its norm squared need not be one. In contrast the corrected circuit yields `alpha|100,S>+beta|010,S>`. Tracing out the orthogonal input contexts produces `|S><S|` for any normalized alpha,beta. There is no enhanced stable probability. The stable/confused example produces a diagonal reduced mixture; its stated probabilities are correct, but a coherent response-only ket is not the reduced state.

## Scope of the test
The circuit labels responses; it does not store or modify an actual answer, count queries, create decoherence, or establish an empirical law of human response. `B` is a supplied flag. The initial piecewise rule specifies only asks 1,2,3; later asks have no defined behavior. A finite, integer-indexed third item does not establish a calculus discontinuity or divergent limit. See the discrepancy report for page-specific findings.
''')
# Execute code cells and preserve all printed evidence in a portable notebook.
ns={}
count=0
for cell in cells:
    if cell['cell_type']=='code':
        count+=1
        capture=io.StringIO()
        with contextlib.redirect_stdout(capture): exec(''.join(cell['source']),ns)
        cell['execution_count']=count
        cell['outputs']=[{'output_type':'stream','name':'stdout','text':capture.getvalue().splitlines(True)}]
notebook={'cells':cells,'metadata':{'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python','version':'3'}},'nbformat':4,'nbformat_minor':5}
(OUT/'operator_verification.ipynb').write_text(json.dumps(notebook,indent=2))

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig=plt.figure(figsize=(8,9),facecolor='#f6f8fc')
fig.text(.07,.95,'HEAVEN’S OPERATOR',fontsize=22,weight='bold',color='#132b46')
fig.text(.07,.912,'Final circuit passes. Published matrix needs repair.',fontsize=13,color='#30475d')
ax=fig.add_axes([.07,.52,.86,.33]); ax.axis('off')
headers=['Input ACB','Context','Output','Check']
data=[['100','Same · ask 1/2','00  Stable','PASS'],['101','Same · ask 3','01  Shifted','PASS'],['010','Different · before 3','00  Valid','PASS'],['011','Different · ask 3','10  Confused','PASS']]
table=ax.table(cellText=data,colLabels=headers,loc='center',cellLoc='left',colLoc='left',colWidths=[.17,.36,.29,.18])
table.auto_set_font_size(False);table.set_fontsize(11);table.scale(1,2.1)
for (r,c),cell in table.get_celld().items():
    cell.set_edgecolor('#e1e7ef')
    if r==0: cell.set_facecolor('#163750');cell.set_text_props(color='white',weight='bold')
    else:
        cell.set_facecolor('white' if r%2 else '#eaf1f7')
        if c==3:cell.set_text_props(color='#087d64',weight='bold')
fig.text(.07,.51,'Decisive test: does a normalized state stay normalized?',fontsize=12,weight='bold',color='#132b46')
ax2=fig.add_axes([.11,.20,.80,.24],facecolor='white')
x=np.arange(2);w=.33
ax2.bar(x-w/2,[2,0],w,label='Response-only map (pp. 12–13)',color='#d26055')
ax2.bar(x+w/2,[1,1],w,label='Final circuit (pp. 16–17)',color='#168b88')
ax2.axhline(1,color='#30475d',ls='--',lw=1)
ax2.set_xticks(x,['In-phase contexts','Opposite-phase contexts']);ax2.set_ylim(0,2.5);ax2.set_ylabel('Output norm squared');ax2.set_yticks([0,1,2])
ax2.legend(loc='upper center',fontsize=9,frameon=False)
for i,vals in enumerate([(2,0),(1,1)]):
    for j,y in enumerate(vals):ax2.text(j+(-w/2 if i==0 else w/2),y+.07,str(y),ha='center',fontsize=12,weight='bold')
ax2.spines[['top','right']].set_visible(False)
fig.text(.07,.12,'32 basis states checked exactly • 65 relative phases tested',fontsize=11,weight='bold',color='#132b46')
fig.text(.07,.05,'p. 14 matrix: rank 30/32. Final circuit: unitary, reversible, self-inverse.\nScope: a response classifier—not an answer-shift or decoherence model.',fontsize=10,color='#30475d',linespacing=1.6)
fig.savefig(OUT/'verification_at_a_glance.png',dpi=180,facecolor=fig.get_facecolor())
plt.close(fig)
print('Executed notebook and figure generated; all active assertions passed.')
