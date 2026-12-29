"""
STEP 7 - STREAMLIT UI  ->  STEP 8 - PREDICTION
Run:  streamlit run frontend/app.py
(The FastAPI backend must be running on http://127.0.0.1:8000)
"""
import os
from datetime import datetime

import plotly.graph_objects as go
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="MediPredict AI", page_icon="🩺", layout="wide")

# ------------------------------------------------------------------ STYLING
st.markdown("""
<style>
.stApp { background: linear-gradient(160deg,#FFF9FE 0%,#EEF2FF 50%,#E6FFFA 100%); }
.hero {
  background: linear-gradient(120deg,#7C3AED,#EC4899 55%,#F59E0B);
  padding: 2rem 2.2rem; border-radius: 22px; color: #fff; margin-bottom: 1.2rem;
  box-shadow: 0 12px 30px rgba(124,58,237,.28);
}
.hero h1 { margin:0; font-size: 2.3rem; color:#fff; }
.hero p  { margin:.3rem 0 0; font-size:1.05rem; opacity:.95; color:#fff; }
.cat-title {
  padding:.45rem .9rem; border-radius:12px; color:#fff; font-weight:700;
  display:inline-block; margin:.6rem 0 .2rem;
}
.result-card {
  background:#fff; border-radius:22px; padding:1.5rem 1.8rem; margin:.5rem 0 1rem;
  border-left:10px solid var(--c); box-shadow:0 10px 28px rgba(0,0,0,.08);
  animation: pop .55s ease-out;
}
@keyframes pop { 0%{transform:scale(.94);opacity:0} 100%{transform:scale(1);opacity:1} }
.result-card h2 { margin:0; color:#1F1B3A; }
.badge { display:inline-block; padding:.2rem .75rem; border-radius:999px; color:#fff;
         font-size:.82rem; font-weight:600; margin-right:.4rem; }
.alt-card { background:#fff; border-radius:16px; padding:1rem 1.2rem;
            box-shadow:0 6px 16px rgba(0,0,0,.06); border-top:6px solid var(--c); height:100%; }
.warn { background:#FEE2E2; border:2px solid #EF4444; color:#7F1D1D; padding:.9rem 1.2rem;
        border-radius:14px; font-weight:600; margin-bottom:.8rem; }
.disclaimer { background:#FEF3C7; border-radius:12px; padding:.7rem 1rem; color:#78350F; font-size:.9rem; }
div[data-testid="stMetric"] { background:#fff; border-radius:16px; padding:.8rem 1rem;
                              box-shadow:0 4px 12px rgba(0,0,0,.06); }
.stButton>button { border-radius:12px; font-weight:600; }
</style>
""", unsafe_allow_html=True)

SEVERITY_COLOR = {"Low": "#10B981", "Moderate": "#F59E0B", "Moderate to High": "#F97316",
                  "High": "#EF4444", "High (chronic)": "#DC2626"}

CATEGORIES = {
    "🌡️ General": ("#EF4444", ["fever", "high_fever", "chills", "sweating", "fatigue", "body_ache",
                               "joint_pain", "loss_of_appetite", "weight_loss"]),
    "🧠 Head & Nerves": ("#8B5CF6", ["headache", "severe_headache", "pain_behind_eyes", "dizziness",
                                    "sensitivity_to_light", "blurred_vision"]),
    "🫁 Respiratory & Nose": ("#0EA5E9", ["cough", "dry_cough", "sore_throat", "runny_nose", "sneezing",
                                         "shortness_of_breath", "chest_pain", "loss_of_smell", "itchy_eyes"]),
    "🍽️ Digestive": ("#10B981", ["nausea", "vomiting", "diarrhea", "abdominal_pain"]),
    "🩸 Skin & Metabolic": ("#F59E0B", ["skin_rash", "increased_thirst", "frequent_urination"]),
}

PRESETS = {
    "🤒 Flu-like": ["fever", "chills", "body_ache", "fatigue", "cough"],
    "🦟 Dengue-like": ["high_fever", "pain_behind_eyes", "joint_pain", "skin_rash"],
    "🩸 Diabetes-like": ["increased_thirst", "frequent_urination", "fatigue", "blurred_vision"],
    "🤕 Migraine-like": ["severe_headache", "sensitivity_to_light", "nausea"],
}


def label(s: str) -> str:
    return s.replace("_", " ").title()


# ------------------------------------------------------------------ API CALLS
@st.cache_data(ttl=30, show_spinner=False)
def api_get(path: str):
    r = requests.get(f"{API_URL}{path}", timeout=5)
    r.raise_for_status()
    return r.json()


def api_online() -> bool:
    try:
        api_get.clear()
        api_get("/health")
        return True
    except Exception:
        return False


# ------------------------------------------------------------------ STATE
st.session_state.setdefault("history", [])
st.session_state.setdefault("result", None)


def apply_preset(symptoms):
    for cat, (_, items) in CATEGORIES.items():
        st.session_state[f"pill_{cat}"] = [s for s in items if s in symptoms]


def clear_all():
    for cat in CATEGORIES:
        st.session_state[f"pill_{cat}"] = []
    st.session_state["result"] = None


# ------------------------------------------------------------------ SIDEBAR
with st.sidebar:
    st.markdown("## 🧑‍⚕️ Patient Details")
    name = st.text_input("Name", "Guest")
    age = st.slider("Age", 1, 100, 25)
    gender = st.radio("Gender", ["Male", "Female", "Other"], horizontal=True)
    st.divider()
    online = api_online()
    if online:
        h = api_get("/health")
        st.success(f"🟢 API online · {h['model']}")
    else:
        st.error(f"🔴 API offline\n\nStart it with:\n`uvicorn backend.main:app --reload`")
    st.divider()
    st.markdown("### 🕘 Recent predictions")
    if not st.session_state["history"]:
        st.caption("Nothing yet - run your first prediction!")
    for item in reversed(st.session_state["history"][-5:]):
        st.markdown(f"**{item['emoji']} {item['disease']}** — {item['prob']:.0f}%  \n"
                    f"<small>{item['name']} · {item['time']}</small>", unsafe_allow_html=True)

# ------------------------------------------------------------------ HERO
st.markdown("""
<div class="hero">
  <h1>🩺 MediPredict AI</h1>
  <p>Select your symptoms and our machine-learning model will predict the most likely conditions in real time.</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["🩺 Diagnose", "📊 Model Insights", "🔄 How it Works"])

# ================================================================= TAB 1
with tab1:
    if not online:
        st.warning("The backend is not running. Start FastAPI first, then refresh this page.")
        st.stop()

    available = set(api_get("/symptoms")["symptoms"])

    st.markdown("#### ⚡ Quick demo (click to auto-fill)")
    cols = st.columns(len(PRESETS) + 1)
    for col, (title, syms) in zip(cols, PRESETS.items()):
        col.button(title, on_click=apply_preset, args=(syms,), use_container_width=True)
    cols[-1].button("🧹 Clear all", on_click=clear_all, use_container_width=True)

    st.markdown("#### 🧾 Choose your symptoms")
    selected = []
    for cat, (color, items) in CATEGORIES.items():
        st.markdown(f'<span class="cat-title" style="background:{color}">{cat}</span>',
                    unsafe_allow_html=True)
        chosen = st.pills(cat, [s for s in items if s in available], selection_mode="multi",
                          format_func=label, key=f"pill_{cat}", label_visibility="collapsed")
        selected += chosen or []

    c1, c2 = st.columns([3, 1])
    c1.progress(min(len(selected) / 6, 1.0),
                text=f"{len(selected)} symptom(s) selected" +
                     ("  — add a few more for better accuracy" if 0 < len(selected) < 3 else ""))
    go_btn = c2.button("🔮 Predict Disease", type="primary", use_container_width=True,
                       disabled=len(selected) == 0)

    if go_btn:
        with st.spinner("Analysing symptoms with the ML model..."):
            try:
                r = requests.post(f"{API_URL}/predict", json={"symptoms": selected}, timeout=10)
                r.raise_for_status()
                st.session_state["result"] = {"data": r.json(), "symptoms": selected}
                top = r.json()["top_prediction"]
                st.session_state["history"].append({
                    "disease": top["disease"], "emoji": top["emoji"], "prob": top["probability"],
                    "name": name, "time": datetime.now().strftime("%H:%M")})
            except Exception as e:
                st.error(f"Prediction failed: {e}")

    res = st.session_state["result"]
    if res:
        data, used = res["data"], res["symptoms"]
        top = data["top_prediction"]
        color = SEVERITY_COLOR.get(top["severity"], "#7C3AED")

        st.divider()
        if data["emergency_warning"]:
            st.markdown('<div class="warn">🚨 You selected chest pain or shortness of breath. '
                        'These can be serious — please seek medical attention immediately.</div>',
                        unsafe_allow_html=True)

        left, right = st.columns([3, 2])
        with left:
            st.markdown(f"""
            <div class="result-card" style="--c:{color}">
              <div style="font-size:3rem">{top['emoji']}</div>
              <h2>{top['disease']}</h2>
              <p style="color:#4B5563;margin:.4rem 0 .8rem">{top['description']}</p>
              <span class="badge" style="background:{color}">Severity: {top['severity']}</span>
              <span class="badge" style="background:#7C3AED">👨‍⚕️ {top['specialist']}</span>
            </div>""", unsafe_allow_html=True)
            st.markdown("**✅ Recommended precautions**")
            for p in top["precautions"]:
                st.markdown(f"- {p}")
        with right:
            gauge = go.Figure(go.Indicator(
                mode="gauge+number", value=top["probability"], number={"suffix": "%"},
                title={"text": "Model confidence"},
                gauge={"axis": {"range": [0, 100]}, "bar": {"color": color},
                       "steps": [{"range": [0, 40], "color": "#FEE2E2"},
                                 {"range": [40, 70], "color": "#FEF3C7"},
                                 {"range": [70, 100], "color": "#D1FAE5"}]}))
            gauge.update_layout(height=290, margin=dict(t=60, b=10, l=20, r=20),
                                paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(gauge, use_container_width=True)

        st.markdown("#### 🔁 Other possibilities")
        acols = st.columns(len(data["alternatives"]) or 1)
        for col, alt in zip(acols, data["alternatives"]):
            ac = SEVERITY_COLOR.get(alt["severity"], "#7C3AED")
            col.markdown(f"""<div class="alt-card" style="--c:{ac}">
                <b>{alt['emoji']} {alt['disease']}</b><br>
                <span style="color:#6B7280">{alt['probability']}% match</span><br>
                <small>{alt['description']}</small></div>""", unsafe_allow_html=True)

        probs = dict(list(data["all_probabilities"].items())[:6])
        names, vals = list(probs.keys())[::-1], list(probs.values())[::-1]
        bar = go.Figure(go.Bar(x=vals, y=names, orientation="h",
                               marker=dict(color=vals, colorscale="Plasma"),
                               text=[f"{v}%" for v in vals], textposition="outside"))
        bar.update_layout(title="Probability by disease", height=340, xaxis=dict(range=[0, 115]),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(bar, use_container_width=True)

        report = (f"MEDIPREDICT AI REPORT\n{'='*30}\nPatient: {name} | Age: {age} | Gender: {gender}\n"
                  f"Date: {datetime.now():%Y-%m-%d %H:%M}\n\nSymptoms: {', '.join(label(s) for s in used)}\n\n"
                  f"Predicted: {top['disease']} ({top['probability']}%)\nSeverity: {top['severity']}\n"
                  f"Specialist: {top['specialist']}\n\nPrecautions:\n" +
                  "\n".join(f"- {p}" for p in top["precautions"]) + f"\n\n{data['disclaimer']}\n")
        st.download_button("📥 Download report", report, file_name="prediction_report.txt")
        st.markdown(f'<div class="disclaimer">⚠️ {data["disclaimer"]}</div>', unsafe_allow_html=True)

# ================================================================= TAB 2
with tab2:
    if not online:
        st.warning("Backend offline.")
    else:
        m = api_get("/metrics")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("🏆 Best model", m["best_model"])
        k2.metric("🎯 Test accuracy", f"{m['test_accuracy']*100:.1f}%")
        k3.metric("🦠 Diseases", len(m["classes"]))
        k4.metric("📚 Training records", m["n_samples"])

        a, b = st.columns(2)
        comp = m["comparison"]
        fig = go.Figure()
        fig.add_bar(name="Accuracy", x=list(comp), y=[v["accuracy"] for v in comp.values()],
                    marker_color="#7C3AED")
        fig.add_bar(name="F1 score", x=list(comp), y=[v["f1_weighted"] for v in comp.values()],
                    marker_color="#EC4899")
        fig.update_layout(title="Model comparison", barmode="group", yaxis=dict(range=[0.7, 1]),
                          paper_bgcolor="rgba(0,0,0,0)", height=360)
        a.plotly_chart(fig, use_container_width=True)

        fi = dict(list(m["feature_importance"].items())[:10])
        fig2 = go.Figure(go.Bar(x=list(fi.values())[::-1], y=[label(k) for k in fi][::-1],
                                orientation="h", marker=dict(color=list(fi.values())[::-1],
                                                             colorscale="Sunset")))
        fig2.update_layout(title="Top 10 most important symptoms", paper_bgcolor="rgba(0,0,0,0)",
                           height=360)
        b.plotly_chart(fig2, use_container_width=True)

        fig3 = go.Figure(go.Heatmap(z=m["confusion_matrix"], x=m["classes"], y=m["classes"],
                                    colorscale="Purples", text=m["confusion_matrix"],
                                    texttemplate="%{text}"))
        fig3.update_layout(title="Confusion matrix (test set)", height=560,
                           xaxis_title="Predicted", yaxis_title="Actual",
                           paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig3, use_container_width=True)

# ================================================================= TAB 3
with tab3:
    st.markdown("### 🔄 Project pipeline (Subject 503)")
    steps = [("📂", "Dataset", "Symptom-disease records (`data/`)", "#EF4444"),
             ("🧹", "Preprocessing", "Clean, encode labels, split data", "#F97316"),
             ("🤖", "ML Model", "Random Forest, Decision Tree, Logistic Regression", "#F59E0B"),
             ("📈", "Evaluation", "Accuracy, F1, CV, confusion matrix", "#10B981"),
             ("💾", "Model Saving", "`joblib` -> `models/disease_model.joblib`", "#0EA5E9"),
             ("⚙️", "FastAPI API", "`/predict`, `/symptoms`, `/metrics`", "#6366F1"),
             ("🎨", "Streamlit UI", "This interactive app", "#8B5CF6"),
             ("🔮", "Prediction", "Disease + confidence + precautions", "#EC4899")]
    cols = st.columns(4)
    for i, (e, t, d, c) in enumerate(steps):
        cols[i % 4].markdown(
            f'<div class="alt-card" style="--c:{c};margin-bottom:1rem"><div style="font-size:2rem">{e}</div>'
            f'<b>{t}</b><br><small>{d}</small></div>', unsafe_allow_html=True)
    st.info("This project is for educational purposes only and does not replace professional medical advice.")
