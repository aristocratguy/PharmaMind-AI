"""Landing page."""
import streamlit as st

import components as ui

Q = ui.theme_q(st.session_state.get("dark", False))   # keeps dark mode when following links

st.markdown(ui.hero_html(Q), unsafe_allow_html=True)

st.markdown(ui.section_head("Project highlights", "One enzyme, one question",
                            "Which compounds from African medicinal plants might block an enzyme the malaria parasite needs, "
                            "and how much should we trust a model that says they do?"), unsafe_allow_html=True)
st.markdown(ui.feature_cards_html(), unsafe_allow_html=True)

st.markdown(ui.section_head("How it works", "From lab data to a screened compound"), unsafe_allow_html=True)
st.markdown(ui.flow_html([
    ("Experimental data", "We started with 602 PfDHODH activity records from ChEMBL (target CHEMBL3486), checked them, and kept 356 molecules with one pIC50 each."),
    ("Molecular processing", "RDKit reads each SMILES string, checks that the structure is valid, and turns it into a 1,024-bit Morgan fingerprint."),
    ("Machine learning", "A Random Forest model learns how the fingerprints relate to the measured pIC50 values."),
    ("Compound screening", "A new compound gets a score only if it resembles the training data. Otherwise the app gives no score."),
]), unsafe_allow_html=True)

st.markdown(ui.section_head("Research objective and background", "Why this enzyme, and why plants"), unsafe_allow_html=True)
st.markdown(
    "<div class='pm-split'>"
    "<div class='pm-card mint'><h3>Objective</h3>"
    "<p>We wanted to build a regression model that predicts how strongly a compound inhibits <i>Plasmodium falciparum</i> "
    "dihydroorotate dehydrogenase (PfDHODH), test it honestly, and use it to pick out plant compounds worth testing in a lab.</p>"
    "<p>The model is a screening aid. A prediction is a lead to follow up in the lab, not a result.</p></div>"
    "<div class='pm-card'><h3>Scientific background</h3>"
    "<p>Malaria is caused by <i>Plasmodium</i> parasites and still makes millions of people ill, especially in "
    "sub-Saharan Africa. Parasites keep becoming resistant to existing medicines, so we need new targets and new chemistry.</p>"
    "<p>PfDHODH is an enzyme the parasite uses to make pyrimidines. It cannot take them from its host, so blocking this enzyme is a proven way to hurt it. "
    "Many plant compounds have shown activity against whole parasites, but very few have been tested against this enzyme.</p></div></div>", unsafe_allow_html=True)

st.markdown(
    "<div class='pm-sec'><div class='pm-card gold'><h3>What a prediction does and does not tell you</h3>"
    "<p>PharmaMind AI estimates potency against one enzyme from a molecule's structure alone. A high predicted pIC50 does not prove "
    "that the compound blocks PfDHODH, kills parasites, is safe, or treats malaria. That takes lab tests and clinical trials.</p>"
    "<div class='pm-actions' style='margin-top:14px'><a class='pm-btn' href='/screening"+Q+"' target='_self'>Screen a compound</a>"
    "<a class='pm-btn' style='background:transparent;color:var(--teal)!important' href='/research"+Q+"' target='_self'>See the evidence and limits</a></div>"
    "</div></div>", unsafe_allow_html=True)
