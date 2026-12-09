"""Compound screening workspace: input, molecular processing, results dashboard.
Everything shown comes from the real pipeline (RDKit + model.py). Nothing is simulated."""
import html

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import components as ui

esc = html.escape

st.markdown(ui.page_title("Compound screening", "Screen a compound against PfDHODH",
                          "Enter a compound, check its structure, and see what the model can and cannot say about it."),
            unsafe_allow_html=True)

# ---- the model must really be there; otherwise we say so and stop (no pretend predictions)
try:
    import chem
    import model

    @st.cache_resource
    def get_model():
        return model.load_model()

    BUNDLE = get_model()
    MODEL_ERROR = None
except Exception as exc:                      # missing RDKit, missing/corrupt joblib, version mismatch
    BUNDLE, MODEL_ERROR = None, f"{type(exc).__name__}: {exc}"

if MODEL_ERROR:
    st.markdown("<div class='pm-card bad'><h4>The prediction model is not available</h4>"
                "<p>No prediction can be made, and none will be shown. The model file or a required library could not be loaded.</p>"
                f"<p><code>{esc(MODEL_ERROR)}</code></p>"
                "<p>Check that <code>pfdhodh_model.joblib</code> is next to <code>model.py</code>, that RDKit is installed, and that "
                "scikit-learn matches the version in <code>requirements.txt</code> (or rebuild the file with "
                "<code>build_final_model.py</code>).</p></div>", unsafe_allow_html=True)
    st.stop()

CUTOFF = float(BUNDLE["cutoff"])
PROFILE = chem.training_profile()
MW_RANGE = (PROFILE["MolWt_min"], PROFILE["MolWt_max"])


def model_label():
    m = BUNDLE["model"]
    trees, depth = getattr(m, "n_estimators", None), getattr(m, "max_depth", None)
    name = type(m).__name__.replace("Regressor", "").replace("RandomForest", "Random Forest").strip() or type(m).__name__
    return f"{name} ({trees} trees, max depth {depth})" if trees else name


EXAMPLES = {
    "Training-set molecule (in range)": ("Training example", "Cc1nc2cc(F)c(F)cc2n1-c1ccc(C(=O)NC2CC2)s1"),
    "Ethanol (outside range)": ("Ethanol", "CCO"),
    "Aspirin (outside range)": ("Aspirin", "CC(=O)Oc1ccccc1C(=O)O"),
}
PLANTS = chem.plant_library()
for _, r in PLANTS.iterrows():
    EXAMPLES[f"Plant compound: {r['compound']} ({r['plants']})"] = (r["compound"], r["smiles"])
PICK = "Choose an example or a plant compound"


def load_example():
    choice = st.session_state.get("picker")
    if choice in EXAMPLES:
        st.session_state["name_box"], st.session_state["smiles_box"] = EXAMPLES[choice]
        st.session_state["single"] = None


def clear_single():
    for k in ("name_box", "smiles_box"):
        st.session_state[k] = ""
    st.session_state["picker"] = PICK
    st.session_state["single"] = None


@st.cache_data(show_spinner=False)
def get_3d(smiles):
    try:
        return chem.conformer_molblock(smiles)
    except Exception as exc:
        return None, f"3D generation failed: {type(exc).__name__}"


def panel(title, sub=""):
    st.markdown(f"<div class='pm-panel-title'>{esc(title)}</div>" + (f"<p class='pm-panel-sub'>{sub}</p>" if sub else ""),
                unsafe_allow_html=True)


# ------------------------------------------------------------------ single compound
def render_processing(res):
    p = res["proc"]
    panel("Molecular processing", "The real pipeline, run on your compound: RDKit parsing, descriptors, and the Morgan fingerprint the model reads.")
    if not p["ok"]:
        st.markdown(f"<div class='pm-card bad'><h4>Structure could not be processed</h4><p>{esc(p['error'])}</p></div>", unsafe_allow_html=True)
        return
    c1, c2 = st.columns([1, 1], gap="medium")
    with c1:
        st.markdown(f"<div class='pm-card'><h4>Processing steps</h4>{ui.pipeline_html(p['steps'])}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='pm-card'><h4>SMILES representation</h4><p>Canonical form written by RDKit:</p>"
                    f"<div class='pm-mono'>{esc(p['canonical'])}</div></div>", unsafe_allow_html=True)
    with c2:
        d = p["desc"]
        rows = [(k, v) for k, v in d.items()]
        st.markdown(f"<div class='pm-card'><h4>Molecular descriptors</h4>"
                    "<p>Computed by RDKit for reference. The deployed model uses the fingerprint only.</p>"
                    f"{ui.table_html(['Property', 'Value'], rows, num_cols=(1,))}</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='pm-split'><div class='pm-chart'><h4>Morgan fingerprint (radius 2, 1,024 bits)</h4>"
        f"<p class='cap'>{p['n_on']} bits are set. {p['n_on_used']} of them are among the {p['n_used']} bits the model reads.</p>"
        f"<div style='max-width:380px;margin:0 auto'>{ui.bitgrid_svg(p['on_bits'], p['kept_bits'])}</div>"
        "<p class='cap' style='margin-top:8px'><span style='color:var(--em)'>&#9632;</span> set and used by the model &nbsp; "
        "<span style='color:var(--gd)'>&#9632;</span> set, not used &nbsp; <span style='color:var(--off)'>&#9632;</span> not set</p></div>"
        "<div class='pm-card mint'><h4>What this means</h4>"
        "<p>A Morgan fingerprint records which small circular pieces of the molecule are present. Two molecules that share many "
        "pieces have a high Tanimoto similarity. That same measure is used both to feed the model and to decide whether a "
        "compound is close enough to the training data to be scored.</p>"
        "<p>Bits that never vary in the training data carry no information for the model, so it ignores them.</p></div></div>",
        unsafe_allow_html=True)


def render_result(res):
    p, a = res["proc"], res["assess"]
    panel("Prediction results")
    if not p["ok"] or a is None:
        st.markdown("<div class='pm-card bad'><h4>No prediction</h4><p>The structure was not valid, so the model was not run.</p></div>", unsafe_allow_html=True)
        return
    name = res["name"] or "Unnamed compound"
    inr = a["in_range"]
    mw = p["desc"]["Molecular weight"]
    st.markdown(f"<p class='pm-panel-sub'><b>{esc(name)}</b></p>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1.1, 1, 1], gap="medium")
    with c1:
        view = st.radio("Structure view", ["2D", "3D"], horizontal=True, key="structview", label_visibility="collapsed")
        if view == "2D":
            st.markdown(f"<div class='pm-card'><h4>Structure (2D)</h4><div class='pm-struct'>{p['svg']}</div></div>", unsafe_allow_html=True)
        else:
            block, note = get_3d(res["smiles"])
            if block is None:
                st.markdown(f"<div class='pm-card gold'><h4>3D view unavailable</h4><p>{esc(note)}</p></div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='pm-card' style='margin-bottom:0;border-bottom-left-radius:0;border-bottom-right-radius:0'><h4>Structure (3D)</h4>"
                            "<p>Drag to rotate, scroll to zoom.</p></div>", unsafe_allow_html=True)
                components.html(chem.viewer_html(block), height=350)
                st.caption("A computed low-energy shape (RDKit, MMFF). It is not an experimental structure and not the pose the compound would take in the enzyme.")
    with c2:
        if inr:
            st.markdown(
                "<div class='pm-card mint'><span class='pm-badge in'>Scored: inside the model's range</span>"
                f"<div class='pm-big'>{a['pIC50']:.2f}<small>predicted pIC50</small></div>"
                + ui.kv_html([("IC50 equivalent", ui.ic50_text(a["pIC50"])), ("Band", ui.potency_band(a["pIC50"])), ("Model", model_label())])
                + "<p style='margin-top:12px;font-size:13px'>IC50 equivalent from pIC50 = 9 &minus; log<sub>10</sub>(IC50 in nM). "
                "Typical error is about 0.8 to 1.0 pIC50 units.</p></div>", unsafe_allow_html=True)
        else:
            st.markdown(
                "<div class='pm-card gold'><span class='pm-badge out'>No score: outside the model's range</span>"
                "<div class='pm-big gold'>No prediction</div>"
                "<p>The compound is too different from the training molecules for the model to judge it. "
                "No pIC50 or IC50 is shown because any number would be unreliable.</p>"
                + ui.kv_html([("Model", model_label())]) + "</div>", unsafe_allow_html=True)
    with c3:
        verdict = ("Close relatives exist in the training data, so the model is allowed to score this compound." if inr else
                   "No close relatives in the training data. Validation showed the model cannot rank molecules like this.")
        st.markdown(
            "<div class='pm-card'><h4>Reliability: applicability domain</h4>"
            f"<div class='pm-big' style='font-size:44px;color:{'var(--teal)' if inr else 'var(--gold-d)'}'>{a['similarity']:.2f}"
            "<small>highest Tanimoto similarity to the training set</small></div>"
            + ui.similarity_meter_html(a["similarity"], CUTOFF)
            + f"<p style='margin-top:10px'>{verdict}</p>"
            f"<p style='font-size:13px'>Method: maximum Tanimoto similarity of Morgan fingerprints to the {PROFILE['n']} training molecules. "
            f"A score needs {CUTOFF} or more. The cut-off was fixed before testing on 138 unseen BindingDB molecules.</p></div>",
            unsafe_allow_html=True)

    paras = ui.explanation_paragraphs(res["name"], a, mw=mw, mw_range=MW_RANGE, n_train=PROFILE["n"])
    st.markdown(f"<div class='pm-card {'' if inr else 'gold'}'><h4>Explanation</h4>" + "".join(f"<p>{x}</p>" for x in paras) + "</div>",
                unsafe_allow_html=True)

    g1, g2 = st.columns(2, gap="medium")
    with g1:
        if inr:
            svg = ui.hist_svg(PROFILE["hist_edges"], PROFILE["hist_counts"], marker=a["pIC50"], marker_label=f"predicted {a['pIC50']:.2f}")
            cap = (f"Where the prediction sits among the {PROFILE['n']} measured training molecules "
                   f"(measured range {PROFILE['pIC50_min']} to {PROFILE['pIC50_max']}).")
            st.markdown(ui.chart_card("Prediction against the training data", cap, svg), unsafe_allow_html=True)
        else:
            st.markdown("<div class='pm-empty'><h4>No score to plot</h4><p>The prediction chart appears only for compounds inside the model's range.</p></div>",
                        unsafe_allow_html=True)
    with g2:
        st.markdown(ui.chart_card("Size against the training range",
                                  f"Molecular weight {mw:.0f} compared with the training molecules ({MW_RANGE[0]:.0f} to {MW_RANGE[1]:.0f}).",
                                  ui.range_bar_svg(mw, MW_RANGE[0], MW_RANGE[1], "Molecular weight")), unsafe_allow_html=True)

    st.markdown("<div class='pm-sec' style='margin-top:26px'><h2 style='font-size:24px'>What kind of evidence is this?</h2></div>", unsafe_allow_html=True)
    st.markdown(ui.ladder_html(1, {1: "Shown here" if inr else "No score given"}), unsafe_allow_html=True)
    st.markdown("<p class='pm-panel-sub' style='margin-top:10px'>This application only ever provides level 1. A predicted potency does not show enzyme inhibition, "
                "antiplasmodial activity, safety, or clinical effectiveness.</p>", unsafe_allow_html=True)

    one = pd.DataFrame([{"Name": res["name"], "SMILES": res["smiles"], "Canonical SMILES": p["canonical"],
                         "Predicted pIC50": a["pIC50"],
                         "IC50 equivalent (nM)": None if not inr else float(f"{ui.ic50_nm(a['pIC50']):.4g}"),
                         "Similarity": a["similarity"], "Range": model.INSIDE if inr else model.OUTSIDE}])
    st.download_button("Download this result (CSV)", one.to_csv(index=False), "pharmamind_single_result.csv", "text/csv")


def single_view():
    panel("1. Enter a compound")
    st.selectbox("Examples", [PICK] + list(EXAMPLES), key="picker", on_change=load_example,
                 help="Fills the two boxes below. The plant compounds use the structures verified by the team.")
    name = st.text_input("Compound name (optional)", key="name_box", placeholder="For example: Palmatine", max_chars=120)
    smi = st.text_input("SMILES string", key="smiles_box", placeholder="Paste one SMILES string, then press Enter", max_chars=chem.MAX_SMILES_LEN + 50)
    ok, msg, mol = chem.check_smiles(smi)
    if smi.strip():
        if ok:
            st.success(f"Valid structure. {chem.rdMolDescriptors.CalcMolFormula(mol)}, {mol.GetNumHeavyAtoms()} heavy atoms.")
        else:
            st.error(msg)
    else:
        st.caption("The name is only a label for your results. It is not looked up anywhere.")
    b1, b2, _ = st.columns([1, 1, 3])
    run = b1.button("Run screening", type="primary", disabled=not ok, use_container_width=True)
    b2.button("Clear", on_click=clear_single, use_container_width=True)
    if run:
        with st.spinner("Processing the molecule and running the model..."):
            try:
                st.session_state["single"] = chem.screen_one(name, smi)
            except Exception as exc:
                st.session_state["single"] = None
                st.error(f"Screening failed: {type(exc).__name__}: {exc}")
    res = st.session_state.get("single")
    if res:
        render_processing(res)
        render_result(res)
    else:
        st.markdown("<div style='margin-top:26px'></div>" + "<div class='pm-empty'>" + ui.icon("flask") +
                    "<h4>No result yet</h4><p>Enter a SMILES string above and press <b>Run screening</b>. "
                    "The molecular processing and the prediction results will appear here.</p></div>", unsafe_allow_html=True)


# ------------------------------------------------------------------ batch
def render_batch(inside, outside, bad, label):
    total = len(inside) + len(outside) + len(bad)
    panel("Batch results", f"Source: {esc(label)}")
    if not bad.empty:
        st.warning(f"{len(bad)} row(s) could not be read and were skipped.")
        st.dataframe(bad, hide_index=True, use_container_width=True)
    if inside.empty and outside.empty:
        st.error("No valid compounds to screen.")
        return
    st.markdown(ui.tiles_html([(total, "compounds in the file", "good"), (len(inside), "scored and ranked (in range)", "good"),
                               (len(outside), "outside the range, no score", "warn"), (len(bad), "invalid rows skipped", "warn")]),
                unsafe_allow_html=True)
    valid = pd.concat([inside, outside], ignore_index=True)
    labels = [(r["Name"] or r["SMILES"]) for _, r in valid.iterrows()]
    g1, g2 = st.columns(2, gap="medium")
    with g1:
        if len(valid) <= 40:
            svg = ui.sim_bars_svg(list(zip(labels, valid["Similarity"])), CUTOFF)
            cap = "Each compound's highest similarity to the training molecules. Emerald bars are scored; gold bars are not."
        else:
            edges = [i / 10 for i in range(11)]
            counts = [int(((valid["Similarity"] >= lo) & (valid["Similarity"] < hi + (0.001 if hi == 1 else 0))).sum()) for lo, hi in zip(edges[:-1], edges[1:])]
            svg = ui.hist_svg(edges, counts, marker=CUTOFF, marker_label=f"cut-off {CUTOFF}", title="Similarity distribution",
                              xlabel="highest similarity to training molecules", ylabel="compounds", xticks=[i / 5 for i in range(6)], fmt="{:.1f}")
            cap = "How many compounds fall at each similarity level. Compounds to the right of the cut-off are scored."
        st.markdown(ui.chart_card("Applicability: similarity to the training data", cap, svg), unsafe_allow_html=True)
    with g2:
        if inside.empty:
            st.markdown("<div class='pm-empty'><h4>No ranked compounds</h4><p>None of these compounds is similar enough to the training data to be scored.</p></div>",
                        unsafe_allow_html=True)
        else:
            top = inside.head(15)
            rows = [((r["Name"] or r["SMILES"]), r["Predicted pIC50"]) for _, r in top.iterrows()]
            st.markdown(ui.chart_card(f"Ranked predictions (top {len(top)})", "Predicted pIC50 for compounds inside the model's range only.",
                                      ui.rank_bars_svg(rows, PROFILE["pIC50_min"], PROFILE["pIC50_max"])), unsafe_allow_html=True)
    panel(f"Ranked: inside the model's range ({len(inside)})")
    if inside.empty:
        st.info("Nothing to rank.")
    else:
        top_view = st.radio("Top compounds structure view", ["2D", "3D"], horizontal=True, key="batch_topview", label_visibility="collapsed")
        cols = st.columns(min(len(inside), 3), gap="medium")
        for col, (_, r) in zip(cols, inside.head(3).iterrows()):
            _, _, m = chem.check_smiles(r["SMILES"])
            head = f"<span class='pm-badge in'>Rank #{int(r['Rank'])}</span>"
            foot = (f"<h4 style='margin-top:10px'>{esc(r['Name'] or 'Unnamed')}</h4>"
                    f"<p>pIC50 {r['Predicted pIC50']:.2f} &middot; about {esc(ui.ic50_text(r['Predicted pIC50']))}</p>")
            with col:
                if top_view == "2D":
                    st.markdown(f"<div class='pm-card'>{head}<div class='pm-struct'>{chem.depict_svg(m, 320, 240)}</div>{foot}</div>", unsafe_allow_html=True)
                else:
                    block, note = get_3d(r["SMILES"])
                    if block is None:
                        st.markdown(f"<div class='pm-card gold'>{head}<p>3D view unavailable: {esc(note)}</p>{foot}</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div class='pm-card' style='margin-bottom:0;border-bottom-left-radius:0;border-bottom-right-radius:0'>{head}"
                                    "<p>Drag to rotate, scroll to zoom.</p></div>", unsafe_allow_html=True)
                        components.html(chem.viewer_html(block, 280), height=280)
                        st.markdown(f"<div class='pm-card' style='margin-top:0;border-top-left-radius:0;border-top-right-radius:0'>{foot}</div>", unsafe_allow_html=True)
        if top_view == "3D":
            st.caption("Computed low-energy shapes (RDKit, MMFF). They are not experimental structures and not the poses the compounds would take in the enzyme.")
        st.dataframe(inside[chem.COLS], hide_index=True, use_container_width=True,
                     column_config={"Predicted pIC50": st.column_config.ProgressColumn("Predicted pIC50", min_value=0, max_value=10, format="%.2f")})
    panel(f"Outside the model's range ({len(outside)}): no score given")
    if outside.empty:
        st.caption("Every valid compound was in range.")
    else:
        st.caption("Low similarity does not mean inactive. It means the model cannot judge these.")
        st.dataframe(outside[["Name", "SMILES", "Similarity", "Range"]], hide_index=True, use_container_width=True)
    # Inspect any one compound from the batch in 2D or 3D
    panel("Inspect a compound", "Pick any compound from this batch to see its structure.")
    options = [(f"{(r['Name'] or r['SMILES'])[:48]}  |  " + (f"pIC50 {r['Predicted pIC50']:.2f}" if pd.notna(r["Predicted pIC50"]) else "no score"))
               for _, r in valid.iterrows()]
    pick = st.selectbox("Compound", range(len(valid)), format_func=lambda i: options[i], key="batch_pick", label_visibility="collapsed")
    row = valid.iloc[pick]
    _, _, mol = chem.check_smiles(row["SMILES"])
    i1, i2 = st.columns([1.1, 1], gap="medium")
    with i1:
        bview = st.radio("Batch structure view", ["2D", "3D"], horizontal=True, key="batch_structview", label_visibility="collapsed")
        if bview == "2D":
            st.markdown(f"<div class='pm-card'><h4>Structure (2D)</h4><div class='pm-struct'>{chem.depict_svg(mol)}</div></div>", unsafe_allow_html=True)
        else:
            block, note = get_3d(row["SMILES"])
            if block is None:
                st.markdown(f"<div class='pm-card gold'><h4>3D view unavailable</h4><p>{esc(note)}</p></div>", unsafe_allow_html=True)
            else:
                st.markdown("<div class='pm-card' style='margin-bottom:0;border-bottom-left-radius:0;border-bottom-right-radius:0'><h4>Structure (3D)</h4>"
                            "<p>Drag to rotate, scroll to zoom.</p></div>", unsafe_allow_html=True)
                components.html(chem.viewer_html(block), height=350)
                st.caption("A computed low-energy shape (RDKit, MMFF). It is not an experimental structure and not the pose the compound would take in the enzyme.")
    with i2:
        if pd.notna(row["Predicted pIC50"]):
            st.markdown("<div class='pm-card mint'><span class='pm-badge in'>Scored: inside the model's range</span>"
                        f"<div class='pm-big'>{row['Predicted pIC50']:.2f}<small>predicted pIC50</small></div>"
                        + ui.kv_html([("IC50 equivalent", ui.ic50_text(row["Predicted pIC50"])), ("Similarity to training", f"{row['Similarity']:.2f}")])
                        + "</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div class='pm-card gold'><span class='pm-badge out'>No score: outside the model's range</span>"
                        "<h4 style='margin-top:10px'>No prediction</h4>"
                        f"<p>Highest similarity to the training molecules is {row['Similarity']:.2f}, below the {CUTOFF} needed for a score. "
                        "Low similarity does not mean inactive. It means the model cannot judge this compound.</p></div>", unsafe_allow_html=True)
    st.download_button("Download results (CSV)", chem.results_csv(inside, outside), "pharmamind_results.csv", "text/csv", type="primary")


def run_batch(smiles, names, label):
    if len(smiles) > chem.MAX_BATCH:
        st.error(f"That file has {len(smiles)} rows. The limit is {chem.MAX_BATCH}. Please split it.")
        return
    with st.spinner(f"Screening {len(smiles)} compounds..."):
        try:
            st.session_state["batch"] = (*chem.screen(smiles, names), label)
        except Exception as exc:
            st.session_state["batch"] = None
            st.error(f"Batch screening failed: {type(exc).__name__}: {exc}")


def batch_view():
    panel("1. Provide a list of compounds", "Upload a CSV with a column named <b>smiles</b>. A column named <b>name</b> is optional.")
    st.download_button("Download a sample CSV", "name,smiles\nTraining example,Cc1nc2cc(F)c(F)cc2n1-c1ccc(C(=O)NC2CC2)s1\nEthanol,CCO\nAspirin,CC(=O)Oc1ccccc1C(=O)O\n",
                       "sample_compounds.csv", "text/csv")
    file = st.file_uploader("Upload a CSV", type="csv")
    c1, c2, _ = st.columns([1, 1.6, 2])
    go = c1.button("Run batch screening", type="primary", disabled=file is None, use_container_width=True)
    plants = c2.button("Screen the 29 verified plant compounds", use_container_width=True,
                       help="Runs the live model on the 29 plant compounds whose structures were verified with RDKit.")
    if go and file is not None:
        try:
            data = pd.read_csv(file)
        except Exception:
            data = None
            st.error("Could not read that file. Please upload a valid CSV.")
        if data is not None:
            data.columns = [str(c).strip().lower() for c in data.columns]
            if "smiles" not in data.columns:
                st.error("The CSV needs a column named 'smiles'.")
            elif data.empty:
                st.error("The CSV has no rows.")
            else:
                names = data["name"].tolist() if "name" in data.columns else None
                run_batch(data["smiles"].tolist(), names, file.name)
    if plants:
        run_batch(PLANTS["smiles"].tolist(), PLANTS["compound"].tolist(), "29 verified plant compounds")
    res = st.session_state.get("batch")
    if res:
        render_batch(*res)
    else:
        st.markdown("<div style='margin-top:26px'></div><div class='pm-empty'>" + ui.icon("upload") +
                    "<h4>No batch results yet</h4><p>Upload a CSV and press <b>Run batch screening</b>, or screen the plant compounds. "
                    "Compounds in range are ranked. The rest are listed without a score.</p></div>", unsafe_allow_html=True)


# ------------------------------------------------------------------ page
st.session_state.setdefault("single", None)
st.session_state.setdefault("batch", None)
mode = st.radio("Mode", ["Single compound", "Batch (CSV)"], horizontal=True, label_visibility="collapsed", key="mode")
if mode == "Single compound":
    single_view()
else:
    batch_view()
