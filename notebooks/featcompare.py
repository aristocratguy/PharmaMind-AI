import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Load data and build the same feature groups as before
df = pd.read_csv("/mnt/user-data/uploads/PfDHODH_CHEMBL3486_Clean_Dataset.csv")
meta = list(df.columns[:15])
morgan = [c for c in df.columns if c.startswith("Morgan_") and df[c].sum() > 0]
desc = [c for c in df.columns if c not in meta and not c.startswith("Morgan_") and df[c].nunique() > 1]
X_all = df[morgan + desc].copy()
X_all["Ipc"] = np.log1p(X_all["Ipc"])      # tame the skewed descriptor
y = df["pIC50"].values
groups = df["murcko_scaffold"].values

# Three feature sets to compare
sets = {"Fingerprints only": morgan, "Descriptors only": desc, "Both": morgan + desc}

def make_models():
    return {
        "RandomForest": RandomForestRegressor(n_estimators=100, random_state=0, n_jobs=-1),
        "GradientBoosting": GradientBoostingRegressor(random_state=0),
        "SVR": make_pipeline(StandardScaler(), SVR(C=3.0)),
    }

# NOTE: GroupKFold is deterministic by group size, so relabelling rarely changes folds.
# Use a shuffled-group split instead for real variation across repeats.
def shuffled_group_cv(cols, seed, k=5):
    rng = np.random.RandomState(seed)
    uniq = np.unique(groups); rng.shuffle(uniq)
    fold_of = {s: i % k for i, s in enumerate(uniq)}
    f = np.array([fold_of[s] for s in groups])
    res = {}
    for name, m in make_models().items():
        pred = np.zeros(len(y))
        for i in range(k):
            tr, te = np.where(f != i)[0], np.where(f == i)[0]
            m.fit(X_all.iloc[tr][cols], y[tr]); pred[te] = m.predict(X_all.iloc[te][cols])
        res[name] = (mean_absolute_error(y,pred), mean_squared_error(y,pred)**0.5, r2_score(y,pred))
    return res

seeds = range(3)
print("Scaffold-grouped 5-fold CV, averaged over 3 random scaffold assignments (mean ± sd)")
rows = []
for sname, cols in sets.items():
    allr = [shuffled_group_cv(cols, s) for s in seeds]
    for mname in allr[0]:
        r2 = [a[mname][2] for a in allr]; mae = [a[mname][0] for a in allr]
        rows.append((sname, mname, np.mean(mae), np.mean(r2), np.std(r2)))
out = pd.DataFrame(rows, columns=["features","model","MAE","R2","R2_sd"])
print(out.round(3).to_string(index=False))
