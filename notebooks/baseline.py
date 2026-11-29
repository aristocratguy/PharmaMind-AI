import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold, KFold
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# 1. Load the cleaned data
df = pd.read_csv("/mnt/user-data/uploads/PfDHODH_CHEMBL3486_Clean_Dataset.csv")

# 2. Columns that must NOT be features (target, its copies, IDs, text)
meta = list(df.columns[:15])
morgan = [c for c in df.columns if c.startswith("Morgan_")]
desc = [c for c in df.columns if c not in meta and c not in morgan]

# 3. Drop dead Morgan bits (all zero) and constant descriptors
morgan = [c for c in morgan if df[c].sum() > 0]
desc = [c for c in desc if df[c].nunique() > 1]
X = df[morgan + desc].copy()
X["Ipc"] = np.log1p(X["Ipc"])          # Ipc is hugely skewed -> log scale
y = df["pIC50"].values
groups = df["murcko_scaffold"].values   # molecules with same scaffold stay together
print(f"features: {X.shape[1]} ({len(morgan)} Morgan + {len(desc)} descriptors); molecules: {len(df)}")

models = {
    "RandomForest": RandomForestRegressor(n_estimators=300, random_state=0, n_jobs=-1),
    "GradientBoosting": GradientBoostingRegressor(random_state=0),
    "SVR": make_pipeline(StandardScaler(), SVR(C=3.0)),   # SVR needs scaling
}

def cv_scores(X, y, groups, splitter_name):
    # scaffold-grouped CV (honest) vs plain random CV (optimistic)
    if splitter_name == "scaffold":
        splits = list(GroupKFold(n_splits=5).split(X, y, groups))
    else:
        splits = list(KFold(n_splits=5, shuffle=True, random_state=0).split(X))
    out = {}
    for name, m in models.items():
        pred = np.zeros(len(y))
        for tr, te in splits:
            m.fit(X.iloc[tr], y[tr]); pred[te] = m.predict(X.iloc[te])
        out[name] = (mean_absolute_error(y, pred), mean_squared_error(y, pred)**0.5, r2_score(y, pred))
    return out

def show(title, res):
    print(f"\n{title}")
    for k,(mae,rmse,r2) in res.items(): print(f"  {k:17s} MAE={mae:.3f}  RMSE={rmse:.3f}  R2={r2:.3f}")

print("baseline (predict the mean) RMSE:", round(y.std(),3))
show("Random 5-fold CV (optimistic)", cv_scores(X, y, groups, "random"))
show("Scaffold-grouped 5-fold CV (honest)", cv_scores(X, y, groups, "scaffold"))

# 4. Sensitivity: drop the 9 compounds with IC50 >= 50,000 nM (possible censored values)
keep = (df["IC50_nM"] < 50000).values
print("\nrows dropped for sensitivity:", (~keep).sum())
Xk, yk, gk = X[keep].reset_index(drop=True), y[keep], groups[keep]
show("Scaffold-grouped CV WITHOUT IC50>=50000", cv_scores(Xk, yk, gk, "scaffold"))
