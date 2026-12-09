"""PharmaMind AI - chemistry and data helpers (RDKit + pandas). No Streamlit.

Everything here runs the real pipeline: RDKit parsing, the same Morgan fingerprint the model was
trained on (via model.featurize), real RDKit descriptors, and model.assess for the score."""
import functools
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import AllChem, Crippen, rdMolDescriptors
from rdkit.Chem.Draw import rdMolDraw2D

import model

DATA = Path(__file__).parent / "data"
MAX_SMILES_LEN = 600
MAX_BATCH = 2000
COLS = ["Rank", "Name", "SMILES", "Predicted pIC50", "IC50 equivalent (nM)", "Similarity", "Range"]


# ------------------------------------------------------------------ validation
def check_smiles(text):
    """Return (ok, message, mol). The message says what is wrong in plain words."""
    s = "" if text is None else str(text).strip()
    if not s:
        return False, "Enter a SMILES string to continue.", None
    if len(s) > MAX_SMILES_LEN:
        return False, f"That string is {len(s)} characters long. The limit is {MAX_SMILES_LEN}.", None
    if re.search(r"\s", s):
        return False, "A SMILES string cannot contain spaces. Paste one molecule only, with no name or spaces in it.", None
    mol = Chem.MolFromSmiles(s)          # RDKit prints the exact parse error to its log; we give a readable one
    if mol is None:
        hint = ""
        if s.count("(") != s.count(")"):
            hint = " The brackets ( ) are not balanced."
        elif s.count("[") != s.count("]"):
            hint = " The square brackets [ ] are not balanced."
        elif re.search(r"\d", s) and len(re.findall(r"(?<![\[=#@+\-:])\d", s)) % 2 == 1:
            hint = " A ring-closing digit appears an odd number of times, so a ring is left open."
        return False, ("RDKit could not read this as a valid molecule." + hint +
                       " Check atom symbols (for example Cl, not CL), valences and ring numbers."), None
    if mol.GetNumAtoms() == 0:
        return False, "The string parsed but contains no atoms.", None
    return True, "Valid structure.", mol


# ------------------------------------------------------------------ depiction
def depict_svg(mol, w=420, h=320):
    """Structure drawing as inline SVG (RDKit), cleaned so it can sit inside an HTML card."""
    d = rdMolDraw2D.MolDraw2DSVG(w, h)
    opts = d.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = 2
    d.DrawMolecule(mol)
    d.FinishDrawing()
    svg = d.GetDrawingText()
    svg = re.sub(r"<\?xml[^>]*\?>", "", svg)
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S)
    svg = re.sub(r"width='\d+px'\s+height='\d+px'", "", svg, count=1)
    return "".join(line.strip() for line in svg.splitlines() if line.strip())


def conformer_molblock(smiles):
    """3D coordinates for display: RDKit embeds one conformer and relaxes it with MMFF (UFF if MMFF fails).
    Returns (molblock or None, message). This is a computed low-energy shape, NOT an experimental
    structure and NOT a binding pose."""
    ok, msg, mol = check_smiles(smiles)
    if not ok:
        return None, msg
    if mol.GetNumHeavyAtoms() > 120:
        return None, "This molecule is too large for the 3D view."
    mh = Chem.AddHs(mol)
    if AllChem.EmbedMolecule(mh, randomSeed=42) != 0:
        if AllChem.EmbedMolecule(mh, randomSeed=42, useRandomCoords=True) != 0:
            return None, "RDKit could not build a 3D shape for this molecule."
    try:
        if AllChem.MMFFOptimizeMolecule(mh, maxIters=500) < 0:
            AllChem.UFFOptimizeMolecule(mh, maxIters=500)
    except Exception:
        pass
    return Chem.MolToMolBlock(mh), "ok"


def viewer_html(molblock, height=340):
    """Self-contained 3Dmol.js page (loaded from 3dmol.org) for st.components.v1.html."""
    template = """<div id="v" style="width:100%;height:__H__px;position:relative;border:1px solid #D8E2DA;border-radius:14px;background:#fff"></div>
<script src="https://3Dmol.org/build/3Dmol-min.js"></script>
<script>
const mb = __MB__;
if (window.$3Dmol) {
  const v = $3Dmol.createViewer("v", {backgroundColor: "white"});
  v.addModel(mb, "sdf");
  v.setStyle({}, {stick: {radius: 0.14, colorscheme: "Jmol"}, sphere: {scale: 0.22, colorscheme: "Jmol"}});
  v.zoomTo(); v.render();
} else {
  document.getElementById("v").innerHTML = "<p style='font:14px sans-serif;padding:16px;color:#52665F'>The 3D viewer could not load (no internet access to 3dmol.org). The 2D structure is still shown.</p>";
}
</script>"""
    return template.replace("__H__", str(height - 4)).replace("__MB__", json.dumps(molblock))


# ------------------------------------------------------------------ molecular processing
def _kept_indices():
    kb = np.asarray(model.load_model()["keep_bits"])
    return np.where(kb)[0] if kb.dtype == bool else kb.astype(int)


def descriptors(mol):
    """Real RDKit descriptors, for display. The deployed model uses fingerprints only."""
    return {
        "Molecular weight": round(rdMolDescriptors.CalcExactMolWt(mol), 2),
        "Formula": rdMolDescriptors.CalcMolFormula(mol),
        "LogP (Crippen)": round(Crippen.MolLogP(mol), 2),
        "TPSA": round(rdMolDescriptors.CalcTPSA(mol), 1),
        "H-bond donors": rdMolDescriptors.CalcNumHBD(mol),
        "H-bond acceptors": rdMolDescriptors.CalcNumHBA(mol),
        "Rotatable bonds": rdMolDescriptors.CalcNumRotatableBonds(mol),
        "Rings": rdMolDescriptors.CalcNumRings(mol),
        "Aromatic rings": rdMolDescriptors.CalcNumAromaticRings(mol),
        "Heavy atoms": mol.GetNumHeavyAtoms(),
    }


def process_molecule(smiles):
    """Run the real featurisation for one SMILES. Returns a dict the page draws as-is.
    Keys: ok, error, canonical, mol_weight, desc, on_bits, kept_bits, n_on, n_on_used, n_used, n_frag, svg, steps"""
    ok, msg, mol = check_smiles(smiles)
    if not ok:
        return {"ok": False, "error": msg, "steps": [("Read SMILES", "fail", msg)]}
    s = str(smiles).strip()
    steps = [("Read SMILES", "ok", f"{len(s)} characters read by RDKit.")]
    n_frag = len(Chem.GetMolFrags(mol))
    steps.append(("Validate structure", "warn" if n_frag > 1 else "ok",
                  f"Sanitised: {mol.GetNumAtoms()} heavy atoms, {rdMolDescriptors.CalcNumRings(mol)} rings."
                  + (f" The string has {n_frag} separate fragments (for example a salt). It is scored as entered." if n_frag > 1 else "")))
    canon = Chem.MolToSmiles(mol)
    desc = descriptors(mol)
    steps.append(("Compute descriptors", "ok", "10 RDKit descriptors for display. The deployed model does not use them as inputs."))
    x = model.featurize(s)
    on = np.where(x > 0)[0]
    kept = _kept_indices()
    used_on = np.intersect1d(on, kept)
    steps.append(("Morgan fingerprint", "ok", f"Radius 2, 1,024 bits, same settings as training. {len(on)} bits are set."))
    steps.append(("Map to model features", "ok", f"The model reads {len(kept)} of the 1,024 bits (those that vary in the training data). {len(used_on)} of this compound's set bits are among them."))
    return {"ok": True, "error": None, "canonical": canon, "mol": mol, "desc": desc, "on_bits": on.tolist(),
            "kept_bits": kept.tolist(), "n_on": int(len(on)), "n_on_used": int(len(used_on)), "n_used": int(len(kept)),
            "n_frag": n_frag, "svg": depict_svg(mol), "steps": steps}


def screen_one(name, smiles):
    """Full pipeline for one compound: processing + the model's assessment."""
    proc = process_molecule(smiles)
    if not proc["ok"]:
        return {"name": (name or "").strip(), "smiles": str(smiles).strip(), "proc": proc, "assess": None}
    a = model.assess(str(smiles).strip())
    proc["steps"].append(("Applicability check", "ok" if a["in_range"] else "warn",
                          f"Highest Tanimoto similarity to the training molecules: {a['similarity']:.2f} (a score needs {model.load_model()['cutoff']} or more)."))
    proc["steps"].append(("Predict pIC50", "ok" if a["in_range"] else "skip",
                          f"Random Forest prediction: {a['pIC50']:.2f}." if a["in_range"] else "Skipped. The compound is outside the model's range, so no score is produced."))
    return {"name": (name or "").strip(), "smiles": str(smiles).strip(), "proc": proc, "assess": a}


# ------------------------------------------------------------------ batch screening
def screen(smiles_list, names=None):
    """Split compounds into: ranked (in range), outside the range (no score), invalid.
    Same rule as before: only in-range compounds get a score and a rank."""
    rows, bad = [], []
    names = names if names is not None else [""] * len(smiles_list)
    for i, (s, nm) in enumerate(zip(smiles_list, names), start=1):
        s = "" if pd.isna(s) else str(s).strip()
        nm = "" if pd.isna(nm) else str(nm).strip()
        ok, msg, _ = check_smiles(s)
        if ok:
            a = model.assess(s)
            rows.append({"Name": nm, "SMILES": s, "Predicted pIC50": a["pIC50"],
                         "IC50 equivalent (nM)": None if a["pIC50"] is None else float(f"{10 ** (9 - a['pIC50']):.4g}"),
                         "Similarity": a["similarity"], "Range": model.INSIDE if a["in_range"] else model.OUTSIDE})
        else:
            bad.append({"Row": i, "Name": nm, "SMILES": s, "Problem": msg})
    base = ["Name", "SMILES", "Predicted pIC50", "IC50 equivalent (nM)", "Similarity", "Range"]
    df = pd.DataFrame(rows, columns=base)
    inside = df[df["Range"] == model.INSIDE].sort_values("Predicted pIC50", ascending=False).reset_index(drop=True)
    inside.insert(0, "Rank", inside.index + 1)
    outside = df[df["Range"] == model.OUTSIDE].sort_values("Similarity", ascending=False).reset_index(drop=True)
    return inside, outside, pd.DataFrame(bad, columns=["Row", "Name", "SMILES", "Problem"])


def results_csv(inside, outside):
    full = pd.concat([inside, outside], ignore_index=True).reindex(columns=COLS)
    full["Rank"] = full["Rank"].astype("Int64")
    return full.to_csv(index=False)


# ------------------------------------------------------------------ project data files
@functools.lru_cache(maxsize=1)
def training_profile():
    return json.loads((DATA / "training_profile.json").read_text())


def _plants_clean(s):
    return re.sub(r"\s*\(.*?\)", "", str(s)).strip()


@functools.lru_cache(maxsize=1)
def plant_library():
    df = pd.read_csv(DATA / "plant_compounds.csv")
    df["plants"] = df["plants"].map(_plants_clean)
    return df


@functools.lru_cache(maxsize=1)
def plant_screening():
    """The 29 verified plant compounds scored by the deployed model, computed live (never from a saved copy),
    so these numbers always match the model that is running. Sorted by similarity, highest first."""
    rows = []
    for _, r in plant_library().iterrows():
        a = model.assess(str(r["smiles"]).strip())
        rows.append({"compound": r["compound"], "similarity": a["similarity"],
                     "call": "in range" if a["in_range"] else "outside the model's range",
                     "predicted_pIC50": a["pIC50"], "plants": r["plants"]})
    return pd.DataFrame(rows).sort_values("similarity", ascending=False, kind="stable").reset_index(drop=True)


@functools.lru_cache(maxsize=1)
def plant_evidence():
    df = pd.read_csv(DATA / "plant_evidence.csv")
    return df.rename(columns={"Approx. µM (my arithmetic)": "Approx. µM (converted by the team)"})
