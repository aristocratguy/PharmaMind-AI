"""PharmaMind AI - Streamlit interface. Run: streamlit run app.py
All model logic lives in model.py."""
import pandas as pd
import streamlit as st
from rdkit import Chem
from rdkit.Chem import Draw

import model

NOTICE = ("Scores are rough rankings, given only for compounds similar to known PfDHODH inhibitors. "
          "A compound marked \"Outside the model's range\" is not necessarily inactive; "
          "the model cannot judge it.")
COLS = ["Rank", "SMILES", "Predicted pIC50", "Similarity", "Range"]

st.set_page_config(page_title="PharmaMind AI", layout="wide")


@st.cache_resource
def get_model():
    return model.load_model()


def screen(smiles_list):
    """Split compounds into: ranked (in range), outside the range (no score), invalid."""
    rows, bad = [], []
    for i, s in enumerate(smiles_list, start=1):
        s = str(s).strip()
        if model.is_valid_smiles(s):
            a = model.assess(s)
            rows.append({"SMILES": s, "Predicted pIC50": a["pIC50"], "Similarity": a["similarity"],
                         "Range": model.INSIDE if a["in_range"] else model.OUTSIDE})
        else:
            bad.append({"Row": i, "SMILES": s})
    df = pd.DataFrame(rows, columns=["SMILES", "Predicted pIC50", "Similarity", "Range"])
    inside = df[df["Range"] == model.INSIDE].sort_values(
        "Predicted pIC50", ascending=False).reset_index(drop=True)
    inside.insert(0, "Rank", inside.index + 1)            # only in-range compounds get a rank
    outside = df[df["Range"] == model.OUTSIDE].sort_values(
        "Similarity", ascending=False).reset_index(drop=True)
    return inside, outside, pd.DataFrame(bad, columns=["Row", "SMILES"])


def show_results(inside, outside, bad):
    if not bad.empty:
        st.warning(f"{len(bad)} invalid SMILES were skipped. Please check these rows:")
        st.dataframe(bad, hide_index=True)
    if inside.empty and outside.empty:
        st.error("No valid compounds to screen.")
        return
    st.subheader(f"Ranked: in the model's range ({len(inside)})")
    if inside.empty:
        st.info("None of these compounds is similar enough to the training data to be scored.")
    else:
        st.dataframe(
            inside[COLS], hide_index=True,
            column_config={"Predicted pIC50": st.column_config.ProgressColumn(
                "Predicted pIC50", min_value=0, max_value=10, format="%.2f")})
    st.subheader(f"Outside the model's range ({len(outside)}): no score given")
    if not outside.empty:
        st.dataframe(outside[["SMILES", "Similarity", "Range"]], hide_index=True)
    full = pd.concat([inside, outside], ignore_index=True)[COLS]     # blank score and rank for out-of-range
    full["Rank"] = full["Rank"].astype("Int64")                     # whole numbers (1, 2, 3), blank for out-of-range
    st.download_button("Download results (CSV)", full.to_csv(index=False),
                       "pharmamind_results.csv", "text/csv")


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
            a = model.assess(s)
            left, right = st.columns(2)
            left.image(Draw.MolToImage(Chem.MolFromSmiles(s), size=(350, 300)))
            right.write(f"Similarity to training data: {a['similarity']}")
            if a["in_range"]:
                right.metric("Predicted pIC50", a["pIC50"])
            else:
                right.warning("Outside the model's range: no score is given. "
                              "This does not mean the compound is inactive.")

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
                show_results(*screen(data["smiles"].tolist()))
