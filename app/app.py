"""PharmaMind AI - Streamlit interface. Run: streamlit run app.py
All model logic lives in model.py. This file is only the look and the flow."""
import html
import math

import pandas as pd
import streamlit as st
from rdkit import Chem
from rdkit.Chem import Draw

import model

st.set_page_config(page_title="PharmaMind AI", page_icon="🧬", layout="wide")

COLS = ["Rank", "SMILES", "Predicted pIC50", "Similarity", "Range"]
CUTOFF = 0.4  # same range rule as model.py: similarity below this = no score

EXAMPLES = {
    "Try a training-set molecule": "Cc1nc2cc(F)c(F)cc2n1-c1ccc(C(=O)NC2CC2)s1",
    "Try a simple molecule (ethanol)": "CCO",
    "Try aspirin": "CC(=O)Oc1ccccc1C(=O)O",
}

# ------------------------------------------------------------------ styling
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.block-container { padding-top: 1.2rem; max-width: 1180px; }
footer { visibility: hidden; }

.hero { position: relative; overflow: hidden; border-radius: 24px; padding: 44px 48px;
  background: linear-gradient(135deg, #0A3F3D 0%, #0B6E6B 60%, #17917F 100%); color: #F5F8F7; margin-bottom: 20px; }
.hero:before { content: ""; position: absolute; right: -40px; top: -30px; width: 520px; height: 360px; opacity: .16;
  background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='104' height='90' viewBox='0 0 104 90'><g fill='none' stroke='white' stroke-width='2'><path d='M26 2 L52 17 L52 47 L26 62 L0 47 L0 17 Z'/><path d='M78 32 L104 47 L104 77 L78 92 L52 77 L52 47 Z'/></g></svg>");
  background-size: 104px 90px; }
.hero > * { position: relative; }
.hero .eyebrow { font-size: 13px; font-weight: 600; letter-spacing: 2px; text-transform: uppercase; color: #F2B07A; margin: 0 0 10px 0; }
.hero h1 { font-family: 'Space Grotesk', sans-serif; font-size: 58px; line-height: 1.05; margin: 0 0 12px 0; color: #F5F8F7; padding: 0; }
.hero .sub { font-size: 19px; line-height: 1.5; color: #CFE5E2; max-width: 640px; margin: 0 0 24px 0; }
.chips { display: flex; flex-wrap: wrap; gap: 10px; }
.chip { background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.28); border-radius: 999px;
  padding: 7px 16px; font-size: 14px; font-weight: 600; color: #F5F8F7; }

.card { background: #FFFFFF; border: 1px solid #C5D8D5; border-radius: 20px; padding: 24px 26px; color: #14302E; margin-bottom: 14px; }
.card h4 { font-family: 'Space Grotesk', sans-serif; font-size: 18px; margin: 0 0 8px 0; color: #14302E; padding: 0; }
.card p { margin: 0; font-size: 15px; line-height: 1.5; color: #4A6663; }
.card.warn { background: #FBE8D8; border-color: #E3B58F; }
.card.warn h4, .card.warn p { color: #7A3606; }
.card.good { border: 2px solid #0B6E6B; }
.badge { display: inline-block; border-radius: 999px; padding: 5px 14px; font-size: 13px; font-weight: 700; margin-bottom: 10px; }
.gauge { text-align: center; margin: 4px 0 8px 0; }
.badge.in { background: #D8F0EC; color: #0A3F3D; }
.badge.out { background: #F7D3B5; color: #7A3606; }
.num { font-family: 'Space Grotesk', sans-serif; font-size: 44px; font-weight: 700; line-height: 1; margin: 6px 0; }
.num.teal { color: #0B6E6B; } .num.amber { color: #9A4309; }
.meter { position: relative; height: 12px; border-radius: 8px; background: #E4EEEC; margin: 14px 0 6px 0; }
.meter .fill { height: 12px; border-radius: 8px; background: linear-gradient(90deg, #A9D2CE, #0B6E6B); }
.meter .tick { position: absolute; top: -5px; width: 2px; height: 22px; background: #9A4309; }
.meter-lab { display: flex; justify-content: space-between; font-size: 12px; color: #4A6663; }
.steps { display: flex; gap: 14px; flex-wrap: wrap; margin: 6px 0 14px 0; }
.step { flex: 1; min-width: 190px; background: #FFFFFF; border: 1px solid #C5D8D5; border-radius: 20px; padding: 20px; color: #14302E; }
.step .n { display: inline-block; background: #0B6E6B; color: #FFFFFF; font-weight: 700; border-radius: 999px; padding: 2px 14px; margin-bottom: 10px; }
.step h4 { margin: 0 0 6px 0; font-family: 'Space Grotesk', sans-serif; font-size: 17px; color: #14302E; padding: 0; }
.step p { margin: 0; font-size: 14px; line-height: 1.45; color: #4A6663; }
.tiles { display: flex; gap: 14px; flex-wrap: wrap; margin: 6px 0 14px 0; }
.tile { flex: 1; min-width: 150px; background: #FFFFFF; border: 1px solid #C5D8D5; border-radius: 20px; padding: 18px 20px; color: #14302E; }
.tile .big { font-family: 'Space Grotesk', sans-serif; font-size: 38px; font-weight: 700; line-height: 1; color: #0B6E6B; }
.tile.warn { background: #FBE8D8; border-color: #E3B58F; } .tile.warn .big { color: #9A4309; }
.tile .lab { font-size: 13px; margin-top: 8px; color: #4A6663; line-height: 1.4; }
.tile.warn .lab { color: #7A3606; }
.foot { text-align: center; font-size: 13px; color: #6B8581; margin: 30px 0 10px 0; }
</style>
"""


# --- pure helpers start (no Streamlit, no RDKit: they only build HTML) ---
def potency_label(p):
    """Plain-words label for a predicted pIC50. pIC50 7 means an IC50 of 100 nM."""
    if p >= 7:
        return "Strong"
    if p >= 6:
        return "Moderate"
    return "Weak"


def gauge_svg(p):
    """Half-circle gauge for a pIC50 between 0 and 10."""
    f = min(max(float(p) / 10.0, 0.0), 1.0)
    theta = math.pi - math.pi * f
    x = 100 + 80 * math.cos(theta)
    y = 100 - 80 * math.sin(theta)
    return (
        "<svg viewBox='0 0 200 118' width='100%' style='max-width:260px'>"
        "<path d='M20 100 A80 80 0 0 1 180 100' fill='none' stroke='#E4EEEC' stroke-width='16' stroke-linecap='round'/>"
        f"<path d='M20 100 A80 80 0 0 1 {x:.2f} {y:.2f}' fill='none' stroke='#0B6E6B' stroke-width='16' stroke-linecap='round'/>"
        f"<text x='100' y='92' text-anchor='middle' font-family='Space Grotesk, sans-serif' font-size='38' font-weight='700' fill='#14302E'>{float(p):.2f}</text>"
        "<text x='100' y='112' text-anchor='middle' font-size='11' fill='#4A6663'>predicted pIC50</text>"
        "</svg>"
    )


def meter_html(sim, cutoff=0.4):
    """Bar showing similarity to the training data, with a marker at the cut-off."""
    w = min(max(float(sim), 0.0), 1.0) * 100
    return (
        f"<div class='meter'><div class='fill' style='width:{w:.1f}%'></div>"
        f"<div class='tick' style='left:{cutoff * 100:.0f}%'></div></div>"
        f"<div class='meter-lab'><span>0</span><span>cut-off {cutoff}</span><span>1</span></div>"
    )


def result_card_html(a, cutoff=0.4):
    """Result card for one compound. a = {'similarity', 'in_range', 'pIC50'}."""
    sim = a["similarity"]
    if a["in_range"]:
        return (
            "<div class='card good'><span class='badge in'>In the model's range</span>"
            f"<div class='gauge'>{gauge_svg(a['pIC50'])}</div>"
            f"<h4>{potency_label(a['pIC50'])} predicted potency</h4>"
            "<p>pIC50 7 means an IC50 of 100 nM. Higher is stronger.</p></div>"
            "<div class='card'><h4>Similarity to training molecules</h4>"
            f"<div class='num teal'>{sim:.2f}</div>{meter_html(sim, cutoff)}"
            "<p>This compound has close relatives in the training data, so the score is meaningful.</p></div>"
        )
    return (
        "<div class='card warn'><span class='badge out'>Outside the model's range</span>"
        "<div class='num amber'>No score</div>"
        "<h4>The model cannot judge this compound</h4>"
        "<p>It is too different from the molecules the model learned from. "
        "That does not mean the compound is inactive.</p></div>"
        "<div class='card'><h4>Similarity to training molecules</h4>"
        f"<div class='num amber'>{sim:.2f}</div>{meter_html(sim, cutoff)}"
        f"<p>A score is only given at {cutoff} or higher.</p></div>"
    )


def tiles_html(items):
    """items = [(big text, label, 'good' or 'warn'), ...]"""
    out = "<div class='tiles'>"
    for big, lab, kind in items:
        cls = "tile warn" if kind == "warn" else "tile"
        out += f"<div class='{cls}'><div class='big'>{html.escape(str(big))}</div><div class='lab'>{html.escape(lab)}</div></div>"
    return out + "</div>"
# --- pure helpers end ---


# ------------------------------------------------------------------ model glue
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
    if inside.empty and outside.empty:
        if not bad.empty:
            st.warning(f"{len(bad)} invalid SMILES were skipped. Please check these rows:")
            st.dataframe(bad, hide_index=True)
        st.error("No valid compounds to screen.")
        return
    total = len(inside) + len(outside) + len(bad)
    st.markdown(tiles_html([
        (total, "compounds uploaded", "good"),
        (len(inside), "scored and ranked (in range)", "good"),
        (len(outside), "outside the range, no score", "warn"),
        (len(bad), "invalid SMILES skipped", "warn"),
    ]), unsafe_allow_html=True)
    if not bad.empty:
        st.warning(f"{len(bad)} invalid SMILES were skipped. Please check these rows:")
        st.dataframe(bad, hide_index=True)

    st.subheader(f"Ranked: in the model's range ({len(inside)})")
    if inside.empty:
        st.info("None of these compounds is similar enough to the training data to be scored.")
    else:
        top = inside.head(3)
        cols = st.columns(len(top))
        for col, (_, r) in zip(cols, top.iterrows()):
            col.image(Draw.MolToImage(Chem.MolFromSmiles(r["SMILES"]), size=(300, 220)))
            col.markdown(f"**#{int(r['Rank'])}  ·  pIC50 {r['Predicted pIC50']:.2f}**  \n{potency_label(r['Predicted pIC50'])} predicted potency")
        st.dataframe(
            inside[COLS], hide_index=True,
            column_config={"Predicted pIC50": st.column_config.ProgressColumn(
                "Predicted pIC50", min_value=0, max_value=10, format="%.2f")})
        chart = pd.DataFrame({"Predicted pIC50": inside["Predicted pIC50"].values},
                             index=[f"#{int(r)}" for r in inside["Rank"]])
        st.bar_chart(chart, color="#0B6E6B")

    st.subheader(f"Outside the model's range ({len(outside)}): no score given")
    if outside.empty:
        st.caption("Every valid compound was in range.")
    else:
        st.caption("Low similarity does not mean inactive. It means the model cannot judge these.")
        st.dataframe(outside[["SMILES", "Similarity", "Range"]], hide_index=True)

    full = pd.concat([inside, outside], ignore_index=True)[COLS]     # blank score and rank for out-of-range
    full["Rank"] = full["Rank"].astype("Int64")                     # whole numbers (1, 2, 3), blank for out-of-range
    st.download_button("Download results (CSV)", full.to_csv(index=False),
                       "pharmamind_results.csv", "text/csv", type="primary")


def set_example(value):
    st.session_state["smiles_box"] = value


# ------------------------------------------------------------------ page
get_model()
st.markdown(CSS, unsafe_allow_html=True)
st.markdown(
    "<div class='hero'><p class='eyebrow'>Malaria drug discovery &nbsp;·&nbsp; target PfDHODH</p>"
    "<h1>PharmaMind AI</h1>"
    "<p class='sub'>Screen compounds against a key malaria enzyme, and know when the model "
    "can be trusted and when it cannot.</p>"
    "<div class='chips'><span class='chip'>Trained on 356 audited molecules</span>"
    "<span class='chip'>Gives a score only when it is confident</span>"
    "<span class='chip'>Tested on 138 unseen molecules</span></div></div>",
    unsafe_allow_html=True)
if model.IS_PLACEHOLDER:
    st.warning("Placeholder model: the numbers below are not real predictions.")

single, batch, about = st.tabs(["🔬  Single compound", "📋  Screen a list", "💡  How it works"])

with single:
    st.markdown("#### Check one compound")
    st.caption("Paste a SMILES string (a text code for a molecule), or try an example.")
    ex_cols = st.columns(len(EXAMPLES))
    for col, (label, value) in zip(ex_cols, EXAMPLES.items()):
        col.button(label, on_click=set_example, args=(value,))
    smiles = st.text_input("Compound SMILES", key="smiles_box", placeholder="Paste a SMILES string")
    if st.button("Predict", type="primary"):
        if not model.is_valid_smiles(smiles):
            st.error("That is not a valid SMILES string. Please check it and try again.")
        else:
            s = smiles.strip()
            a = model.assess(s)
            left, right = st.columns([1, 1], gap="large")
            left.markdown("<div class='card'><h4>Structure</h4><p>The molecule you entered.</p></div>",
                          unsafe_allow_html=True)
            left.image(Draw.MolToImage(Chem.MolFromSmiles(s), size=(420, 340)))
            right.markdown(result_card_html(a, CUTOFF), unsafe_allow_html=True)

with batch:
    st.markdown("#### Screen a list of compounds")
    st.caption("Upload a CSV with a column named 'smiles'. Compounds in range are ranked; the rest are listed without a score.")
    st.download_button("Download a sample CSV", "smiles\nCc1nc2cc(F)c(F)cc2n1-c1ccc(C(=O)NC2CC2)s1\nCCO\nCC(=O)Oc1ccccc1C(=O)O\n",
                       "sample_compounds.csv", "text/csv")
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

with about:
    st.markdown("#### How a prediction is made")
    st.markdown(
        "<div class='steps'>"
        "<div class='step'><span class='n'>1</span><h4>Read the molecule</h4><p>The SMILES text becomes a 1,024-bit fingerprint of its small chemical pieces.</p></div>"
        "<div class='step'><span class='n'>2</span><h4>Check the range</h4><p>We find the closest molecule in the training data. Similarity must be 0.4 or higher.</p></div>"
        "<div class='step'><span class='n'>3</span><h4>Predict</h4><p>A Random Forest of 500 trees estimates the pIC50, only for compounds in range.</p></div>"
        "<div class='step'><span class='n'>4</span><h4>Rank</h4><p>In-range compounds are ranked. The others are listed with no score.</p></div>"
        "</div>", unsafe_allow_html=True)

    st.markdown("#### Why the range check matters")
    st.caption("Test on 138 BindingDB molecules the model had never seen. Higher rank agreement is better; 0 means none.")
    st.markdown(tiles_html([
        ("0.66", "rank agreement for 44 molecules similar to training (0.4 or more)", "good"),
        ("0.10", "rank agreement for 94 molecules not similar (below 0.4): almost none", "warn"),
        ("356", "audited ChEMBL molecules used for training", "good"),
    ]), unsafe_allow_html=True)

    st.markdown("#### What to keep in mind")
    st.markdown(
        "<div class='card warn'><h4>Scores are rough rankings</h4>"
        "<p>They are given only for compounds similar to known PfDHODH inhibitors. "
        "A compound marked outside the range is not necessarily inactive; the model cannot judge it. "
        "Most plant compounds we checked fall outside the range, so lab testing is the real next step.</p></div>",
        unsafe_allow_html=True)

st.markdown(
    "<div class='foot'>PharmaMind AI · Group 1 Health A · Training data: ChEMBL (CC BY-SA 3.0) · "
    "External test data: BindingDB (Gilson et al., Nucleic Acids Res.)</div>",
    unsafe_allow_html=True)
