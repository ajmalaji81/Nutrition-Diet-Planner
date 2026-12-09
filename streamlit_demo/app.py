import pandas as pd
import streamlit as st

from planner import ACTIVITY, GOALS, calculate

st.set_page_config(page_title="Nutrition Diet Planner", page_icon="🥗")
st.title("🥗 Nutrition Diet Planner")

with st.form("profile"):
    sex = st.selectbox("Sex", ["Male", "Female"])
    age = st.number_input("Age", 10, 100, 30)
    height = st.number_input("Height (cm)", 100, 250, 170)
    weight = st.number_input("Weight (kg)", 30, 300, 70)
    activity = st.selectbox("Activity level", list(ACTIVITY), index=2)
    goal = st.selectbox("Goal", list(GOALS), index=1)
    submitted = st.form_submit_button("Calculate")

if submitted:
    r = calculate(sex, age, height, weight, activity, goal)
    st.metric("Daily calories", f"{r['calories']} kcal")
    c1, c2, c3 = st.columns(3)
    c1.metric("Protein", f"{r['protein']} g")
    c2.metric("Carbs", f"{r['carbs']} g")
    c3.metric("Fat", f"{r['fat']} g")
    st.caption(f"BMR {r['bmr']} kcal · TDEE {r['tdee']} kcal")
    st.bar_chart(
        pd.DataFrame(
            {"grams": [r["protein"], r["carbs"], r["fat"]]},
            index=["Protein", "Carbs", "Fat"],
        )
    )

st.caption("Estimates only, not medical advice.")
