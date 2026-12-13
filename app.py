
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="Student Expense Analytics",
    page_icon="📊",
    layout="wide"
)

# ==================================
# PROFESSIONAL DESIGN
# ==================================


st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FB;
    }

    /* Sidebar background */
    [data-testid="stSidebar"] {
        background-color: #10243A;
    }

    /* Sidebar headings and normal text */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] .stCaption {
        color: white !important;
    }

    /* Information box */
    [data-testid="stSidebar"] [data-testid="stAlert"],
    [data-testid="stSidebar"] [data-testid="stAlert"] p {
        color: #10243A !important;
    }

    /* Dropdown text */
    [data-testid="stSidebar"] [data-baseweb="select"] {
        color: #10243A;
    }

    /* Input text */
    [data-testid="stSidebar"] input {
        color: #10243A !important;
    }

    /* Main dashboard title */
    .main-title {
        color: #10243A;
        font-size: 32px;
        font-weight: 750;
    }

    .subtitle {
        color: #64748B;
        font-size: 15px;
    }

    /* Summary cards */
    [data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #E2E8F0;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }

    h2, h3 {
        color: #10243A;
    }
</style>
""", unsafe_allow_html=True)


# ==================================
# LOAD DATASET
# ==================================

@st.cache_data
def load_data():
    df = pd.read_csv("student_expenses.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df

data = load_data()

# ==================================
# SIDEBAR
# ==================================

st.sidebar.title("📊 EXPENSE ANALYTICS")
st.sidebar.caption("Student Expense Monitoring System")

st.sidebar.divider()

st.sidebar.subheader("Dashboard Filters")

students = st.sidebar.multiselect(
    "Select Student",
    options=sorted(data["Student"].unique()),
    default=sorted(data["Student"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    options=sorted(data["Category"].unique()),
    default=sorted(data["Category"].unique())
)

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(data["Date"].min().date(),
           data["Date"].max().date()),
    min_value=data["Date"].min().date(),
    max_value=data["Date"].max().date()
)

st.sidebar.divider()

st.sidebar.info(
    "Use the filters to explore student spending records."
)

# ==================================
# FILTER DATA
# ==================================

if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_data = data[
        (data["Student"].isin(students)) &
        (data["Category"].isin(categories)) &
        (data["Date"].dt.date >= start_date) &
        (data["Date"].dt.date <= end_date)
    ].copy()
else:
    filtered_data = data.iloc[0:0].copy()

# ==================================
# MAIN DASHBOARD HEADER
# ==================================

st.markdown(
    '<div class="main-title">Student Monthly Expenses Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Monitor, analyze, and visualize student spending patterns.</div>',
    unsafe_allow_html=True
)

st.write("")

st.divider()

# ==================================
# SUMMARY CARDS
# ==================================

st.subheader("Expense Overview")

total_expenses = filtered_data["Amount"].sum()

average_expenses = (
    filtered_data["Amount"].mean()
    if not filtered_data.empty else 0
)

if not filtered_data.empty:
    category_totals = (
        filtered_data.groupby("Category")["Amount"].sum()
    )
    highest_category = category_totals.idxmax()
else:
    category_totals = pd.Series(dtype="float64")
    highest_category = "N/A"

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Expenses",
    f"₱{total_expenses:,.2f}"
)

col2.metric(
    "Average Expense",
    f"₱{average_expenses:,.2f}"
)

col3.metric(
    "Highest Spending Category",
    highest_category
)

st.write("")

st.caption(
    f"Showing {len(filtered_data)} expense records"
)

st.divider()

# ==================================
# CHARTS
# ==================================

if filtered_data.empty:

    st.warning(
        "No expense records found. Please adjust your filters."
    )

else:

    left, right = st.columns(2)

    # BAR CHART

    with left:

        st.subheader("Expenses by Category")

        fig, ax = plt.subplots(figsize=(7, 4))

        category_totals.plot(
            kind="bar",
            ax=ax,
            color="#2878B5",
            width=0.6
        )

        ax.set_xlabel("Expense Category")
        ax.set_ylabel("Amount (PHP)")
        ax.set_title("Category Comparison")

        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)

        plt.xticks(rotation=0)
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    # PIE CHART

    with right:

        st.subheader("Expense Distribution")

        fig, ax = plt.subplots(figsize=(7, 4))

        ax.pie(
            category_totals,
            labels=category_totals.index,
            autopct="%1.1f%%",
            startangle=90
        )

        ax.set_title("Percentage of Expenses")

        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    # LINE GRAPH

    st.divider()

    st.subheader("Daily Spending Trends")

    daily_expenses = (
        filtered_data.groupby("Date")["Amount"].sum()
    )

    fig, ax = plt.subplots(figsize=(12, 4))

    ax.plot(
        daily_expenses.index,
        daily_expenses.values,
        marker="o",
        linewidth=2,
        color="#2878B5"
    )

    ax.set_xlabel("Date")
    ax.set_ylabel("Amount (PHP)")
    ax.set_title("Daily Student Expenses")

    ax.grid(alpha=0.2)

    plt.xticks(rotation=45)
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)

    # ==================================
    # STUDENT SPENDING COMPARISON
    # ==================================

    st.divider()

    st.subheader("Student Spending Comparison")

    student_totals = (
        filtered_data.groupby("Student")["Amount"].sum()
    )

    st.bar_chart(student_totals)


# ==================================
# STUDENT EXPENSE SUMMARY REPORT
# ==================================

st.divider()

st.subheader("Student Expense Summary Report")

student_summary = (
    filtered_data.groupby("Student")
    .agg(
        Total_Expenses=("Amount", "sum"),
        Average_Expense=("Amount", "mean"),
        Number_of_Transactions=("Amount", "count")
    )
    .reset_index()
)

student_summary.columns = [
    "Student",
    "Total Expenses (PHP)",
    "Average Expense (PHP)",
    "Number of Transactions"
]

st.dataframe(
    student_summary,
    use_container_width=True,
    hide_index=True
)


# ==================================
# DATA INSIGHTS AND FINDINGS
# ==================================

st.divider()

st.subheader("Data Insights and Findings")

if filtered_data.empty:
    st.info("No data available for the selected filters.")

else:
    # Calculate spending by category and student
    category_totals = filtered_data.groupby("Category")["Amount"].sum()
    student_totals = filtered_data.groupby("Student")["Amount"].sum()

    # Identify highest and lowest values
    highest_category = category_totals.idxmax()
    highest_student = student_totals.idxmax()
    lowest_student = student_totals.idxmin()

    # Identify the most frequently recorded category
    common_category = filtered_data["Category"].value_counts().idxmax()

    # Display insights
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Highest Spending Category",
        highest_category
    )

    col2.metric(
        "Highest Spending Student",
        highest_student
    )

    col3.metric(
        "Lowest Spending Student",
        lowest_student
    )

    st.write(f"**Most Common Expense Category:** {common_category}")

    total_spending = filtered_data["Amount"].sum()

    st.write(
        f"**Total Recorded Spending:** ₱{total_spending:,.2f}"
    )



# ==================================
# DATA TABLE
# ==================================

st.divider()

st.subheader("Student Expense Records")

st.dataframe(
    filtered_data.sort_values("Date", ascending=False),
    use_container_width=True,
    hide_index=True
)

# ==================================
# DOWNLOAD REPORT
# ==================================

csv_data = filtered_data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Expense Report",
    data=csv_data,
    file_name="student_expense_report.csv",
    mime="text/csv"
)

# ==================================
# FOOTER
# ==================================

st.divider()

st.caption(
    "Student Monthly Expenses Data Visualization and Analysis System | Developed using Python"
)
