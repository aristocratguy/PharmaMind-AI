"""PharmaMind AI - Streamlit interface. Run: streamlit run app.py
All model logic lives in model.py."""
import pandas as pd
import streamlit as st
from rdkit import Chem
from rdkit.Chem import Draw

import model

NOTICE = ("Predictions are rough rankings for prioritising compounds for lab testing, "
          "not exact potency values.")
COLS = ["Rank", "SMILES", "Predicted pIC50", "Confidence"]

st.set_page_config(page_title="PharmaMind AI", layout="wide")


@st.cache_resource
def get_model():
    return model.load_model()


def rank(smiles_list):
    rows, bad = [], []
    for i, s in enumerate(smiles_list, start=1):
        s = str(s).strip()
        if model.is_valid_smiles(s):
            rows.append({"SMILES": s,
                         "Predicted pIC50": model.predict_pic50(s),
                         "Confidence": model.confidence_flag(s)})
        else:
            bad.append({"Row": i, "SMILES": s})
    df = pd.DataFrame(rows, columns=["SMILES", "Predicted pIC50", "Confidence"])
    df = df.sort_values("Predicted pIC50", ascending=False).reset_index(drop=True)
    df.insert(0, "Rank", df.index + 1)
    return df, pd.DataFrame(bad, columns=["Row", "SMILES"])


def show_results(df, bad):
    if not bad.empty:
        st.warning(f"{len(bad)} invalid SMILES were skipped. Please check these rows:")
        st.dataframe(bad, hide_index=True)
    if df.empty:
        st.error("No valid compounds to rank.")
        return
    st.dataframe(
        df[COLS], hide_index=True,
        column_config={"Predicted pIC50": st.column_config.ProgressColumn(
            "Predicted pIC50", min_value=0, max_value=10, format="%.2f")})
    st.download_button("Download ranked results (CSV)",
                       df[COLS].to_csv(index=False), "ranked_results.csv", "text/csv")


get_model()
st.title("PharmaMind AI")
st.caption("Predicting inhibitory potency against PfDHODH")
st.info(NOTICE)
if model.IS_PLACEHOLDER:
    st.warning("Placeholder model: the numbers below are not real predictions.")

single, batch = st.tabs(["Single compound", "Batch screening"])

with single:
    smiles = st.text_input("Compound SMILES", placeholder="Paste a SMILES string")
    if st.button("Predict", type="primary"):
        if not model.is_valid_smiles(smiles):
            st.error("That is not a valid SMILES string. Please check it and try again.")
        else:
            s = smiles.strip()
            left, right = st.columns(2)
            left.image(Draw.MolToImage(Chem.MolFromSmiles(s), size=(350, 300)))
            right.metric("Predicted pIC50", model.predict_pic50(s))
            right.write(f"Confidence: {model.confidence_flag(s)}")

with batch:
    file = st.file_uploader("Upload a CSV with a 'smiles' column", type="csv")
    if file:
        try:
            data = pd.read_csv(file)
        except Exception:
            st.error("Could not read that file. Please upload a valid CSV.")
            data = None
        if data is not None:
            data.columns = [str(c).strip().lower() for c in data.columns]
            if "smiles" not in data.columns:
                st.error("The CSV needs a column named 'smiles'.")
            else:
                show_results(*rank(data["smiles"].tolist()))
