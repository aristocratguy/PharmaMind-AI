"""Build the PharmaMind PfDHODH model package from training_fingerprints.csv.
No RDKit needed here: the fingerprints are already in the file.
Usage: python build_final_model.py [--with-bindingdb]
Default = the 356 audited ChEMBL molecules (the project model). --with-bindingdb adds 138 BindingDB molecules (extended, optional).
"""
import sys, json, platform
import numpy as np, pandas as pd, sklearn, joblib
from sklearn.ensemble import RandomForestRegressor

CUTOFF = 0.4                       # max Tanimoto similarity below which a compound is "outside the model's range"
chembl_only = "--with-bindingdb" not in sys.argv

df = pd.read_csv("training_fingerprints.csv")
if chembl_only:
    df = df[df["source"].str.startswith("ChEMBL")]        # the 356 ChEMBL molecules only
fp_cols = [f"fp_{i}" for i in range(1024)]
X = df[fp_cols].values.astype(np.uint8)
y = df["pIC50"].values

# Drop bits that are 0 for every training molecule (they carry no information)
keep_bits = np.where(X.sum(axis=0) > 0)[0]

model = RandomForestRegressor(n_estimators=500, max_depth=20, random_state=0, n_jobs=-1)
model.fit(X[:, keep_bits], y)

bundle = {
    "model": model,
    "keep_bits": keep_bits,            # which of the 1024 bits the model uses
    "train_fps": X,                    # all training fingerprints, for the similarity check
    "cutoff": CUTOFF,
    "fingerprint": {"type": "Morgan", "radius": 2, "nBits": 1024, "useChirality": False},
}
name = "pfdhodh_model.joblib" if chembl_only else "pfdhodh_model_extended_494.joblib"
joblib.dump(bundle, name)

json.dump({
    "training_molecules": int(len(df)),
    "bits_used": int(len(keep_bits)),
    "model": "RandomForestRegressor(n_estimators=500, max_depth=20, random_state=0)",
    "applicability_cutoff_max_tanimoto": CUTOFF,
    "target": "pIC50 vs P. falciparum DHODH (ChEMBL CHEMBL3486)",
    "sklearn": sklearn.__version__, "python": platform.python_version(),
    "sources": "ChEMBL (CC BY-SA 3.0)" + ("" if chembl_only else "; BindingDB (Gilson et al., doi 10.1093/nar/gkv1072)"),
}, open(name.replace(".joblib", "_settings.json"), "w"), indent=2)
print("saved", name, "| molecules:", len(df), "| bits used:", len(keep_bits))
