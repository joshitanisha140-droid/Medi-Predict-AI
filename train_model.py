"""
STEPS 2-5: PREPROCESSING -> ML MODEL -> EVALUATION -> MODEL SAVING
Run:  python train_model.py
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "disease_symptoms.csv"
MODELS = ROOT / "models"
MODELS.mkdir(exist_ok=True)

# ---------------------------------------------------------------- 1. LOAD
if not DATA.exists():
    from data.generate_dataset import generate
    generate().to_csv(DATA, index=False)
df = pd.read_csv(DATA)
print(f"[1] Dataset loaded: {df.shape}")

# ---------------------------------------------------------- 2. PREPROCESS
before = len(df)
df = df.dropna()                                  # remove missing values
symptom_cols = [c for c in df.columns if c != "disease"]
df[symptom_cols] = df[symptom_cols].astype(int)   # ensure binary ints
df["disease"] = df["disease"].str.strip()

encoder = LabelEncoder()
y = encoder.fit_transform(df["disease"])
X = df[symptom_cols].values
print(f"[2] Preprocessed: {before}->{len(df)} rows, {len(symptom_cols)} symptoms, "
      f"{len(encoder.classes_)} diseases")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# ------------------------------------------------------------ 3. TRAINING
candidates = {
    "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
    "Decision Tree": DecisionTreeClassifier(max_depth=12, random_state=42),
    "Logistic Regression": LogisticRegression(max_iter=1000),
}
results, fitted = {}, {}
for name, model in candidates.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    cv = cross_val_score(model, X_train, y_train, cv=5)
    results[name] = {
        "accuracy": round(accuracy_score(y_test, pred), 4),
        "f1_weighted": round(f1_score(y_test, pred, average="weighted"), 4),
        "cv_mean": round(float(cv.mean()), 4),
    }
    fitted[name] = model
    print(f"[3] {name:<20} acc={results[name]['accuracy']}  "
          f"f1={results[name]['f1_weighted']}  cv={results[name]['cv_mean']}")

# ---------------------------------------------------------- 4. EVALUATION
best_name = max(results, key=lambda k: results[k]["cv_mean"])
best = fitted[best_name]
pred = best.predict(X_test)
report = classification_report(y_test, pred, target_names=encoder.classes_, output_dict=True)
cm = confusion_matrix(y_test, pred)
print(f"\n[4] Best model: {best_name}")
print(classification_report(y_test, pred, target_names=encoder.classes_))

# Feature importance always comes from the Random Forest (explainability)
importances = dict(sorted(
    zip(symptom_cols, fitted["Random Forest"].feature_importances_.round(4).tolist()),
    key=lambda kv: kv[1], reverse=True))

# ------------------------------------------------------------ 5. SAVING
joblib.dump({"model": best, "encoder": encoder, "symptoms": symptom_cols,
             "model_name": best_name}, MODELS / "disease_model.joblib")
metrics = {
    "best_model": best_name,
    "comparison": results,
    "test_accuracy": results[best_name]["accuracy"],
    "classes": encoder.classes_.tolist(),
    "confusion_matrix": cm.tolist(),
    "per_class": {k: {m: round(v[m], 4) for m in ("precision", "recall", "f1-score")}
                  for k, v in report.items() if k in encoder.classes_},
    "feature_importance": importances,
    "n_samples": int(len(df)),
}
(MODELS / "metrics.json").write_text(json.dumps(metrics, indent=2))
print(f"[5] Saved model -> {MODELS/'disease_model.joblib'}")
print(f"    Saved metrics -> {MODELS/'metrics.json'}")
