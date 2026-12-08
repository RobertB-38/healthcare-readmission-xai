# Readmission XAI dashboard

```
pip install streamlit
streamlit run dashboard/app.py
```
Four views: Overview (scores), Explain a patient (prediction + SHAP), Explanation
trust (scorecard), Fairness (race audit). Reuses `src/readmission`.
