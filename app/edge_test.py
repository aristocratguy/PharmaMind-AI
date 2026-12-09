"""PharmaMind edge-case test. Run from the repo root:  python app/edge_test.py
Needs RDKit (the same environment as the app). Checks that odd inputs never crash and never get a silly score."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
import chem, model

CASES = [  # (label, smiles, should_be_valid)
    ("normal training molecule", "Cc1nc2cc(F)c(F)cc2n1-c1ccc(C(=O)NC2CC2)s1", True),
    ("same molecule, different SMILES spelling", "O=C(NC1CC1)c1ccc(s1)-n1c(C)nc2cc(F)c(F)cc12", True),
    ("salt (sodium salt of aspirin)", "CC(=O)Oc1ccccc1C(=O)[O-].[Na+]", True),
    ("charged molecule", "C[N+](C)(C)CC(=O)[O-]", True),
    ("stereochemistry (L-alanine)", "C[C@H](N)C(=O)O", True),
    ("large molecule (steroid)", "CC12CCC3C(CCC4=CC(=O)CCC34C)C1CCC2O", True),
    ("very large (peptide-like)", "CC(C)C[C@H](NC(=O)[C@H](Cc1ccccc1)NC(=O)[C@H](CC(C)C)NC(=O)[C@@H](N)CO)C(=O)N[C@@H](CCCCN)C(=O)O", True),
    ("inorganic-ish / metal", "[Cu+2]", True),
    ("single atom", "C", True),
    ("leading/trailing spaces", "  CCO  ", True),
    ("empty string", "", False),
    ("spaces inside", "CC O", False),
    ("not a molecule", "hello", False),
    ("unbalanced bracket", "CC(C", False),
    ("open ring", "C1CC", False),
    ("wrong case Cl", "CCCL", False),
    ("too long (700 chars)", "C" * 700, False),
    ("None", None, False),
]
fails = 0
for label, smi, want_valid in CASES:
    try:
        ok, msg, _ = chem.check_smiles(smi)
        if ok != want_valid:
            print(f"FAIL  {label}: validity {ok}, expected {want_valid}"); fails += 1; continue
        if not ok:
            print(f"PASS  {label}: rejected with message -> {msg[:70]}"); continue
        a = model.assess(str(smi).strip())
        p, sim, inr = a["pIC50"], a["similarity"], a["in_range"]
        bad = (inr and (p is None or not (2 <= p <= 11))) or ((not inr) and p is not None) or not (0 <= sim <= 1)
        if bad:
            print(f"FAIL  {label}: pIC50={p} sim={sim} in_range={inr}"); fails += 1; continue
        proc = chem.process_molecule(str(smi).strip()); assert proc["ok"]
        print(f"PASS  {label}: sim={sim:.2f} " + (f"pIC50={p:.2f}" if inr else "no score (outside range)"))
    except Exception as e:
        print(f"FAIL  {label}: crashed with {type(e).__name__}: {e}"); fails += 1
# the same molecule written two ways must give the same answer
a1 = model.assess(CASES[0][1]); a2 = model.assess(CASES[1][1])
same = abs((a1["pIC50"] or 0) - (a2["pIC50"] or 0)) < 1e-9
print(("PASS" if same else "FAIL") + "  two spellings of one molecule give the same score"); fails += (not same)
# 3D for a few
for smi in ("CCO", CASES[0][1], "CC(=O)Oc1ccccc1C(=O)[O-].[Na+]"):
    blk, note = chem.conformer_molblock(smi); print(("PASS" if blk else "NOTE") + f"  3D for {smi[:30]}: {note}")
print("\nALL EDGE-CASE CHECKS PASSED" if not fails else f"\n{fails} CHECK(S) FAILED - send me this output")
