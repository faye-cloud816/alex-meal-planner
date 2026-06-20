import os
import csv
from datetime import date

import streamlit as st
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool

load_dotenv()

# Load keys from Streamlit Cloud secrets if deployed
try:
    openai_key = st.secrets.get("OPENAI_API_KEY", None)
    serper_key = st.secrets.get("SERPER_API_KEY", None)

    if openai_key:
        os.environ["OPENAI_API_KEY"] = openai_key
    if serper_key:
        os.environ["SERPER_API_KEY"] = serper_key
except Exception:
    pass

st.set_page_config(
    page_title="Alex Soccer Recovery Meal Planner",
    page_icon="⚽",
    layout="centered"
)

st.title("⚽ Alex Soccer Recovery Meal Planner")
st.caption("Carb cut • Muscle building • ACL recovery • Cholesterol-friendly")

st.markdown(
    """
    This AI meal planner is customized for Alex's carb-cut cycle, muscle-building,
    ACL recovery, soccer comeback, cholesterol concerns, and food dislikes.
    """
)

friend_name = st.text_input("Friend name", "Alex")
budget = st.text_input("Daily budget", "$25-$35 per day")
servings = st.number_input("Servings", min_value=1, max_value=10, value=1)

dietary_restrictions = st.text_area(
    "Goals / restrictions",
    """near-zero carb until July 4, 2026
preserve muscle
build muscle
ACL recovery
soccer recovery
high cholesterol
high protein
low saturated fat
no avocado
no salmon
no seafood
does not like vegetables
minimal vegetables
uses Muscle Milk coffee every morning
uses ON protein for workouts"""
)

meal_plan = st.text_area(
    "Meal plan",
    """Morning:
- Coffee with Muscle Milk
- 1 whole egg and 4 egg whites
- Turkey breast slices or chicken breast

Lunch:
- Grilled chicken breast or turkey breast
- Extra egg whites if more protein is needed
- Optional cucumber or pickles only if tolerated
- Mustard, hot sauce, vinegar, lemon, or zero-sugar seasoning
- No mayo or creamy sauce

Pre-workout:
- Water with electrolytes
- Optional black coffee if not too late

Post-workout:
- ON protein with water
- Lean chicken or turkey meal within 1-2 hours

Dinner:
- Extra-lean ground turkey, chicken breast, turkey burger patty without bun, or lean beef occasionally
- Shirataki noodles if he wants more volume
- Optional cucumber or pickles only if tolerated

Before bed:
- Casein protein with water
- Or lean turkey/chicken slices

ACL recovery add-on:
- Collagen peptides or gelatin with zero-sugar vitamin C 30-60 minutes before rehab/PT or workout

Foods to avoid:
- Rice
- Pasta
- Bread
- Oats
- Potato
- Fruit
- Sugar
- Alcohol
- Avocado
- Salmon
- Seafood
- Bacon
- Sausage
- Butter
- Heavy cream
- Fatty steak
- Too much cheese
- Fried food"""
)

if st.button("Generate Alex's Report 🚀"):
    if not os.getenv("OPENAI_API_KEY"):
        st.error("Missing OPENAI_API_KEY. Add it in Streamlit Secrets before deploying.")
        st.stop()

    with st.spinner("Analyzing Alex's plan..."):
        tools = []

        if os.getenv("SERPER_API_KEY"):
            tools.append(SerperDevTool())

        nutrition_analyst = Agent(
            role="Nutrition Analyst & Health Advisor",
            goal="Analyze meal plans and provide nutrition estimates and healthier suggestions",
            backstory=(
                "You are a practical nutrition assistant. You estimate calories, protein, "
                "carbs, and fats based on meal descriptions. You check whether the plan "
                "matches dietary goals, training needs, and restrictions."
            ),
            tools=tools,
            verbose=False
        )

        nutrition_task = Task(
            description=(
                "Analyze this meal plan for {friend_name}: {meal_plan}. "
                "Servings: {servings}. "
                "Budget: {budget}. "
                "Dietary restrictions and goals: {dietary_restrictions}. "
                "Check whether the plan fits a zero/very-low-carb cut until July 4, 2026. "
                "Check whether it supports muscle preservation/building with enough protein. "
                "Check whether it is cholesterol-friendly and low in saturated fat. "
                "Estimate calories, protein, carbs, and fats for each meal and total daily intake. "
                "Flag foods that may hurt cholesterol, especially high saturated fat foods. "
                "Suggest improvements without avocado, salmon, seafood, and with minimal vegetables. "
                "Check whether the plan supports ACL recovery, soccer return, and muscle preservation. "
                "Warn if zero-carb intake may reduce workout performance or recovery during 2-hour workouts. "
                "Mention that this is not medical advice and Alex should check with a doctor "
                "or registered dietitian if he has high cholesterol, takes cholesterol medication, "
                "has kidney disease, diabetes, or any medical condition."
            ),
            expected_output=(
                "A clean, friend-friendly nutrition report with calories, macros, "
                "muscle-preservation check, cholesterol check, ACL/soccer recovery check, "
                "foods to avoid, and practical improvements."
            ),
            agent=nutrition_analyst
        )

        crew = Crew(
            agents=[nutrition_analyst],
            tasks=[nutrition_task],
            process=Process.sequential,
            verbose=False
        )

        inputs = {
            "friend_name": friend_name,
            "meal_plan": meal_plan,
            "servings": servings,
            "budget": budget,
            "dietary_restrictions": dietary_restrictions.splitlines()
        }

        result = crew.kickoff(inputs=inputs)
        report_text = str(result)

        st.success("Report generated!")
        st.markdown("## Alex's Meal Plan Report")
        st.markdown(report_text)

        st.download_button(
            label="Download Report",
            data=report_text,
            file_name="alex_meal_plan_report.md",
            mime="text/markdown"
        )

        file_exists = os.path.exists("meal_log.csv")

        with open("meal_log.csv", "a", newline="") as file:
            writer = csv.writer(file)

            if not file_exists:
                writer.writerow([
                    "date",
                    "friend_name",
                    "meal_plan",
                    "servings",
                    "budget",
                    "dietary_restrictions"
                ])

            writer.writerow([
                date.today(),
                friend_name,
                meal_plan,
                servings,
                budget,
                dietary_restrictions
            ])
