"""PharmaMind accuracy check. Rebuilds the model from training_fingerprints.csv and measures it three ways.
No RDKit needed. Run from the folder that holds training_fingerprints.csv:   python validate_accuracy.py
Fixed random seeds, so the numbers are the same every time. Takes a few minutes."""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from scipy.stats import spearmanr

path = sys.argv[1] if len(sys.argv) > 1 else "training_fingerprints.csv"
df = pd.read_csv(path)
fp = [f"fp_{i}" for i in range(1024)]
tr = df[df["source"].str.startswith("ChEMBL")].reset_index(drop=True)      # the 356 training molecules
bd = df[df["source"].str.startswith("BindingDB")].reset_index(drop=True)   # 138 molecules never used for training
X, y, groups = tr[fp].values.astype(np.uint8), tr["pIC50"].values, tr["scaffold"].fillna("none").values
Xb, yb = bd[fp].values.astype(np.uint8), bd["pIC50"].values
CUTOFF = 0.4
print(f"training molecules: {len(tr)} | scaffold groups: {len(set(groups))} | external BindingDB molecules: {len(bd)}")

def forest(max_features):
    return RandomForestRegressor(n_estimators=500, max_depth=20, max_features=max_features, random_state=0, n_jobs=-1)
def fit_predict(Xa, ya, Xq, mf):
    keep = np.where(Xa.sum(0) > 0)[0]
    return forest(mf).fit(Xa[:, keep], ya).predict(Xq[:, keep])
def within(err, t): return 100 * np.mean(err <= t)

report = []
def say(s=""):
    print(s); report.append(s)

say("\n=== 1. SEEN DATA (the model scored on its own training molecules). NOT an accuracy figure, shown only to explain the '90%' ===")
p = fit_predict(X, y, X, 0.3)
say(f"  R2 {r2_score(y, p):.2f} | RMSE {mean_squared_error(y, p)**.5:.2f} | within 1.0 unit: {within(np.abs(p-y),1):.0f}%   <- memorisation: it has seen these answers")

say("\n=== 2. NEW CHEMICAL FAMILIES: scaffold-grouped 5-fold cross-validation, 5 different fold draws ===")
for label, mf in (("Deployed model (max_features 0.3)", 0.3), ("Earlier model (max_features 1.0)", 1.0)):
    R2, RM, MA, SP, W1, W05 = [], [], [], [], [], []
    for seed in range(5):
        oof = np.zeros(len(y))
        for a, b in StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(X, np.digitize(y, [5, 6, 7]), groups):
            oof[b] = fit_predict(X[a], y[a], X[b], mf)
        e = np.abs(oof - y)
        R2.append(r2_score(y, oof)); RM.append(mean_squared_error(y, oof)**.5); MA.append(mean_absolute_error(y, oof))
        SP.append(spearmanr(y, oof)[0]); W1.append(within(e, 1.0)); W05.append(within(e, 0.5))
    say(f"  {label}:")
    say(f"     R2 {np.mean(R2):.2f} (range {min(R2):.2f} to {max(R2):.2f}) | RMSE {np.mean(RM):.2f} | MAE {np.mean(MA):.2f} | Spearman {np.mean(SP):.2f}")
    say(f"     within 0.5 units: {np.mean(W05):.0f}% | within 1.0 unit (10-fold in IC50): {np.mean(W1):.0f}%")
say(f"  For comparison, always guessing the average: RMSE {y.std():.2f}, within 1.0 unit: {within(np.abs(y-y.mean()),1):.0f}%")

say("\n=== 3. EXTERNAL TEST: 138 BindingDB molecules the model never trained on ===")
t = X.astype(np.float32); q = Xb.astype(np.float32); i = q @ t.T
sim = (i / (q.sum(1)[:, None] + t.sum(1)[None, :] - i)).max(1)
for label, mf in (("Deployed model (max_features 0.3)", 0.3), ("Earlier model (max_features 1.0)", 1.0)):
    pb = fit_predict(X, y, Xb, mf); e = np.abs(pb - yb)
    say(f"  {label}:")
    for nm, mk in (("similar to training (>= 0.4, the app GIVES a score)", sim >= CUTOFF), ("unlike training (< 0.4, the app gives NO score)", sim < CUTOFF)):
        guess = np.abs(yb[mk] - y.mean())
        say(f"     {nm}: n={mk.sum()}")
        say(f"        Spearman {spearmanr(yb[mk], pb[mk])[0]:.2f} | RMSE {mean_squared_error(yb[mk], pb[mk])**.5:.2f} (guess-the-average {np.sqrt(np.mean(guess**2)):.2f}) | MAE {mean_absolute_error(yb[mk], pb[mk]):.2f}")
        say(f"        within 1.0 unit (10-fold): {within(e[mk],1):.0f}% (guess-the-average {within(guess,1):.0f}%) | within 0.5: {within(e[mk],.5):.0f}%")
say("\nRead section 2 and 3 for accuracy. Section 1 is memorisation. Send me this whole printout.")
open("validation_report.txt", "w", encoding="utf-8").write("\n".join(report))
print("Saved validation_report.txt")
