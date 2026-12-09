"""Research and methodology. Figures here are the project's own recorded results; nothing is estimated on this page."""
import streamlit as st

import chem
import components as ui

PROFILE = chem.training_profile()

st.markdown(ui.page_title("Research and methodology", "The science behind PharmaMind AI",
                          "What the target is, where the data came from, how the model was built and tested, and where it falls short."),
            unsafe_allow_html=True)

# 1 ------------------------------------------------------------------------------------------------
st.markdown(ui.section_head("1 · Malaria and the target", "Why PfDHODH"), unsafe_allow_html=True)
st.markdown(
    "<div class='pm-split'><div class='pm-card'><h3>Malaria and its relevance</h3>"
    "<p>Malaria is a disease caused by <i>Plasmodium</i> parasites spread by <i>Anopheles</i> mosquitoes. "
    "<i>Plasmodium falciparum</i> causes the most severe form and the greatest burden, which falls heavily on sub-Saharan Africa.</p>"
    "<p>Parasites have repeatedly developed resistance to antimalarial medicines, so the pipeline needs new targets and new chemical starting points.</p></div>"
    "<div class='pm-card'><h3>PfDHODH: function and rationale</h3>"
    "<p>Dihydroorotate dehydrogenase (DHODH) catalyses a step in the de novo synthesis of pyrimidines, which the parasite needs for DNA and RNA. "
    "Unlike human cells, <i>P. falciparum</i> cannot salvage pyrimidines from its host and depends on this pathway.</p>"
    "<p>The parasite enzyme (PfDHODH) differs enough from the human enzyme that selective inhibitors have been developed, and "
    "inhibitors of this enzyme have progressed to clinical testing. That makes it a credible target for computational screening.</p></div></div>",
    unsafe_allow_html=True)

# 2 ------------------------------------------------------------------------------------------------
st.markdown(ui.section_head("2 · Data", "Experimental data from ChEMBL",
                            "Training data are measured IC50 values for <i>P. falciparum</i> DHODH, target CHEMBL3486, converted to "
                            "pIC50 = 9 &minus; log<sub>10</sub>(IC50 in nM) for positive IC50 values only."), unsafe_allow_html=True)
a, b = st.columns([1.2, 1], gap="medium")
with a:
    st.markdown(ui.chart_card("From raw records to training molecules",
                              "Records with only a lower limit (&gt;) were removed because they are not true measurements. Repeats of the same molecule were merged.",
                              ui.funnel_svg([("raw ChEMBL activity records", 602),
                                             ("after removing 189 records reported only as '>' a value", 413),
                                             ("after removing 19 records flagged 'outside typical range'", 394),
                                             ("unique molecules, one pIC50 each (training set)", 356)])), unsafe_allow_html=True)
with b:
    st.markdown(ui.chart_card("Potency range of the training molecules",
                              f"Measured pIC50 from {PROFILE['pIC50_min']} to {PROFILE['pIC50_max']} (median {PROFILE['pIC50_median']}). The model cannot be expected to predict outside what it has seen.",
                              ui.hist_svg(PROFILE["hist_edges"], PROFILE["hist_counts"])), unsafe_allow_html=True)
st.markdown("<p class='pm-panel-sub' style='margin-top:10px'>ChEMBL is released under CC BY-SA 3.0. A second source, BindingDB, was kept entirely separate and used only as an external test set.</p>", unsafe_allow_html=True)

# 3 ------------------------------------------------------------------------------------------------
st.markdown(ui.section_head("3 · Processing and model", "From structure to prediction"), unsafe_allow_html=True)
st.markdown(ui.flow_html([
    ("SMILES", "Each compound is a text string describing its atoms and bonds."),
    ("RDKit check", "RDKit parses and sanitises the structure. Strings it cannot read are rejected with a reason."),
    ("Morgan fingerprint", "Circular substructures of radius 2 are hashed into 1,024 bits. 730 bits vary in the training data and are used."),
    ("Random Forest", "500 trees (maximum depth 20) trained on 356 molecules predict pIC50 as the average of the trees."),
]), unsafe_allow_html=True)
st.markdown(
    "<div class='pm-split' style='margin-top:18px'><div class='pm-card'><h4>Why fingerprints only</h4>"
    "<p>173 RDKit descriptors were also calculated for the dataset, but the deployed model uses fingerprints alone. "
    "Support vector regression and kernel ridge with a Tanimoto kernel, Extra Trees and nearest-neighbour models were compared by scaffold-grouped cross-validation. "
    "A Random Forest that looks at 30% of the fingerprint bits at each split scored best, and it is the deployed model.</p></div>"
    "<div class='pm-card'><h4>Why the evaluation is strict</h4>"
    "<p>Molecules from the same chemical family look alike, so a random train/test split flatters the model "
    "(R&sup2; about 0.6). The headline figures below instead hold out whole scaffold groups, which is closer to screening new chemistry.</p></div></div>",
    unsafe_allow_html=True)

# 4 ------------------------------------------------------------------------------------------------
st.markdown(ui.section_head("4 · Evaluation", "How well does it work?",
                            "Three standard metrics, each in plain words. All were measured on molecules the model had not been trained on."), unsafe_allow_html=True)
st.markdown(
    "<div class='pm-grid c3'>"
    "<div class='pm-card'><h4>MAE</h4><p>Mean absolute error: the average size of the miss, in pIC50 units. Lower is better.</p></div>"
    "<div class='pm-card'><h4>RMSE</h4><p>Root mean squared error: like MAE but punishes large misses more. Lower is better. Compare it with the error of always guessing the average.</p></div>"
    "<div class='pm-card'><h4>R&sup2;</h4><p>The share of the variation in measured pIC50 that the model explains. 1 is perfect, 0 is no better than the average.</p></div></div>",
    unsafe_allow_html=True)
st.markdown(ui.tiles_html([("0.2 to 0.35", "R² (scaffold-grouped cross-validation; depends on the folds)", "warn"),
                           ("0.81 to 0.89", "RMSE, against 0.995 for guessing the mean", "good"),
                           ("0.66 to 0.73", "MAE (scaffold-grouped cross-validation)", "good"),
                           ("0.27", "rank agreement outside the range (Spearman, weak)", "warn")]).replace("<div class='pm-tiles'>", "<div class='pm-tiles' style='margin-top:16px'>"),
            unsafe_allow_html=True)
c1, c2 = st.columns(2, gap="medium")
with c1:
    st.markdown(ui.chart_card("Error: model against guessing the average",
                              "Scaffold-grouped cross-validation, RMSE in pIC50 units. Lower is better.",
                              ui.compare_bars_svg([("Always guess the mean", 0.995, "base"), ("Random Forest (cautious run)", 0.89, "good")], 1.3, "{:.3f}", 190,
                                                  "RMSE comparison")), unsafe_allow_html=True)
with c2:
    st.markdown(ui.chart_card("External test: rank agreement (Spearman)",
                              "138 BindingDB molecules the model never saw. 1 means the predicted order matches the measured order; 0 means no relation.",
                              ui.compare_bars_svg([("Similarity 0.4 or more (n = 44)", 0.73, "good"), ("Similarity below 0.4 (n = 94)", 0.27, "warn")], 1.0, "{:.2f}", 220,
                                                  "External rank agreement")), unsafe_allow_html=True)
st.markdown("<div class='pm-card mint' style='margin-top:16px'><h4>Applicability domain: the reliability method</h4>"
            "<p>For every new compound the app computes the highest Tanimoto similarity between its fingerprint and those of the 356 training molecules. "
            "At 0.4 or above it gives a score. Below 0.4 it gives none. The cut-off was fixed before the external test, and the test then showed why it matters: "
            "rank agreement 0.73 above it and 0.27 below it. On the in-range external molecules the RMSE was 1.00; below the cut-off it was 1.41, no better than the 1.44 of always guessing the average. "
            "No confidence percentage is shown, because none was validated.</p></div>", unsafe_allow_html=True)

# 5 ------------------------------------------------------------------------------------------------
st.markdown(ui.section_head("5 · Evidence", "Predictions and experiments are different things",
                            "Keeping the two apart is the most important rule of this project."), unsafe_allow_html=True)
ps = chem.plant_screening()
n_out = int((ps["call"] != "in range").sum())
st.markdown(ui.ladder_html(1, {1: "This app", 2: "None found for these plants", 3: "Some published", 4: "None"}), unsafe_allow_html=True)
e1, e2 = st.columns(2, gap="medium")
with e1:
    st.markdown("<div class='pm-card mint' style='margin-top:16px'><h3>Computational prediction</h3>"
                f"<p>Of {len(ps)} plant compounds with verified structures, <b>{n_out}</b> fall outside the model's range, so the model gives them no score. "
                "One (amentoflavone) sits exactly on the cut-off.</p>"
                "<p>The training data contain no close relatives of most plant natural products. That is a limit of the data, not evidence that these compounds are inactive.</p></div>",
                unsafe_allow_html=True)
with e2:
    st.markdown("<div class='pm-card gold' style='margin-top:16px'><h3>Experimental evidence</h3>"
                "<p>The team searched the literature for each compound. Where results exist they are <b>whole-parasite</b> growth assays in cell culture "
                "or animals, which can reflect many mechanisms. No PfDHODH enzyme measurement was found for any of the 29 compounds.</p>"
                "<p>Plumbagin, for example, is reported to act on dihydroorotase, a different enzyme.</p></div>", unsafe_allow_html=True)
st.markdown(ui.chart_card("Plant compounds: similarity to the training data",
                          "Computed with the deployed model on the verified structures. Only compounds at or above the cut-off line receive a score.",
                          ui.sim_bars_svg(list(zip(ps["compound"], ps["similarity"])), 0.4)), unsafe_allow_html=True)
with st.expander("Published whole-parasite results compiled by the team (not enzyme data)"):
    st.caption("Values are as published and were gathered by the team from the cited papers; check each against its source before reuse. "
               "Empty cells mean no value was found. These are not PfDHODH measurements.")
    ev = chem.plant_evidence()
    show = [c for c in ev.columns if c != "PfDHODH enzyme data found?"]
    st.dataframe(ev[show], hide_index=True, use_container_width=True)

# 6 ------------------------------------------------------------------------------------------------
st.markdown(ui.section_head("6 · Limitations", "What this work cannot tell you"), unsafe_allow_html=True)
st.markdown(
    "<div class='pm-card gold'><ul>"
    "<li><b>Small training set.</b> 356 molecules from one target; explained variance on new chemical families is modest (R&sup2; about 0.2 to 0.35: 0.21 in one environment and 0.34 in another, using the same data and code, because the score depends on how the folds fall).</li>"
    "<li><b>Narrow range.</b> Most natural products, including 28 of 29 plant compounds checked, are too different from the training data to be scored.</li>"
    "<li><b>Potency only.</b> The model says nothing about selectivity over the human enzyme, absorption, toxicity or safety.</li>"
    "<li><b>Mixed assays.</b> Training values come from different laboratories and assay conditions, which adds noise the model cannot remove.</li>"
    "<li><b>Not validated for plants.</b> No experimentally measured plant-compound PfDHODH data were available to test the model on that chemistry.</li>"
    "<li><b>Prediction is not proof.</b> Any score is a hypothesis that needs enzyme assays, then cell assays, before it means anything for malaria treatment.</li></ul></div>",
    unsafe_allow_html=True)
