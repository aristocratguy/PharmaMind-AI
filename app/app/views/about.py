"""About page: overview, objectives, natural-product focus, acknowledgements."""
import streamlit as st

import components as ui

Q = ui.theme_q(st.session_state.get("dark", False))

st.markdown(ui.page_title("About", "About PharmaMind AI",
                          "A student project using machine learning to look for new antimalarial compounds."),
            unsafe_allow_html=True)

st.markdown(
    "<div class='pm-split'><div class='pm-card'><h3>Project overview</h3>"
    "<p>PharmaMind AI predicts how strongly a compound inhibits <i>Plasmodium falciparum</i> dihydroorotate dehydrogenase (pIC50). "
    "Group 1 (Health A) built it as a capstone project. When a compound is too different from the training data for the model to judge, it tells you instead of guessing.</p></div>"
    "<div class='pm-card mint'><h3>Research objectives</h3><ul>"
    "<li>Collect and check PfDHODH activity data from ChEMBL.</li>"
    "<li>Turn structures into Morgan fingerprints with RDKit.</li>"
    "<li>Train a regression model and test it honestly (MAE, RMSE, R&sup2;).</li>"
    "<li>Screen African medicinal-plant compounds and show how reliable each result is.</li></ul></div></div>",
    unsafe_allow_html=True)

st.markdown(ui.section_head("African natural-product focus", "Why medicinal plants",
                            "Plants have given us antimalarial medicines before. Many African plants are used traditionally against fever and malaria, "
                            "but the individual compounds in them are rarely tested against a specific parasite enzyme."), unsafe_allow_html=True)
st.markdown(
    "<div class='pm-card'><p>We gathered compounds reported from African medicinal plants, worked out their structures, and checked 29 unique compounds with RDKit. "
    "You can screen them on the <a href='/screening"+Q+"' target='_self'>Compound Screening</a> page. The results and the evidence behind them are on the "
    "<a href='/research"+Q+"' target='_self'>Research</a> page.</p></div>", unsafe_allow_html=True)

st.markdown(ui.section_head("Credits", "Acknowledgements"), unsafe_allow_html=True)
st.markdown(
    "<div class='pm-card'><p>Our training data come from <b>ChEMBL</b> (CC BY-SA 3.0) and the external test set from <b>BindingDB</b> "
    "(Gilson et al., Nucleic Acids Research, doi 10.1093/nar/gkv1072). We used <b>RDKit</b> for the chemistry, "
    "<b>scikit-learn</b> for the model, and <b>Streamlit</b> for the interface.</p>"
    "<p>We thank our course lecturers and advisers, and everyone in the team, for their contributions.</p></div>", unsafe_allow_html=True)
