"""Page 3: Expense Management — Categorized Expense Tracking & CRUD."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from core.data_manager import (
    EXPENSE_CATEGORIES,
    MONTH_ORDER,
    add_expense_record,
    delete_expense_record,
    format_currency,
    update_expense_record,
)
from core.theme import render_hero, render_kpi_card, style_plotly


def render_expense_management(summary_df: pd.DataFrame, palette: dict, currency: str) -> None:
    """Render Expense Management page with categorized tracking and CRUD."""
    render_hero(
        badge="EXPENSE LEDGER",
        title="Expense Management",
        description=(
            "Track and categorize spending across Food, Education, Travel, Shopping, Healthcare, "
            "and Other expenses. All updates recalculate the Expense Matrix E in real time."
        ),
    )

    exp_df: pd.DataFrame = st.session_state.expense_df.copy()
    total_exp = float(exp_df["amount"].sum()) if not exp_df.empty else 0.0
    cat_series = exp_df.groupby("category")["amount"].sum() if not exp_df.empty else pd.Series(dtype=float)
    top_cat = str(cat_series.idxmax()) if not cat_series.empty else "—"
    top_cat_val = float(cat_series.max()) if not cat_series.empty else 0.0
    avg_exp = float(exp_df["amount"].mean()) if not exp_df.empty else 0.0

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card(
            "Total Expenses",
            format_currency(total_exp, currency),
            f"{len(exp_df)} categorized entries",
            "↘",
            palette["expense_soft"],
            palette["expense"],
        )
    with c2:
        render_kpi_card(
            "Top Spending Category",
            top_cat,
            format_currency(top_cat_val, currency),
            "!",
            palette["amber_soft"],
            palette["amber"],
        )
    with c3:
        render_kpi_card(
            "Average Expense Item",
            format_currency(avg_exp, currency),
            "Mean cost per recorded transaction",
            "μ",
            palette["primary_soft"],
            palette["primary"],
        )

    st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)

    tab_add, tab_edit, tab_history = st.tabs(["➕ Add Expense", "✏️ Edit / Delete", "📊 Category Breakdown & History"])

    with tab_add:
        with st.form("add_expense_form", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns(3)
            with fc1:
                month = st.selectbox("Month", MONTH_ORDER, index=0, key="exp_add_m")
            with fc2:
                category = st.selectbox("Category", EXPENSE_CATEGORIES, index=0)
            with fc3:
                amount = st.number_input(f"Amount ({currency})", min_value=0.01, value=250.0, step=25.0)
            description = st.text_input("Description", placeholder="e.g., Groceries, University tuition, Flight ticket")
            if st.form_submit_button("Add Expense Record", type="primary"):
                add_expense_record(month, 2026, category, description, amount)
                st.success(f"Added {format_currency(amount, currency)} under {category} ({month}).")
                st.rerun()

    with tab_edit:
        if exp_df.empty:
            st.info("No expense records available to edit or delete.")
        else:
            exp_sorted = exp_df.sort_values(["month_num", "id"]).reset_index(drop=True)
            options = {
                int(row["id"]): (
                    f"#{int(row['id'])} · {row['month']} · {row['category']} · "
                    f"{format_currency(row['amount'], currency)} ({row['description']})"
                )
                for _, row in exp_sorted.iterrows()
            }
            selected_id = st.selectbox(
                "Select expense record to modify",
                options=list(options.keys()),
                format_func=lambda x: options[x],
            )
            record = exp_df[exp_df["id"] == selected_id].iloc[0]

            with st.form("edit_expense_form"):
                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    e_month = st.selectbox(
                        "Month", MONTH_ORDER, index=MONTH_ORDER.index(record["month"]) if record["month"] in MONTH_ORDER else 0
                    )
                with ec2:
                    e_cat = st.selectbox(
                        "Category",
                        EXPENSE_CATEGORIES,
                        index=EXPENSE_CATEGORIES.index(record["category"]) if record["category"] in EXPENSE_CATEGORIES else 0,
                    )
                with ec3:
                    e_amount = st.number_input(
                        f"Amount ({currency})", min_value=0.01, value=float(record["amount"]), step=25.0
                    )
                e_desc = st.text_input("Description", value=str(record["description"]))

                b1, b2 = st.columns(2)
                with b1:
                    save_btn = st.form_submit_button("Save Changes", type="primary")
                with b2:
                    del_btn = st.form_submit_button("Delete Record")

                if save_btn:
                    if update_expense_record(selected_id, e_month, e_cat, e_desc, e_amount):
                        st.success(f"Updated expense record #{selected_id}.")
                        st.rerun()
                if del_btn:
                    if delete_expense_record(selected_id):
                        st.warning(f"Deleted expense record #{selected_id}.")
                        st.rerun()

    with tab_history:
        if exp_df.empty:
            st.info("No expenses to display.")
            return

        left, right = st.columns([1.3, 1.0])
        with left:
            fc1, fc2 = st.columns(2)
            with fc1:
                filter_cat = st.multiselect("Filter by Category", EXPENSE_CATEGORIES, default=[], key="exp_f_cat")
            with fc2:
                filter_m = st.multiselect("Filter by Month", MONTH_ORDER, default=[], key="exp_f_m")
            view_df = exp_df.copy()
            if filter_cat:
                view_df = view_df[view_df["category"].isin(filter_cat)]
            if filter_m:
                view_df = view_df[view_df["month"].isin(filter_m)]
            view_df = view_df.sort_values(["month_num", "id"])[["id", "month", "category", "description", "amount"]]
            st.dataframe(
                view_df.rename(columns={
                    "id": "ID", "month": "Month", "category": "Category",
                    "description": "Description", "amount": f"Amount ({currency})",
                }),
                width='stretch',
                hide_index=True,
            )
            st.caption(f"Filtered Total: **{format_currency(float(view_df['amount'].sum()), currency)}**")

        with right:
            cat_df = exp_df.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=True)
            fig = px.bar(
                cat_df,
                x="amount",
                y="category",
                orientation="h",
                color="category",
                color_discrete_sequence=palette["chart_colors"],
                text_auto=".2s",
            )
            fig.update_layout(showlegend=False)
            style_plotly(fig, palette, height=340, title="Spending by Category")
            st.plotly_chart(fig, width='stretch')
