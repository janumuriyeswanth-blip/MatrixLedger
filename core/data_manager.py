"""Data management layer for Financial Data Analysis Using Linear Algebra.

Maintains normalized income and expense ledgers in Streamlit session state,
supports CSV import/export, and produces monthly aggregated matrices for the
NumPy linear algebra engine.
"""

from __future__ import annotations

from pathlib import Path
from typing import Tuple
import numpy as np
import pandas as pd
import streamlit as st

MONTH_ORDER = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
MONTH_TO_NUM = {m: i + 1 for i, m in enumerate(MONTH_ORDER)}

INCOME_CATEGORIES = ["Salary", "Freelance", "Other Income"]
EXPENSE_CATEGORIES = [
    "Food",
    "Education",
    "Travel",
    "Shopping",
    "Healthcare",
    "Other",
]

SAMPLE_CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_finances.csv"

WIDE_EXPENSE_MAP = {
    "food": "Food",
    "education": "Education",
    "travel": "Travel",
    "shopping": "Shopping",
    "healthcare": "Healthcare",
    "other_expense": "Other",
}

WIDE_INCOME_MAP = {
    "income_salary": "Salary",
    "income_freelance": "Freelance",
    "income_other": "Other Income",
}


def load_sample_wide_df() -> pd.DataFrame:
    """Load the 12-month sample dataset from CSV."""
    if SAMPLE_CSV_PATH.exists():
        return pd.read_csv(SAMPLE_CSV_PATH)
    # Fallback in-memory dataset if file is unavailable
    rows = [
        ("Jan", 1, 5200, 850, 200, 720, 450, 260, 380, 140, 210),
        ("Feb", 2, 5200, 600, 150, 680, 450, 190, 290, 180, 195),
        ("Mar", 3, 5400, 1100, 250, 760, 520, 340, 420, 160, 240),
        ("Apr", 4, 5400, 750, 300, 740, 480, 410, 360, 220, 230),
        ("May", 5, 5500, 1250, 220, 810, 500, 480, 510, 150, 260),
        ("Jun", 6, 5500, 900, 400, 790, 620, 650, 440, 190, 280),
        ("Jul", 7, 5600, 1400, 250, 830, 490, 520, 470, 210, 250),
        ("Aug", 8, 5600, 1050, 280, 800, 580, 390, 410, 175, 245),
        ("Sep", 9, 5800, 1150, 320, 770, 740, 310, 350, 200, 220),
        ("Oct", 10, 5800, 950, 260, 785, 510, 295, 490, 165, 255),
        ("Nov", 11, 6000, 1300, 350, 860, 520, 440, 680, 190, 290),
        ("Dec", 12, 6000, 1600, 500, 940, 480, 690, 820, 240, 340),
    ]
    cols = [
        "month", "month_num",
        "income_salary", "income_freelance", "income_other",
        "food", "education", "travel", "shopping", "healthcare", "other_expense",
    ]
    return pd.DataFrame(rows, columns=cols)


def wide_to_ledgers(wide_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Convert a wide 12-month financial table into normalized income and expense ledgers."""
    income_rows = []
    expense_rows = []
    inc_id = 1
    exp_id = 1

    for _, row in wide_df.iterrows():
        month = str(row["month"]).strip().title()[:3]
        if month not in MONTH_TO_NUM:
            continue
        year = int(row["year"]) if "year" in wide_df.columns and pd.notna(row["year"]) else 2026

        for col, cat in WIDE_INCOME_MAP.items():
            if col in wide_df.columns and float(row[col]) > 0:
                income_rows.append({
                    "id": inc_id,
                    "month": month,
                    "month_num": MONTH_TO_NUM[month],
                    "year": year,
                    "source": cat,
                    "description": f"Monthly {cat}",
                    "amount": round(float(row[col]), 2),
                })
                inc_id += 1

        for col, cat in WIDE_EXPENSE_MAP.items():
            if col in wide_df.columns and float(row[col]) > 0:
                expense_rows.append({
                    "id": exp_id,
                    "month": month,
                    "month_num": MONTH_TO_NUM[month],
                    "year": year,
                    "category": cat,
                    "description": f"{cat} expenses",
                    "amount": round(float(row[col]), 2),
                })
                exp_id += 1

    income_df = pd.DataFrame(
        income_rows,
        columns=["id", "month", "month_num", "year", "source", "description", "amount"],
    )
    expense_df = pd.DataFrame(
        expense_rows,
        columns=["id", "month", "month_num", "year", "category", "description", "amount"],
    )
    return income_df, expense_df


def init_session_state() -> None:
    """Initialize application state once per session."""
    if "theme" not in st.session_state:
        st.session_state.theme = "light"
    if "income_df" not in st.session_state or "expense_df" not in st.session_state:
        wide = load_sample_wide_df()
        inc_df, exp_df = wide_to_ledgers(wide)
        st.session_state.income_df = inc_df
        st.session_state.expense_df = exp_df
    if "reporting_period" not in st.session_state:
        st.session_state.reporting_period = "Full Year (Jan–Dec)"
    if "annual_goal" not in st.session_state:
        st.session_state.annual_goal = 50000.0
    if "currency" not in st.session_state:
        st.session_state.currency = "$"
    if "active_page" not in st.session_state:
        st.session_state.active_page = "Dashboard"
    if "data_source_label" not in st.session_state:
        st.session_state.data_source_label = "Sample 12-Month Dataset"


def reset_to_sample_data() -> None:
    """Reset both ledgers back to the realistic 12-month sample dataset."""
    wide = load_sample_wide_df()
    inc_df, exp_df = wide_to_ledgers(wide)
    st.session_state.income_df = inc_df
    st.session_state.expense_df = exp_df
    st.session_state.data_source_label = "Sample 12-Month Dataset"


def _next_id(df: pd.DataFrame) -> int:
    if df.empty or "id" not in df.columns:
        return 1
    return int(df["id"].max()) + 1


def add_income_record(month: str, year: int, source: str, description: str, amount: float) -> None:
    df = st.session_state.income_df
    new_row = pd.DataFrame([{
        "id": _next_id(df),
        "month": month,
        "month_num": MONTH_TO_NUM[month],
        "year": int(year),
        "source": source,
        "description": description.strip() or f"{source} income",
        "amount": round(float(amount), 2),
    }])
    st.session_state.income_df = pd.concat([df, new_row], ignore_index=True)


def update_income_record(record_id: int, month: str, source: str, description: str, amount: float) -> bool:
    df = st.session_state.income_df
    mask = df["id"] == record_id
    if not mask.any():
        return False
    df.loc[mask, "month"] = month
    df.loc[mask, "month_num"] = MONTH_TO_NUM[month]
    df.loc[mask, "source"] = source
    df.loc[mask, "description"] = description.strip() or f"{source} income"
    df.loc[mask, "amount"] = round(float(amount), 2)
    st.session_state.income_df = df.copy()
    return True


def delete_income_record(record_id: int) -> bool:
    df = st.session_state.income_df
    if not (df["id"] == record_id).any():
        return False
    st.session_state.income_df = df[df["id"] != record_id].reset_index(drop=True)
    return True


def add_expense_record(month: str, year: int, category: str, description: str, amount: float) -> None:
    df = st.session_state.expense_df
    new_row = pd.DataFrame([{
        "id": _next_id(df),
        "month": month,
        "month_num": MONTH_TO_NUM[month],
        "year": int(year),
        "category": category,
        "description": description.strip() or f"{category} expense",
        "amount": round(float(amount), 2),
    }])
    st.session_state.expense_df = pd.concat([df, new_row], ignore_index=True)


def update_expense_record(record_id: int, month: str, category: str, description: str, amount: float) -> bool:
    df = st.session_state.expense_df
    mask = df["id"] == record_id
    if not mask.any():
        return False
    df.loc[mask, "month"] = month
    df.loc[mask, "month_num"] = MONTH_TO_NUM[month]
    df.loc[mask, "category"] = category
    df.loc[mask, "description"] = description.strip() or f"{category} expense"
    df.loc[mask, "amount"] = round(float(amount), 2)
    st.session_state.expense_df = df.copy()
    return True


def delete_expense_record(record_id: int) -> bool:
    df = st.session_state.expense_df
    if not (df["id"] == record_id).any():
        return False
    st.session_state.expense_df = df[df["id"] != record_id].reset_index(drop=True)
    return True


def get_period_months(period_label: str) -> list[str]:
    """Map reporting period selector label to ordered list of month abbreviations."""
    mapping = {
        "Full Year (Jan–Dec)": MONTH_ORDER,
        "Q1 (Jan–Mar)": MONTH_ORDER[0:3],
        "Q2 (Apr–Jun)": MONTH_ORDER[3:6],
        "Q3 (Jul–Sep)": MONTH_ORDER[6:9],
        "Q4 (Oct–Dec)": MONTH_ORDER[9:12],
        "H1 (Jan–Jun)": MONTH_ORDER[0:6],
        "H2 (Jul–Dec)": MONTH_ORDER[6:12],
    }
    return mapping.get(period_label, MONTH_ORDER)


PERIOD_OPTIONS = [
    "Full Year (Jan–Dec)",
    "Q1 (Jan–Mar)",
    "Q2 (Apr–Jun)",
    "Q3 (Jul–Sep)",
    "Q4 (Oct–Dec)",
    "H1 (Jan–Jun)",
    "H2 (Jul–Dec)",
]


def build_monthly_summary(
    income_df: pd.DataFrame,
    expense_df: pd.DataFrame,
    months: list[str] | None = None,
) -> pd.DataFrame:
    """Aggregate income and expense ledgers into an ordered monthly matrix DataFrame."""
    selected_months = months if months is not None else MONTH_ORDER

    inc_by_month = (
        income_df.groupby("month")["amount"].sum().to_dict()
        if not income_df.empty
        else {}
    )
    exp_by_month = (
        expense_df.groupby("month")["amount"].sum().to_dict()
        if not expense_df.empty
        else {}
    )

    exp_pivot = (
        expense_df.pivot_table(
            index="month", columns="category", values="amount", aggfunc="sum", fill_value=0.0
        )
        if not expense_df.empty
        else pd.DataFrame()
    )
    inc_pivot = (
        income_df.pivot_table(
            index="month", columns="source", values="amount", aggfunc="sum", fill_value=0.0
        )
        if not income_df.empty
        else pd.DataFrame()
    )

    rows = []
    for m in selected_months:
        income = float(inc_by_month.get(m, 0.0))
        expenses = float(exp_by_month.get(m, 0.0))
        savings = income - expenses
        savings_rate = (savings / income * 100.0) if income > 0 else 0.0

        row = {
            "month": m,
            "month_num": MONTH_TO_NUM[m],
            "income": round(income, 2),
            "expenses": round(expenses, 2),
            "savings": round(savings, 2),
            "savings_rate": round(savings_rate, 2),
        }
        for src in INCOME_CATEGORIES:
            val = float(inc_pivot.loc[m, src]) if (not inc_pivot.empty and m in inc_pivot.index and src in inc_pivot.columns) else 0.0
            row[f"inc_{src}"] = round(val, 2)
        for cat in EXPENSE_CATEGORIES:
            val = float(exp_pivot.loc[m, cat]) if (not exp_pivot.empty and m in exp_pivot.index and cat in exp_pivot.columns) else 0.0
            row[cat] = round(val, 2)
        rows.append(row)

    summary = pd.DataFrame(rows)
    if not summary.empty:
        # Use NumPy vector math for growth rates
        inc_arr = summary["income"].to_numpy(dtype=float)
        exp_arr = summary["expenses"].to_numpy(dtype=float)
        inc_growth = np.zeros_like(inc_arr)
        exp_growth = np.zeros_like(exp_arr)
        for i in range(1, len(inc_arr)):
            inc_growth[i] = ((inc_arr[i] - inc_arr[i - 1]) / inc_arr[i - 1] * 100.0) if inc_arr[i - 1] > 0 else 0.0
            exp_growth[i] = ((exp_arr[i] - exp_arr[i - 1]) / exp_arr[i - 1] * 100.0) if exp_arr[i - 1] > 0 else 0.0
        summary["income_growth_pct"] = np.round(inc_growth, 2)
        summary["expense_growth_pct"] = np.round(exp_growth, 2)
        summary["cumulative_savings"] = np.round(np.cumsum(summary["savings"].to_numpy(dtype=float)), 2)

    return summary


def import_csv_data(uploaded_file) -> Tuple[bool, str]:
    """Import either a wide monthly matrix CSV or a simple income/expense CSV."""
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as exc:
        return False, f"Could not read CSV file: {exc}"

    if df.empty:
        return False, "The uploaded CSV file is empty."

    cols_lower = {c.strip().lower(): c for c in df.columns}
    df.columns = [c.strip().lower() for c in df.columns]

    # Case 1: Wide monthly matrix format (matches sample_finances.csv)
    if "month" in df.columns and (
        any(k in df.columns for k in WIDE_INCOME_MAP)
        or any(k in df.columns for k in WIDE_EXPENSE_MAP)
    ):
        for col in list(WIDE_INCOME_MAP.keys()) + list(WIDE_EXPENSE_MAP.keys()):
            if col not in df.columns:
                df[col] = 0.0
            else:
                df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0).clip(lower=0.0)
        inc_df, exp_df = wide_to_ledgers(df)
        if inc_df.empty and exp_df.empty:
            return False, "No valid month rows found. Use month abbreviations like Jan, Feb, ..., Dec."
        st.session_state.income_df = inc_df
        st.session_state.expense_df = exp_df
        st.session_state.data_source_label = f"Uploaded CSV ({uploaded_file.name})"
        return True, f"Loaded {len(inc_df)} income and {len(exp_df)} expense entries from monthly matrix CSV."

    # Case 2: Simple monthly income/expenses CSV (month, income, expenses)
    if {"month", "income", "expenses"}.issubset(set(df.columns)):
        inc_rows, exp_rows = [], []
        for idx, row in df.iterrows():
            month = str(row["month"]).strip().title()[:3]
            if month not in MONTH_TO_NUM:
                continue
            inc_val = pd.to_numeric(row["income"], errors="coerce")
            exp_val = pd.to_numeric(row["expenses"], errors="coerce")
            if pd.notna(inc_val) and inc_val > 0:
                inc_rows.append({
                    "id": len(inc_rows) + 1,
                    "month": month,
                    "month_num": MONTH_TO_NUM[month],
                    "year": 2026,
                    "source": "Salary",
                    "description": "Imported monthly income",
                    "amount": round(float(inc_val), 2),
                })
            if pd.notna(exp_val) and exp_val > 0:
                exp_rows.append({
                    "id": len(exp_rows) + 1,
                    "month": month,
                    "month_num": MONTH_TO_NUM[month],
                    "year": 2026,
                    "category": "Other",
                    "description": "Imported monthly expenses",
                    "amount": round(float(exp_val), 2),
                })
        if not inc_rows and not exp_rows:
            return False, "No valid monthly records found in the uploaded CSV."
        st.session_state.income_df = pd.DataFrame(inc_rows)
        st.session_state.expense_df = pd.DataFrame(exp_rows)
        st.session_state.data_source_label = f"Uploaded CSV ({uploaded_file.name})"
        return True, f"Loaded {len(inc_rows)} income and {len(exp_rows)} expense records."

    # Case 3: Transaction ledger CSV (type, month, category, amount)
    if {"type", "month", "amount"}.issubset(set(df.columns)):
        inc_rows, exp_rows = [], []
        for _, row in df.iterrows():
            rec_type = str(row["type"]).strip().lower()
            month = str(row["month"]).strip().title()[:3]
            if month not in MONTH_TO_NUM:
                continue
            amt = pd.to_numeric(row["amount"], errors="coerce")
            if pd.isna(amt) or amt <= 0:
                continue
            desc = str(row["description"]).strip() if "description" in df.columns and pd.notna(row["description"]) else "Imported entry"
            cat = str(row["category"]).strip().title() if "category" in df.columns and pd.notna(row["category"]) else "Other"
            if rec_type == "income":
                src = cat if cat in INCOME_CATEGORIES else "Other Income"
                inc_rows.append({
                    "id": len(inc_rows) + 1,
                    "month": month,
                    "month_num": MONTH_TO_NUM[month],
                    "year": 2026,
                    "source": src,
                    "description": desc,
                    "amount": round(float(amt), 2),
                })
            elif rec_type == "expense":
                c = cat if cat in EXPENSE_CATEGORIES else "Other"
                exp_rows.append({
                    "id": len(exp_rows) + 1,
                    "month": month,
                    "month_num": MONTH_TO_NUM[month],
                    "year": 2026,
                    "category": c,
                    "description": desc,
                    "amount": round(float(amt), 2),
                })
        if not inc_rows and not exp_rows:
            return False, "No valid income/expense rows found."
        st.session_state.income_df = pd.DataFrame(inc_rows)
        st.session_state.expense_df = pd.DataFrame(exp_rows)
        st.session_state.data_source_label = f"Uploaded CSV ({uploaded_file.name})"
        return True, f"Loaded {len(inc_rows)} income and {len(exp_rows)} expense transactions."

    return False, (
        "Unrecognized CSV format. Supported formats:\n"
        "1) Wide monthly CSV: `month, income_salary, income_freelance, income_other, food, education, travel, shopping, healthcare, other_expense`\n"
        "2) Simple monthly CSV: `month, income, expenses`\n"
        "3) Transaction CSV: `type, month, category, description, amount`"
    )


def format_currency(value: float, symbol: str = "$") -> str:
    """Format monetary value cleanly with thousands separators."""
    if value < 0:
        return f"-{symbol}{abs(value):,.2f}"
    return f"{symbol}{value:,.2f}"
