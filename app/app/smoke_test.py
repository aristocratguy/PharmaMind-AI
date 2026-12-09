"""Run on a machine with RDKit installed:  python app/smoke_test.py
Checks the real chemistry + model path (no Streamlit needed). Prints PASS/FAIL per check."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chem, model

TRAIN = "Cc1nc2cc(F)c(F)cc2n1-c1ccc(C(=O)NC2CC2)s1"
checks = []
def check(name, cond): checks.append(cond); print(("PASS " if cond else "FAIL ") + name)

ok, msg, _ = chem.check_smiles("CC(C"); check("unbalanced bracket rejected with a reason", (not ok) and "not balanced" in msg)
ok, msg, _ = chem.check_smiles(""); check("empty rejected", not ok)
ok, msg, _ = chem.check_smiles("C C"); check("spaces rejected", not ok)
ok, msg, _ = chem.check_smiles("CCO"); check("ethanol valid", ok)
r = chem.screen_one("train", TRAIN)
check("training molecule in range with a score", r["assess"]["in_range"] and r["assess"]["pIC50"] is not None)
check("processing returns real bits", r["proc"]["n_on"] > 0 and r["proc"]["n_used"] > 0 and r["proc"]["svg"].startswith("<svg"))
r2 = chem.screen_one("eth", "CCO"); check("ethanol outside range, no score", (not r2["assess"]["in_range"]) and r2["assess"]["pIC50"] is None)
ins, out, bad = chem.screen([TRAIN, "CCO", "CC(C", ""], ["a", "b", "c", "d"])
check("batch split 1 / 1 / 2", (len(ins), len(out), len(bad)) == (1, 1, 2))
check("only in-range rows are ranked", list(ins["Rank"]) == [1] and out.get("Rank") is None)
plants = chem.plant_library(); ins, out, bad = chem.screen(plants["smiles"].tolist(), plants["compound"].tolist())
check("29 plant compounds all parse", len(bad) == 0 and len(ins) + len(out) == 29)
print(f"plants in range: {len(ins)}, outside: {len(out)} (team's earlier run: 1 and 28)")
ps = chem.plant_screening()
check("live plant table has 29 rows and matches the batch result", len(ps) == 29 and int((ps["call"] == "in range").sum()) == len(ins))
check("plant table: scores only for in-range compounds", all((c == "in range") == (p == p) for c, p in zip(ps["call"], ps["predicted_pIC50"])))
b = model.load_model()
check("model is the Random Forest with max_features 0.3 and 500 trees", b["model"].max_features == 0.3 and b["model"].n_estimators == 500)
check("training fingerprints in the model: 356 molecules, cut-off 0.4", len(b["train_fps"]) == 356 and b["cutoff"] == 0.4)
sys.exit(0 if all(checks) else 1)
