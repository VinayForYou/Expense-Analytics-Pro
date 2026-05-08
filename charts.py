import matplotlib.pyplot as plt
from analysis import load_expenses, category_expense, daily_expense, monthly_expense


# ================= CATEGORY PIE =================
def category_pie_chart():
    df = load_expenses()

    if df.empty:
        print("No data to display")
        return

    data = category_expense(df)

    plt.figure()
    data.plot(kind='pie', autopct='%1.1f%%')
    plt.title("Expense Distribution by Category")
    plt.ylabel("")
    plt.show()


# ================= CATEGORY BAR =================
def category_bar_chart():
    df = load_expenses()

    if df.empty:
        print("No data to display")
        return

    data = category_expense(df)

    plt.figure()
    data.plot(kind='bar')
    plt.title("Category-wise Expenses")
    plt.xlabel("Category")
    plt.ylabel("Amount")
    plt.show()


# ================= DAILY LINE =================
def daily_line_chart():
    df = load_expenses()

    if df.empty:
        print("No data to display")
        return

    data = daily_expense(df)

    plt.figure()
    data.plot(kind='line')
    plt.title("Daily Expense Trend")
    plt.xlabel("Date")
    plt.ylabel("Amount")
    plt.show()


# ================= MONTHLY BAR =================
def monthly_bar_chart():
    df = load_expenses()

    if df.empty:
        print("No data to display")
        return

    data = monthly_expense(df)

    plt.figure()
    data.plot(kind='bar')
    plt.title("Monthly Expenses")
    plt.xlabel("Month")
    plt.ylabel("Amount")
    plt.show()


# ================= MOVING AVERAGE =================
def rolling_avg_chart():
    df = load_expenses()

    if df.empty:
        print("No data to display")
        return

    df = df.sort_values("date")

    df["rolling_avg"] = df["amount"].rolling(window=7).mean()

    plt.figure()
    plt.plot(df["date"], df["rolling_avg"])
    plt.title("7-Day Moving Average Spending")
    plt.xlabel("Date")
    plt.ylabel("Amount")
    plt.show()