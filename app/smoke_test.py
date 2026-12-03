"""Quick check that the PharmaMind model loads and behaves correctly.
Run from the folder that holds model.py and pfdhodh_model.joblib:  python smoke_test.py"""
import model  # our model.py

tests = [
    # (label, SMILES, what we expect)
    ("training molecule", "Cc1nc2cc(F)c(F)cc2n1-c1ccc(C(=O)NC2CC2)s1", "in range, pIC50 about 7.05"),
    ("far-away molecule (ethanol)", "CCO", "outside the range, no score"),
]

for label, smi, expect in tests:
    result = model.assess(smi)            # similarity, in_range, pIC50
    print(f"{label}: {result}   <- expected: {expect}")

# an invalid SMILES must be rejected, not crash the app
print("invalid SMILES accepted?", model.is_valid_smiles("not a smiles"), "<- expected: False")
