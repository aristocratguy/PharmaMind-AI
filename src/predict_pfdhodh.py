"""Score compounds with the PharmaMind PfDHODH model.
Usage: python predict_pfdhodh.py input.csv SMILES_COLUMN output.csv [model.joblib]
Output columns: similarity (max Tanimoto to training set), in_range, predicted_pIC50 (only if in range).
Needs RDKit, pandas, numpy, scikit-learn, joblib.
"""
import sys
import numpy as np, pandas as pd, joblib

def smiles_to_bits(smi, fpinfo):
    """Return a 0/1 numpy array, or None if RDKit cannot read the SMILES."""
    from rdkit import Chem
    from rdkit.Chem import AllChem
    m = Chem.MolFromSmiles(str(smi))
    if m is None:
        return None
    fp = AllChem.GetMorganFingerprintAsBitVect(m, fpinfo["radius"], nBits=fpinfo["nBits"],
                                               useChirality=fpinfo["useChirality"])
    return np.array(list(fp), dtype=np.uint8)

def score_bits(B, bundle):
    """B = array (n, 1024) of fingerprints. Returns similarity, in_range, prediction."""
    T = bundle["train_fps"].astype(float)
    B = B.astype(float)
    inter = B @ T.T
    sim = (inter / (B.sum(1)[:, None] + T.sum(1)[None, :] - inter)).max(axis=1)   # Tanimoto
    in_range = sim >= bundle["cutoff"]
    pred = bundle["model"].predict(B[:, bundle["keep_bits"]])
    pred = np.where(in_range, pred, np.nan)    # no score outside the model's range
    return sim, in_range, pred


_BUNDLE = None
def predict_smiles(smiles, model_path="pfdhodh_model.joblib"):
    """Drop-in function for the app. Input: one SMILES string.
    Output: (predicted_pIC50 or None, "inside" / "outside" / "invalid SMILES", similarity)."""
    global _BUNDLE
    if _BUNDLE is None:
        _BUNDLE = joblib.load(model_path)
    bits = smiles_to_bits(smiles, _BUNDLE["fingerprint"])
    if bits is None:
        return None, "invalid SMILES", None
    sim, inr, pred = score_bits(bits.reshape(1, -1), _BUNDLE)
    if inr[0]:
        return round(float(pred[0]), 2), "inside", round(float(sim[0]), 3)
    return None, "outside", round(float(sim[0]), 3)

def main(path, col, out, model_path="pfdhodh_model.joblib"):
    bundle = joblib.load(model_path)
    df = pd.read_csv(path)
    bits = [smiles_to_bits(s, bundle["fingerprint"]) for s in df[col]]
    ok = [b is not None for b in bits]
    res = df.copy()
    res["similarity"] = np.nan; res["in_range"] = ""; res["predicted_pIC50"] = np.nan
    if any(ok):
        B = np.vstack([b for b in bits if b is not None])
        sim, inr, pred = score_bits(B, bundle)
        idx = res.index[ok]
        res.loc[idx, "similarity"] = sim.round(3)
        res.loc[idx, "in_range"] = np.where(inr, "yes", "outside the model's range")
        res.loc[idx, "predicted_pIC50"] = np.round(pred, 2)
    res.loc[[not o for o in ok], "in_range"] = "SMILES not readable"
    res.to_csv(out, index=False)
    print(res["in_range"].value_counts().to_string())

if __name__ == "__main__":
    main(*sys.argv[1:])
