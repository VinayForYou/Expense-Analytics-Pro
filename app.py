import streamlit as st
import pandas as pd

from ml_models import predict_future_expense, spending_clusters, detect_anomalies
from database import add_expenses, delete_expense
from analysis import (
    load_expenses,
    category_expense,
    daily_expense,
    monthly_expense,
    highest_spending_category,
    avg_daily_expense,
    top_5_expensive_days,
    category_percentage,
    monthly_growth
)


# ================= PAGE CONFIG =================
st.set_page_config(page_title="Expense Analytics Dashboard", layout="wide")

# ================= SIDEBAR =================
st.sidebar.title("💼 Finance AI")
st.sidebar.markdown("Smart Expense Analytics System")

theme = st.sidebar.radio("Theme", ["Dark", "Light"])

# ================= THEME =================
if theme == "Dark":
    st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .main { background-color: #ffffff; color: black; }
    </style>
    """, unsafe_allow_html=True)

st.markdown("""
<style>

/* Page spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* Headings */
h1 {
    font-size: 2.5rem;
    font-weight: bold;
}
h2, h3 {
    margin-top: 1rem;
}

/* Metric Cards */
.stMetric {
    background: #111827;
    border-radius: 12px;
    padding: 15px;
    border: 1px solid #1f2937;
    box-shadow: 0px 4px 15px rgba(0,0,0,0.3);
}

/* Buttons */
button {
    border-radius: 10px !important;
    font-weight: bold !important;
}

/* Data tables */
.stDataFrame {
    border-radius: 10px;
    overflow: hidden;
}

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background-color: #020617;
}

/* Recommendation cards */
.card {
    background: #1e293b;
    padding: 15px;
    border-radius: 10px;
    margin-bottom: 10px;
    border-left: 5px solid #38bdf8;
}

</style>
""", unsafe_allow_html=True)


# ================= TITLE =================
st.markdown("""
# 💰 Expense Analytics Pro  
### AI-powered financial intelligence dashboard
""")
st.write("Track, Analyze, and Optimize your spending behavior")

# ================= LOAD DATA =================
df = load_expenses()

# ================= MENU =================
menu = st.sidebar.selectbox(
    "Navigation",
    ["Dashboard", "Add Expense", "View Expenses", "Analytics", "AI Insights", "Advisor"]
)

# ================= DASHBOARD =================
if menu == "Dashboard":
    st.header("📊 Overview")

    if df.empty:
        st.info("👋 Start by adding your first expense to unlock insights!")
    else:
        st.subheader("📊 Financial Overview")

        col1, col2, col3, col4 = st.columns(4)

        total_exp = df["amount"].sum()
        avg_exp = df["amount"].mean()
        max_exp = df["amount"].max()
        min_exp = df["amount"].min()

        col1.metric("💰 Total Spend", f"₹{total_exp}")
        col2.metric("📊 Avg Spend", f"₹{round(avg_exp,2)}")
        col3.metric("🔥 Highest", f"₹{max_exp}")
        col4.metric("📉 Lowest", f"₹{min_exp}")
        st.markdown("---")
        # Budget
        st.subheader("💳 Budget Tracker")
        budget = st.number_input("Enter Monthly Budget", value=10000)

        remaining = budget - total_exp
        st.write(f"Remaining Budget: ₹{remaining}")

        progress = total_exp / budget if budget > 0 else 0
        st.progress(min(progress, 1.0))

        # 🚨 Budget Alerts
        if total_exp > 0.8 * budget:
            st.warning("⚠️ You are close to your budget limit!")

        if total_exp > budget:
            st.error("🚨 Budget exceeded! Reduce spending immediately.")

        # Insight
        top_category = highest_spending_category(df)
        st.subheader("📈 Insight")
        st.info(f"You spend most on **{top_category}**")

        # Recent
        st.subheader("🧾 Recent Transactions")
        st.dataframe(df.sort_values("date", ascending=False).head(5))

        # Chart
        st.subheader("📊 Category Distribution")
        st.bar_chart(category_expense(df), use_container_width=True)

# ================= ADD EXPENSE =================
elif menu == "Add Expense":
    st.header("➕ Add New Expense")

    col1, col2 = st.columns(2)

    with col1:
        date = st.date_input("📅 Date")

    with col2:
        amount = st.number_input("💰 Amount", min_value=0.0)

    # 🔥 Dynamic category logic (PUT HERE)
    categories = df["category"].unique().tolist()

    if not categories:
        categories = ["Food", "Travel", "Shopping", "Bills", "Other"]

    categories.append("➕ Add New Category")

    category_option = st.selectbox("📂 Select Category", categories)

    if category_option == "➕ Add New Category":
        category = st.text_input("Enter new category")
    else:
        category = category_option

    description = st.text_area("📝 Description")

    if st.button("Add Expense"):
        if not category:
            st.error("Please enter/select category")
        elif amount <= 0:
            st.error("Amount must be greater than 0")
        else:
            add_expenses(str(date), category, amount, description)
            st.success("🎉 Expense Added Successfully!")
            st.balloons()

# ================= VIEW EXPENSE =================
elif menu == "View Expenses":
    st.header("📋 View Expenses")

    if df.empty:
        st.warning("No data to display.")
    else:
        st.dataframe(df,use_container_width=True)

        st.subheader("🔍 Filters")

        categories = df["category"].unique()
        selected_category = st.selectbox("Category", ["All"] + list(categories))

        start_date = st.date_input("Start Date")
        end_date = st.date_input("End Date")
        min_amount = st.number_input("Minimum Amount", value=0)

        filtered_df = df.copy()

        if selected_category != "All":
            filtered_df = filtered_df[filtered_df["category"] == selected_category]

        filtered_df = filtered_df[
            (filtered_df["date"] >= pd.to_datetime(start_date)) &
            (filtered_df["date"] <= pd.to_datetime(end_date)) &
            (filtered_df["amount"] >= min_amount)
        ]

        st.subheader("Filtered Results")
        st.dataframe(filtered_df, use_container_width=True)

        # Download
        csv = filtered_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="expense_report.csv",
            mime="text/csv"
        )

        # Delete
        st.subheader("🗑️ Delete Expense")
        expense_ids = df['id'].tolist()
        selected_id = st.selectbox("Select ID", expense_ids)

        if st.button("Delete Expense"):
            delete_expense(selected_id)
            st.success("Expense deleted successfully")

# ================= ANALYTICS =================
elif menu == "Analytics":
    st.header("📊 Advanced Analytics")

    if df.empty:
        st.info("👋 Start by adding your first expense to unlock insights!")
    else:
        tab1, tab2, tab3 = st.tabs(["📊 Charts", "📌 Insights", "📈 Growth"])

        with tab1:
            st.bar_chart(category_expense(df), use_container_width=True)
            st.line_chart(daily_expense(df), use_container_width=True)
            st.bar_chart(monthly_expense(df), use_container_width=True)
            st.markdown("### 📅 Weekly Spending")

            df["week"] = df["date"].dt.to_period("W")
            weekly = df.groupby("week")["amount"].sum()

            weekly_df = weekly.reset_index()
            weekly_df["week"] = weekly_df["week"].astype(str)

            st.line_chart(weekly_df.set_index("week"), use_container_width=True)

            st.markdown("### 🗓️ Spending by Day")

            df["day_name"] = df["date"].dt.day_name()
            daywise = df.groupby("day_name")["amount"].sum()

            st.bar_chart(daywise, use_container_width=True)

        with tab2:
            st.markdown("### 📊 Financial Overview")

            top_cat = highest_spending_category(df)
            avg_daily = avg_daily_expense(df)
            col1, col2, col3 = st.columns(3)

            col1.metric("💳 Top Category", top_cat)
            col2.metric("📅 Avg Daily", f"₹{round(avg_daily,2)}")
            col3.metric("💰 Total Spend", f"₹{df['amount'].sum()}")

            st.markdown("---")

            # PIE CHART (IMPORTANT ADD)
            st.markdown("### 🥧 Spending Distribution")

            cat_pct = category_percentage(df)
            st.pyplot(cat_pct.plot(kind='pie', autopct='%1.1f%%', figsize=(5,5)).figure)

            st.markdown("---")

            # TOP DAYS WITH BAR CHART
            st.markdown("### 🔥 Top Spending Days")

            top_days = top_5_expensive_days(df)

            st.bar_chart(top_days, use_container_width=True)

            st.dataframe(top_days, use_container_width=True)

        with tab3:
            st.markdown("### 📈 Spending Trend Analysis")

            monthly = monthly_expense(df)

            if len(monthly) < 2:
                st.info("📊 Add data across multiple months to see meaningful trends.")

            # Convert properly
            monthly_df = monthly.reset_index()
            monthly_df["month"] = monthly_df["month"].astype(str)
            monthly_df.columns = ["Month", "Amount"]

            # Show chart anyway
            st.line_chart(monthly_df.set_index("Month"), use_container_width=True)

            # Show values clearly
            st.dataframe(monthly_df, use_container_width=True)

            # Bar Chart
            st.bar_chart(monthly_df.set_index("Month"), use_container_width=True)

            # Growth Calculation
            growth = monthly.pct_change().dropna()

            if not growth.empty:
                latest_growth = growth.iloc[-1]

                if latest_growth > 0:
                    st.error(f"📈 Spending increased by {round(latest_growth*100,2)}%")
                else:
                    st.success(f"📉 Spending decreased by {round(abs(latest_growth)*100,2)}%")
            else:
                st.info("Add more data to analyze growth.")

        # Smart Insights
        highest_cat = highest_spending_category(df)
        avg_daily = avg_daily_expense(df)

        st.subheader("💡 Smart Recommendations")

        recommendations = []

        if highest_cat == "Food":
            recommendations.append("🍔 High spending on Food. Try reducing outside meals.")

        if avg_daily > 1000:
            recommendations.append("🚨 Daily spending is high. Set a daily budget limit.")

        if df["amount"].sum() > 10000:
            recommendations.append("📊 Monthly spending crossed ₹10,000. Plan savings.")

        if not recommendations:
            st.success("✅ Your spending habits look healthy!")
        else:
            for rec in recommendations:
                st.markdown(f"""
                <div class="card">
                {rec}
                </div>
                """, unsafe_allow_html=True)

# ================= AI INSIGHTS =================
elif menu == "AI Insights":
    st.header("🤖 AI Insights")

    if df.empty:
        st.info("👋 Start by adding your first expense to unlock insights!")
    else:

        # 🔮 Prediction
        st.markdown("### 🔮 Expense Forecast")

        prediction = predict_future_expense(df)

        if prediction:
            st.success(f"💡 Estimated Next Expense: ₹{prediction}")
            st.info("This prediction is based on your past spending pattern.")
        else:
            st.warning("Not enough data to generate prediction.")

        st.markdown("---")

        # 👥 Clustering
        st.markdown("### 👥 Spending Behavior")

        cluster_data = spending_clusters(df.copy())

        if cluster_data is not None:
            st.write("Your expenses are grouped into behavior types:")

            st.markdown("""
            - 🟢 Low Spending  
            - 🟡 Medium Spending  
            - 🔴 High Spending  
            """)

            st.dataframe(cluster_data, use_container_width=True)

        st.markdown("---")

        # 🚨 Anomalies
        st.markdown("### 🚨 Unusual Spending Detection")

        anomalies = detect_anomalies(df)

        if anomalies.empty:
            st.success("✅ No unusual spending detected. Your spending is consistent.")
        else:
            st.error("⚠️ Unusual high expenses detected!")
            st.dataframe(anomalies, use_container_width=True)
            st.info("These expenses are significantly higher than your normal pattern.")

    st.markdown("### 🧠 AI Summary")

    highest_cat = highest_spending_category(df)
    avg_daily = avg_daily_expense(df)

    summary = f"""
    You spend most on **{highest_cat}**.
    Your average daily expense is ₹{round(avg_daily,2)}.

    Overall, your spending pattern is {'high' if avg_daily > 1000 else 'moderate'}.
    """

    st.info(summary)

    st.markdown("---")

# ================= ADVISOR =================
elif menu == "Advisor":
    st.header("🤖 AI Financial Advisor")

    if df.empty:
        st.info("👋 Start by adding your first expense to unlock insights!")
    else:
        total = df["amount"].sum()
        avg = df["amount"].mean()
        top_cat = highest_spending_category(df)

        st.write(f"Total Spending: ₹{total}")
        st.write(f"Average Spending: ₹{round(avg,2)}")
        st.write(f"Top Category: {top_cat}")

        st.markdown("### 🧠 AI Analysis")

        insights = []

        if top_cat == "Food":
            insights.append("You are spending heavily on food. Consider reducing outside meals.")

        if avg > 1000:
            insights.append("Your daily spending is high. Try setting a strict daily limit.")

        if total > 15000:
            insights.append("Your monthly expenses are increasing. A savings plan is recommended.")

        # Behavior summary
        if avg < 500:
            insights.append("Your spending behavior looks controlled and healthy.")

        # Display like AI report
        for i, text in enumerate(insights, 1):
            st.markdown(f"""
            <div class="card">
            <b>Insight {i}:</b> {text}
            </div>
            """, unsafe_allow_html=True)
        st.markdown("### 📊 Financial Score")

        score = 100

        if avg > 1000:
            score -= 30
        if top_cat == "Food":
            score -= 20
        if total > 15000:
            score -= 30

        st.progress(score / 100)
        st.write(f"Your Financial Health Score: {score}/100")