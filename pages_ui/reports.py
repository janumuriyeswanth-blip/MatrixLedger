"""Page 7: Reports — Monthly & Annual Financial Reports with CSV Export."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.data_manager import (
    EXPENSE_CATEGORIES,
    INCOME_CATEGORIES,
    build_monthly_summary,
    format_currency,
)
from core.linear_algebra import compute_financial_kpis
from core.theme import render_hero, render_kpi_card


def _df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def render_reports(summary_df: pd.DataFrame, palette: dict, currency: str) -> None:
    """Render Reports page with monthly/annual summaries and CSV downloads."""
    render_hero(
        badge="FINANCIAL REPORTING",
        title="Financial Reports & Exports",
        description=(
            "Inspect formatted monthly and annual statements, audit category totals, "
            "and export clean CSV reports ready for academic submissions or spreadsheets."
        ),
    )

    full_summary = build_monthly_summary(st.session_state.income_df, st.session_state.expense_df)
    annual_kpis = compute_financial_kpis(full_summary)

    tab_monthly, tab_annual, tab_exports = st.tabs([
        "📅 Monthly Report",
        "📆 Annual Summary",
        "⬇️ CSV Exports",
    ])

    with tab_monthly:
        if summary_df.empty:
            st.info("No data available for the selected reporting period.")
        else:
            sel_month = st.selectbox("Select Month for Detailed Statement", summary_df["month"].tolist())
            row = summary_df[summary_df["month"] == sel_month].iloc[0]

            m1, m2, m3, m4 = st.columns(4)
            with m1:
                render_kpi_card(
                    f"{sel_month} Income", format_currency(float(row["income"]), currency),
                    "Total monthly inflows", "↗", palette["income_soft"], palette["income"],
                )
            with m2:
                render_kpi_card(
                    f"{sel_month} Expenses", format_currency(float(row["expenses"]), currency),
                    "Total monthly outflows", "↘", palette["expense_soft"], palette["expense"],
                )
            with m3:
                render_kpi_card(
                    f"{sel_month} Savings", format_currency(float(row["savings"]), currency),
                    "Income − Expenses", "◆", palette["savings_soft"], palette["savings"],
                )
            with m4:
                render_kpi_card(
                    f"{sel_month} Rate", f"{float(row['savings_rate']):.2f}%",
                    "Savings / Income × 100", "%", palette["amber_soft"], palette["amber"],
                )

            st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)
            left, right = st.columns(2)
            with left:
                st.markdown(f"##### {sel_month} Income Breakdown")
                inc_m = st.session_state.income_df[st.session_state.income_df["month"] == sel_month][
                    ["source", "description", "amount"]
                ]
                if inc_m.empty:
                    st.caption("No income entries recorded for this month.")
                else:
                    st.dataframe(inc_m, width='stretch', hide_index=True)

            with right:
                st.markdown(f"##### {sel_month} Expense Breakdown")
                exp_m = st.session_state.expense_df[st.session_state.expense_df["month"] == sel_month][
                    ["category", "description", "amount"]
                ]
                if exp_m.empty:
                    st.caption("No expense entries recorded for this month.")
                else:
                    st.dataframe(exp_m, width='stretch', hide_index=True)

            st.markdown("#### Full Period Summary Table")
            st.dataframe(
                summary_df[["month", "income", "expenses", "savings", "savings_rate", "income_growth_pct", "expense_growth_pct"]].rename(
                    columns={
                        "month": "Month",
                        "income": f"Income ({currency})",
                        "expenses": f"Expenses ({currency})",
                        "savings": f"Savings ({currency})",
                        "savings_rate": "Savings Rate (%)",
                        "income_growth_pct": "Income Growth (%)",
                        "expense_growth_pct": "Expense Growth (%)",
                    }
                ),
                width='stretch',
                hide_index=True,
            )

    with tab_annual:
        st.markdown("#### Annual Financial Executive Summary")
        exec_rows = [
            ("Total Annual Income", format_currency(annual_kpis["total_income"], currency)),
            ("Total Annual Expenses", format_currency(annual_kpis["total_expenses"], currency)),
            ("Total Annual Savings", format_currency(annual_kpis["total_savings"], currency)),
            ("Annual Savings Rate", f"{annual_kpis['savings_rate']:.2f}%"),
            ("Average Monthly Income", format_currency(annual_kpis["avg_monthly_income"], currency)),
            ("Average Monthly Expenses", format_currency(annual_kpis["avg_monthly_expenses"], currency)),
            ("Average Monthly Savings", format_currency(annual_kpis["avg_monthly_savings"], currency)),
            ("Best Savings Month", f"{annual_kpis['best_month']} ({format_currency(annual_kpis['best_month_savings'], currency)})"),
            ("Lowest Savings Month", f"{annual_kpis['worst_month']} ({format_currency(annual_kpis['worst_month_savings'], currency)})"),
        ]
        st.dataframe(
            pd.DataFrame(exec_rows, columns=["Metric", "Value"]),
            width='stretch',
            hide_index=True,
        )

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("##### Annual Income by Source")
            inc_cat = pd.DataFrame([
                {"Source": s, f"Annual Total ({currency})": round(float(full_summary[f"inc_{s}"].sum()), 2)}
                for s in INCOME_CATEGORIES
                if f"inc_{s}" in full_summary.columns
            ])
            st.dataframe(inc_cat, width='stretch', hide_index=True)
        with col_b:
            st.markdown("##### Annual Expenses by Category")
            exp_cat = pd.DataFrame([
                {
                    "Category": c,
                    f"Annual Total ({currency})": round(float(full_summary[c].sum()), 2),
                    "Share (%)": round(
                        float(full_summary[c].sum()) / annual_kpis["total_expenses"] * 100.0
                        if annual_kpis["total_expenses"] > 0 else 0.0,
                        2,
                    ),
                }
                for c in EXPENSE_CATEGORIES
                if c in full_summary.columns
            ])
            st.dataframe(exp_cat, width='stretch', hide_index=True)

    with tab_exports:
        st.markdown("#### Download CSV Reports")
        st.caption("All downloads reflect your latest edits, custom records, and uploaded CSV data.")

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Monthly Summary Report**")
            st.caption("Complete 12-month matrix including income, expenses, savings, rates, and categories.")
            st.download_button(
                label="⬇️ Download Monthly Summary CSV",
                data=_df_to_csv_bytes(full_summary),
                file_name="financial_monthly_summary.csv",
                mime="text/csv",
                type="primary",
                width='stretch',
            )

            st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
            st.markdown("**Income Ledger**")
            st.caption("Every individual income record in your session.")
            st.download_button(
                label="⬇️ Download Income Ledger CSV",
                data=_df_to_csv_bytes(st.session_state.income_df),
                file_name="income_records.csv",
                mime="text/csv",
                width='stretch',
            )

        with c2:
            st.markdown("**Annual Executive Summary**")
            st.caption("High-level KPI summary table suitable for presentations and reports.")
            annual_export_df = pd.DataFrame([
                {"Metric": k, "Value": v} for k, v in annual_kpis.items()
            ])
            st.download_button(
                label="⬇️ Download Annual Summary CSV",
                data=_df_to_csv_bytes(annual_export_df),
                file_name="annual_financial_summary.csv",
                mime="text/csv",
                type="primary",
                width='stretch',
            )

            st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
            st.markdown("**Expense Ledger**")
            st.caption("Every categorized expense entry in your session.")
            st.download_button(
                label="⬇️ Download Expense Ledger CSV",
                data=_df_to_csv_bytes(st.session_state.expense_df),
                file_name="expense_records.csv",
                mime="text/csv",
                width='stretch',
            )

        st.markdown("---")
        st.markdown("**Executive Presentation Brief (Markdown)**")
        st.caption("Ready-to-submit executive summary with KPIs, mathematical formulas, and insights.")
        brief_md = (
            f"# Financial Data Analysis Using Linear Algebra\n\n"
            f"## Executive Summary\n"
            f"- **Total Annual Income:** {format_currency(annual_kpis['total_income'], currency)}\n"
            f"- **Total Annual Expenses:** {format_currency(annual_kpis['total_expenses'], currency)}\n"
            f"- **Total Annual Savings:** {format_currency(annual_kpis['total_savings'], currency)}\n"
            f"- **Annual Savings Rate:** {annual_kpis['savings_rate']:.2f}%\n"
            f"- **Average Monthly Savings:** {format_currency(annual_kpis['avg_monthly_savings'], currency)}\n"
            f"- **Peak Savings Month:** {annual_kpis['best_month']} ({format_currency(annual_kpis['best_month_savings'], currency)})\n\n"
            f"## Core Mathematical Formulas\n"
            f"- Savings Vector: `s = i - e`\n"
            f"- Savings Rate: `Rate = (Savings / Income) * 100`\n"
            f"- Linear Trend Regression: `theta = (X^T X)^(-1) X^T y`\n"
        )
        st.download_button(
            label="📄 Download Executive Brief (.md)",
            data=brief_md.encode("utf-8"),
            file_name="executive_financial_brief.md",
            mime="text/markdown",
            width='stretch',
        )
