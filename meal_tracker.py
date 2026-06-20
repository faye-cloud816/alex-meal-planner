from crewai import Agent, Task, Crew, Process
from crewai_tools import SerperDevTool
from dotenv import load_dotenv
from datetime import date
import csv
import os

load_dotenv()

search_tool = SerperDevTool()

nutrition_analyst = Agent(
    role="Nutrition Analyst & Health Advisor",
    goal="Analyze meal plans and provide nutrition estimates and healthier suggestions",
    backstory=(
        "You are a practical nutrition assistant. You estimate calories, protein, "
        "carbs, and fats based on meal descriptions. You also check if the meal plan "
        "matches dietary goals and restrictions."
    ),
    tools=[search_tool],
    verbose=True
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
        "A zero-carb cut nutrition report for Alex with calories, macros, "
        "muscle-preservation check, cholesterol check, ACL/soccer recovery check, "
        "foods to avoid, and practical improvements."
    ),
    agent=nutrition_analyst,
    output_file="alex_zero_carb_cut_report.md"
)

crew = Crew(
    agents=[nutrition_analyst],
    tasks=[nutrition_task],
    process=Process.sequential,
    verbose=True
)

inputs = {
    "friend_name": "Alex",
    "meal_plan": """
    Alex is doing a near-zero-carb cut until July 4, 2026.
    He wants to preserve/build muscle.
    He is in ACL recovery and wants to return to soccer.
    He used to play soccer 4 times per week.
    He currently does muscle-building workouts around 2 hours, 6 days per week.
    He has cholesterol concerns.
    He does not like vegetables, avocado, salmon, or seafood.
    He drinks coffee with Muscle Milk every morning.
    He uses ON protein around workouts.

    Morning:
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
    - Fried food
    """,
    "servings": 1,
    "budget": "$25-$35 per day",
    "dietary_restrictions": [
        "near-zero carb until July 4, 2026",
        "preserve muscle",
        "build muscle",
        "ACL recovery",
        "soccer recovery",
        "high cholesterol",
        "high protein",
        "low saturated fat",
        "no avocado",
        "no salmon",
        "no seafood",
        "does not like vegetables",
        "minimal vegetables",
        "uses Muscle Milk coffee every morning",
        "uses ON protein for workouts"
    ]
}

result = crew.kickoff(inputs=inputs)

print("\n--- RESULT ---")
print(result)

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
        inputs["friend_name"],
        inputs["meal_plan"],
        inputs["servings"],
        inputs["budget"],
        ", ".join(inputs["dietary_restrictions"])
    ])

print("\nSaved to meal_log.csv and alex_zero_carb_cut_report.md")