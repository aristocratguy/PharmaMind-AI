# PharmaMind AI

Predicts how strongly a compound inhibits *Plasmodium falciparum* DHODH (ChEMBL target CHEMBL3486), to help screen compounds from African medicinal plants. Group 1 Health A capstone.

The model gives a score (predicted pIC50, higher = stronger) only when a compound is similar to the molecules it was trained on. Otherwise it reports "outside the model's range" and gives no score.

## Results
- Training data: 356 audited ChEMBL molecules (from 602 raw records).
- Model: Random Forest (500 trees, max depth 20) on 1,024-bit Morgan fingerprints (radius 2).
- Scaffold-grouped cross-validation: R2 about 0.31, RMSE 0.836 (guessing the mean: 0.995).
- External test on 138 unseen BindingDB molecules: similarity 0.4 or more (n = 44) Spearman 0.66; below 0.4 (n = 94) Spearman 0.10.
- Plants: 28 of 29 verified plant compounds are outside the model's range.

## Files
| File | Purpose |
| --- | --- |
| `build_final_model.py` | Builds `pfdhodh_model.joblib` from the 356 ChEMBL molecules (`--with-bindingdb` builds the optional 494 model) |
| `predict_pfdhodh.py` | Scores SMILES from the command line or code |
| `training_fingerprints.csv` | Training fingerprints |
| `app/` | Streamlit app (`app.py`, `model.py`) |
| `plant_evidence_table.csv` | Published whole-parasite results for the plant compounds, with sources |

## Run
```
pip install rdkit scikit-learn pandas joblib streamlit
python build_final_model.py      # rebuild if the saved model will not load (scikit-learn version)
python predict_pfdhodh.py "SMILES_HERE"
streamlit run app/app.py
```

## Limits
- Scores are reliable only for in-range compounds (similarity 0.4 or more).
- Low similarity does not mean inactive; it means the model cannot judge.
- Plant evidence values are whole-parasite results, not PfDHODH enzyme results.

## Data credits
- ChEMBL (training data), licence CC BY-SA 3.0. Attribution required; derived data should be shared under the same licence.
- BindingDB (external test set). Cite: Gilson et al., Nucleic Acids Research, doi 10.1093/nar/gkv1072.
