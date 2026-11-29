git"""Model code only. No Streamlit in this file.
Gift and Spetsnaz replace the placeholder functions below; app.py stays unchanged
as long as the function names and return types stay the same."""
import hashlib
from rdkit import Chem

IS_PLACEHOLDER = True  # set to False when the real model is connected

CONF_CLOSE = "close to training data"
CONF_LOW = "too different, low confidence"
CONF_PENDING = "not available yet"


def load_model():
    # TODO (Gift): load the saved model file, e.g. joblib.load("model.pkl")
    return None


def is_valid_smiles(smiles) -> bool:
    s = str(smiles).strip()
    return bool(s) and Chem.MolFromSmiles(s) is not None


def featurize(smiles: str):
    # TODO (Spetsnaz): Morgan fingerprints and descriptors, identical to the
    # training pipeline, so the app produces the same features as training.
    raise NotImplementedError


def predict_pic50(smiles: str) -> float:
    """PLACEHOLDER: returns a fake number. Replace with the real model call."""
    h = int(hashlib.md5(smiles.encode()).hexdigest(), 16)
    return round(4 + (h % 400) / 100, 2)


def confidence_flag(smiles: str) -> str:
    """PLACEHOLDER (Gift): return CONF_CLOSE or CONF_LOW once the logic exists."""
    return CONF_PENDING
