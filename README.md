# 🩺 MediPredict AI – Disease Prediction System
**BCA-AI · Subject 503 – Applied Artificial Intelligence: Model Development and Deployment**

Pipeline: `Dataset → Preprocessing → ML Model → Evaluation → Model Saving → FastAPI API → Streamlit UI → Prediction`

## Folder structure
```
disease_prediction_system/
├── data/generate_dataset.py   # Step 1  dataset (creates disease_symptoms.csv)
├── train_model.py             # Steps 2-5 preprocessing, training, evaluation, saving
├── models/                    # disease_model.joblib + metrics.json (generated)
├── backend/main.py            # Step 6  FastAPI
├── backend/disease_info.py    # descriptions, precautions, specialists
├── frontend/app.py            # Steps 7-8 Streamlit UI + prediction
└── requirements.txt
```

## How to run (3 terminals / commands)
```bash
pip install -r requirements.txt

python data/generate_dataset.py      # 1. create dataset
python train_model.py                # 2. train, evaluate, save model

uvicorn backend.main:app --reload    # 3. start API   -> http://127.0.0.1:8000/docs

streamlit run frontend/app.py        # 4. (new terminal) start UI -> http://localhost:8501
```
Run all commands from inside the `disease_prediction_system` folder.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API + model status |
| GET | `/symptoms` | list of supported symptoms |
| GET | `/metrics` | evaluation results |
| POST | `/predict` | body: `{"symptoms": ["fever","cough"]}` → top disease, probabilities, precautions |

## Using a real dataset
Replace `data/disease_symptoms.csv` with any CSV that has 0/1 symptom columns and a `disease`
column, then run `python train_model.py` again. Nothing else needs to change.

## Disclaimer
Educational project only – not a medical diagnosis tool.
