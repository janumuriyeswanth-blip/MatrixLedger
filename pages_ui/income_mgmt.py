"""Page 2: Income Management — Full CRUD & Source Breakdown."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from core.data_manager import (
    INCOME_CATEGORIES,
    MONTH_ORDER,
    add_income_record,
    delete_income_record,
    format_currency,
    update_income_record,
)
from core.theme import render_hero, render_kpi_card, style_plotly


def render_income_management(summary_df: pd.DataFrame, palette: dict, currency: str) -> None:
    """Render Income Management page with add, edit, delete, and history."""
    render_hero(
        badge="INCOME LEDGER",
        title="Income Management",
        description=(
            "Add, update, or remove monthly income entries across Salary, Freelance, and Other sources. "
            "Every change dynamically updates the financial matrices and dashboard."
        ),
    )

    inc_df: pd.DataFrame = st.session_state.income_df.copy()
    total_income = float(inc_df["amount"].sum()) if not inc_df.empty else 0.0
    avg_entry = float(inc_df["amount"].mean()) if not inc_df.empty else 0.0
    monthly_totals = inc_df.groupby("month")["amount"].sum() if not inc_df.empty else pd.Series(dtype=float)
    top_month = str(monthly_totals.idxmax()) if not monthly_totals.empty else "—"
    top_month_val = float(monthly_totals.max()) if not monthly_totals.empty else 0.0

    # Summary KPIs
    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card(
            "Total Recorded Income",
            format_currency(total_income, currency),
            f"{len(inc_df)} total income entries",
            "↗",
            palette["income_soft"],
            palette["income"],
        )
    with c2:
        render_kpi_card(
            "Average Entry Value",
            format_currency(avg_entry, currency),
            "Across all active income streams",
            "μ",
            palette["primary_soft"],
            palette["primary"],
        )
    with c3:
        render_kpi_card(
            "Highest Income Month",
            top_month,
            format_currency(top_month_val, currency),
            "★",
            palette["amber_soft"],
            palette["amber"],
        )

    st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)

    tab_add, tab_edit, tab_history = st.tabs(["➕ Add Income", "✏️ Edit / Delete", "📋 History & Analytics"])

    with tab_add:
        with st.form("add_income_form", clear_on_submit=True):
            fc1, fc2, fc3 = st.columns(3)
            with fc1:
                month = st.selectbox("Month", MONTH_ORDER, index=0)
            with fc2:
                source = st.selectbox("Income Source", INCOME_CATEGORIES, index=0)
            with fc3:
                amount = st.number_input(f"Amount ({currency})", min_value=0.01, value=1500.0, step=50.0)
            description = st.text_input("Description", placeholder="e.g., Monthly salary deposit, Consulting project")
            submitted = st.form_submit_button("Add Income Record", type="primary")
            if submitted:
                add_income_record(month, 2026, source, description, amount)
                st.success(f"Added {format_currency(amount, currency)} ({source}) for {month}.")
                st.rerun()

    with tab_edit:
        if inc_df.empty:
            st.info("No income records available to edit or delete.")
        else:
            inc_sorted = inc_df.sort_values(["month_num", "id"]).reset_index(drop=True)
            options = {
                int(row["id"]): (
                    f"#{int(row['id'])} · {row['month']} · {row['source']} · "
                    f"{format_currency(row['amount'], currency)} ({row['description']})"
                )
                for _, row in inc_sorted.iterrows()
            }
            selected_id = st.selectbox(
                "Select income record to modify",
                options=list(options.keys()),
                format_func=lambda x: options[x],
            )
            record = inc_df[inc_df["id"] == selected_id].iloc[0]

            with st.form("edit_income_form"):
                ec1, ec2, ec3 = st.columns(3)
                with ec1:
                    e_month = st.selectbox(
                        "Month", MONTH_ORDER, index=MONTH_ORDER.index(record["month"]) if record["month"] in MONTH_ORDER else 0
                    )
                with ec2:
                    e_source = st.selectbox(
                        "Income Source",
                        INCOME_CATEGORIES,
                        index=INCOME_CATEGORIES.index(record["source"]) if record["source"] in INCOME_CATEGORIES else 0,
                    )
                with ec3:
                    e_amount = st.number_input(
                        f"Amount ({currency})", min_value=0.01, value=float(record["amount"]), step=50.0
                    )
                e_desc = st.text_input("Description", value=str(record["description"]))

                btn_col1, btn_col2 = st.columns([1, 1])
                with btn_col1:
                    save_btn = st.form_submit_button("Save Changes", type="primary")
                with btn_col2:
                    del_btn = st.form_submit_button("Delete Record")

                if save_btn:
                    if update_income_record(selected_id, e_month, e_source, e_desc, e_amount):
                        st.success(f"Updated record #{selected_id}.")
                        st.rerun()
                if del_btn:
                    if delete_income_record(selected_id):
                        st.warning(f"Deleted income record #{selected_id}.")
                        st.rerun()

    with tab_history:
        if inc_df.empty:
            st.info("No income history to display.")
            return

        left, right = st.columns([1.4, 1.0])
        with left:
            filter_month = st.multiselect("Filter by Month", MONTH_ORDER, default=[], key="inc_filter_m")
            view_df = inc_df[inc_df["month"].isin(filter_month)] if filter_month else inc_df
            view_df = view_df.sort_values(["month_num", "id"])[["id", "month", "source", "description", "amount"]].copy()
            st.dataframe(
                view_df.rename(columns={
                    "id": "ID", "month": "Month", "source": "Source",
                    "description": "Description", "amount": f"Amount ({currency})",
                }),
                width='stretch',
                hide_index=True,
            )
            st.caption(f"Filtered Total: **{format_currency(float(view_df['amount'].sum()), currency)}**")

        with right:
            src_totals = inc_df.groupby("source", as_index=False)["amount"].sum()
            fig = px.bar(
                src_totals,
                x="source",
                y="amount",
                color="source",
                color_discrete_sequence=[palette["income"], palette["primary"], palette["amber"]],
                text_auto=".2s",
            )
            fig.update_layout(showlegend=False)
            style_plotly(fig, palette, height=310, title="Income by Source")
            st.plotly_chart(fig, width='stretch')
