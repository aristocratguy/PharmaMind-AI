"""Model code only. No Streamlit in this file.
Connects the app to the PharmaMind PfDHODH model package (Random Forest trained on the
356 audited ChEMBL molecules).

Rule: a compound gets a score ONLY if its highest Tanimoto similarity to the training
molecules is 0.4 or more. Otherwise it is 'outside the model's range' and has no score."""
from pathlib import Path

import joblib
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem

IS_PLACEHOLDER = False
# Put pfdhodh_model.joblib next to this file (from pharmamind_model_package.zip)
MODEL_PATH = Path(__file__).parent / "pfdhodh_model.joblib"

INSIDE = "In range"
OUTSIDE = "Outside the model's range"

_bundle = None


def load_model():
    """Load the model package once and reuse it."""
    global _bundle
    if _bundle is None:
        _bundle = joblib.load(MODEL_PATH)
        # The model was saved with n_jobs=-1. For one molecule at a time, starting a thread per CPU costs more
        # than the prediction itself (about 4x slower in a test), and shared hosting has few cores.
        # One job gives exactly the same numbers.
        _bundle["model"].n_jobs = 1
    return _bundle


def is_valid_smiles(smiles) -> bool:
    s = str(smiles).strip()
    return bool(s) and Chem.MolFromSmiles(s) is not None


def featurize(smiles: str) -> np.ndarray:
    """Morgan fingerprint with the SAME settings as training (radius 2, 1,024 bits, chirality off).
    Returns a 0/1 array of length 1024."""
    info = load_model()["fingerprint"]
    mol = Chem.MolFromSmiles(str(smiles).strip())
    fp = AllChem.GetMorganFingerprintAsBitVect(
        mol, info["radius"], nBits=info["nBits"], useChirality=info["useChirality"])
    return np.array(list(fp), dtype=np.uint8)


def assess(smiles: str) -> dict:
    """Return {'similarity': float, 'in_range': bool, 'pIC50': float or None}.
    pIC50 is None when the compound is outside the model's range."""
    b = load_model()
    x = featurize(smiles).astype(float)
    train = b["train_fps"].astype(float)
    inter = train @ x
    sim = float((inter / (x.sum() + train.sum(axis=1) - inter)).max())   # max Tanimoto
    in_range = sim >= b["cutoff"]
    pic50 = None
    if in_range:
        pic50 = round(float(b["model"].predict(x[b["keep_bits"]].reshape(1, -1))[0]), 2)
    return {"similarity": round(sim, 3), "in_range": in_range, "pIC50": pic50}


def predict_pic50(smiles: str):
    """Predicted pIC50, or None if outside the model's range."""
    return assess(smiles)["pIC50"]


def range_flag(smiles: str) -> str:
    return INSIDE if assess(smiles)["in_range"] else OUTSIDE
