"""
recommender.py — Smart dietary recommendation engine
Analyses full-day meal history before giving advice
"""


def recommend(nutrition, history):
    """
    nutrition : dict with at least {'calories': float}
    history   : list of DB rows for today
                row format: [id, username, food, calories, meal_type, food_type, timestamp]

    Returns a recommendation string based on the full day context.
    """

    current_cal = nutrition.get("calories", 0)

    # ── Organise history by meal type
    meals_logged = {}
    total_day_cal = 0

    for row in history:
        meal_type = row[4] if len(row) > 4 else "unknown"
        try:
            cal = float(row[3]) if row[3] is not None else 0.0
        except (TypeError, ValueError):
            cal = 0.0
            food = row[2] if len(row) > 2 else ""
            
            if meal_type not in meals_logged:
                meals_logged[meal_type] = []
                meals_logged[meal_type].append({"food": food, "calories": cal})
                total_day_cal += cal



    total_with_current = total_day_cal + current_cal

    has_breakfast = "breakfast" in meals_logged
    has_lunch     = "lunch"     in meals_logged
    has_dinner    = "dinner"    in meals_logged

    # ── Collect nutrient totals from history
    # (extended fields if available in DB)
    prev_protein = sum(row[7] if len(row) > 7 else 0 for row in history)
    prev_carbs   = sum(row[8] if len(row) > 8 else 0 for row in history)
    prev_fat     = sum(row[9] if len(row) > 9 else 0 for row in history)

    curr_protein = nutrition.get("protein", 0)
    curr_carbs   = nutrition.get("carbs",   0)
    curr_fat     = nutrition.get("fat",     0)

    total_protein = prev_protein + curr_protein
    total_fat     = prev_fat     + curr_fat

    # ── RECOMMENDATION LOGIC ──────────────────────────────────────────

    # 1. Danger zone — over 2500 kcal for the day
    if total_with_current > 2500:
        return (
            f"🚨 You've consumed {round(total_with_current)} kcal today — well above the "
            f"2000 kcal daily limit. Skip heavy meals for the rest of the day. "
            f"Opt for light soups, salads, or fruits only."
        )

    # 2. High single meal calories
    if current_cal > 700:
        remaining = 2000 - total_with_current
        if remaining < 300:
            return (
                f"⚠️ This was a very heavy meal ({round(current_cal)} kcal). "
                f"You only have ~{max(0, round(remaining))} kcal left for the day. "
                f"Consider skipping snacks and having a very light dinner."
            )
        return (
            f"⚠️ High calorie meal detected ({round(current_cal)} kcal). "
            f"Try balancing with a lighter next meal. "
            f"You have ~{round(remaining)} kcal remaining today."
        )

    # 3. No breakfast logged — remind importance
    if not has_breakfast and not has_lunch and not has_dinner:
        return (
            "🌅 This looks like your first meal of the day. "
            "Make sure to have a balanced breakfast with protein and complex carbs "
            "to fuel your morning properly."
        )

    # 4. Lunch context — if breakfast was logged
    if has_breakfast and not has_lunch:
        breakfast_cal = sum(m["calories"] for m in meals_logged["breakfast"])
        if breakfast_cal > 600:
            return (
                f"☀️ Your breakfast was heavy ({round(breakfast_cal)} kcal). "
                f"Keep this lunch light — aim for under 400 kcal. "
                f"A dal + chapati or salad would be ideal."
            )
        return (
            f"☀️ Good balanced start to the day! "
            f"You've had {round(total_with_current)} kcal so far. "
            f"Aim to keep total lunch + dinner under {round(1800 - total_with_current)} kcal."
        )

    # 5. Dinner context — full day picture
    if has_breakfast and has_lunch and not has_dinner:
        if total_with_current > 1600:
            return (
                f"🌙 You've already consumed {round(total_with_current)} kcal today. "
                f"Keep dinner very light — under 300 kcal. "
                f"Khichdi, curd rice, or a small salad are great options."
            )
        return (
            f"🌙 You've had {round(total_with_current)} kcal today. "
            f"A balanced dinner of {round(2000 - total_with_current)} kcal is perfectly fine. "
            f"Include protein like dal, paneer, or eggs."
        )

    # 6. High fat warning
    if total_fat > 65:
        return (
            f"🥑 Your fat intake today is high ({round(total_fat)}g). "
            f"Avoid fried foods and heavy gravies for the rest of the day. "
            f"Stick to steamed, grilled, or boiled foods."
        )

    # 7. Low protein suggestion
    if total_protein < 30 and total_with_current > 600:
        return (
            f"💪 Your protein intake looks low today ({round(total_protein)}g). "
            f"Add a protein-rich food in your next meal — "
            f"dal, rajma, paneer, eggs, or curd are excellent choices."
        )

    # 8. All good
    remaining_cal = max(0, 2000 - total_with_current)
    return (
        f"✅ Great balance! You've had {round(total_with_current)} kcal today. "
        f"You have approximately {round(remaining_cal)} kcal remaining. "
        f"Keep it up and stay hydrated!"
    )