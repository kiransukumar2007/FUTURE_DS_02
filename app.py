import pandas as pd
import streamlit as st
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Telco Churn Dashboard", layout="centered")

@st.cache_data
def load_data() -> pd.DataFrame:
    path = Path(__file__).parent / "Cleaned_Telco_Churn_Data.xlsx"
    df = pd.read_excel(path)
    df["Churn"] = df["Churn"].astype(str)
    df["SeniorCitizen"] = df["SeniorCitizen"].astype(str)
    categorical = [
        "gender",
        "Partner",
        "Dependents",
        "PhoneService",
        "MultipleLines",
        "InternetService",
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport",
        "StreamingTV",
        "StreamingMovies",
        "Contract",
        "PaperlessBilling",
        "PaymentMethod",
        "Churn",
    ]
    for col in categorical:
        if col in df.columns:
            df[col] = df[col].astype(str)
    return df


df = load_data()

st.title("Telecom Customer Churn Dashboard")
st.markdown(
    "Use this dashboard to explore customer retention, contract performance, and churn behavior across telco segments."
)

# Metrics
churn_rate = (df["Churn"] == "Yes").mean() * 100
avg_tenure = df["tenure"].mean()
avg_monthly = df["MonthlyCharges"].mean()

col1, col2, col3, col4 = st.columns(4, gap="small")
col1.metric("Total customers", f"{len(df):,}")
col2.metric("Churn rate", f"{churn_rate:.1f}%")
col3.metric("Avg. tenure", f"{avg_tenure:.1f} months")
col4.metric("Avg. monthly charge", f"${avg_monthly:.2f}")

st.markdown("---")

with st.sidebar:
    st.header("Filters")
    selected_contract = st.multiselect(
        "Contract type",
        options=sorted(df["Contract"].dropna().unique()),
        default=sorted(df["Contract"].dropna().unique()),
    )
    selected_internet = st.multiselect(
        "Internet service",
        options=sorted(df["InternetService"].dropna().unique()),
        default=sorted(df["InternetService"].dropna().unique()),
    )
    selected_payment = st.multiselect(
        "Payment method",
        options=sorted(df["PaymentMethod"].dropna().unique()),
        default=sorted(df["PaymentMethod"].dropna().unique()),
    )
    selected_churn = st.multiselect(
        "Churn",
        options=sorted(df["Churn"].dropna().unique()),
        default=sorted(df["Churn"].dropna().unique()),
    )

filtered = df[
    (df["Contract"].isin(selected_contract))
    & (df["InternetService"].isin(selected_internet))
    & (df["PaymentMethod"].isin(selected_payment))
    & (df["Churn"].isin(selected_churn))
]

if filtered.empty:
    st.warning("No records match the filter selection. Adjust filters to view data.")
else:
    # Churn by dimension
    st.subheader("Churn distribution by segment")
    dimension = st.selectbox(
        "Segment by",
        ["Contract", "InternetService", "PaymentMethod", "gender", "SeniorCitizen"],
        index=0,
    )

    churn_by_dim = (
        filtered.groupby([dimension, "Churn"]).size().reset_index(name="count")
    )
    fig1 = px.bar(
        churn_by_dim,
        x=dimension,
        y="count",
        color="Churn",
        barmode="group",
        title=f"Customer counts by {dimension} and churn",
        labels={"count": "Customers", dimension: dimension},
    )
    fig1.update_layout(xaxis_title=dimension, yaxis_title="Customer count", margin=dict(l=40, r=20, t=45, b=35), height=380)

    # Monthly charges distribution
    fig2 = px.histogram(
        filtered,
        x="MonthlyCharges",
        color="Churn",
        barmode="overlay",
        nbins=30,
        title="Monthly Charges distribution by churn",
        labels={"MonthlyCharges": "Monthly Charges ($)"},
        opacity=0.75,
    )
    fig2.update_layout(yaxis_title="Count", margin=dict(l=40, r=20, t=45, b=35), height=320)

    # Tenure by churn and contract
    fig3 = px.box(
        filtered,
        x="Churn",
        y="tenure",
        color="Churn",
        title="Customer tenure distribution by churn",
        labels={"tenure": "Tenure (months)"},
    )
    fig3.update_layout(margin=dict(l=40, r=20, t=45, b=35), height=320)

    # Churn rate by contract
    churn_pct = (
        filtered.groupby("Contract")["Churn"]
        .apply(lambda x: (x == "Yes").mean() * 100)
        .reset_index(name="Churn Rate")
    )
    fig4 = px.bar(
        churn_pct,
        x="Contract",
        y="Churn Rate",
        title="Churn rate by contract type",
        labels={"Churn Rate": "Churn rate (%)"},
        text="Churn Rate",
    )
    fig4.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig4.update_layout(yaxis_range=[0, min(100, churn_pct["Churn Rate"].max() + 10)], margin=dict(l=40, r=20, t=45, b=35), height=380)

    left, right = st.columns(2)
    left.plotly_chart(fig1, width=640)
    right.plotly_chart(fig4, width=640)

    left.plotly_chart(fig2, width=640)
    right.plotly_chart(fig3, width=640)

    st.markdown("---")
    st.subheader("Filtered dataset summary")
    st.write(
        filtered[
            [
                "customerID",
                "gender",
                "SeniorCitizen",
                "Partner",
                "Dependents",
                "tenure",
                "Contract",
                "InternetService",
                "PaymentMethod",
                "MonthlyCharges",
                "TotalCharges",
                "Churn",
            ]
        ].head(20)
    )
    st.caption("Showing the first 20 rows of the filtered data.")
