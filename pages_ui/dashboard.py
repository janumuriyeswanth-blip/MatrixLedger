"""Page 1: Dashboard — Clean Academic Financial Overview."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.data_manager import (
    EXPENSE_CATEGORIES,
    PERIOD_OPTIONS,
    format_currency,
)
from core.linear_algebra import (
    compute_financial_kpis,
    generate_financial_insights,
)
from core.theme import (
    render_insight_card,
    render_kpi_card,
    style_plotly,
)


def _render_academic_header(palette: dict) -> None:
    """Render a clean, academic header with reporting period selector."""
    col_title, col_period = st.columns([3.3, 1.15], vertical_alignment="center")
    with col_title:
        st.markdown(
            f"""
            <div style="padding: 0.15rem 0 0.75rem 0; border-bottom: 1px solid {palette['border']}; margin-bottom: 1rem;">
                <div style="font-size:0.74rem; font-weight:700; color:{palette['primary']}; letter-spacing:0.06em; text-transform:uppercase; margin-bottom:0.25rem;">
                    Academic Mathematics Project · Linear Algebra & Financial Analysis
                </div>
                <div style="font-size:1.75rem; font-weight:800; letter-spacing:-0.025em; color:{palette['text']}; line-height:1.2;">
                    Financial Data Analysis Using Linear Algebra
                </div>
                <div style="font-size:0.92rem; color:{palette['text_muted']}; margin-top:0.25rem;">
                    A clear overview of income, expenses, and savings modeled with NumPy matrices and linear equations.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_period:
        st.markdown(
            f"<div style='font-size:0.72rem; font-weight:700; text-transform:uppercase; "
            f"letter-spacing:0.05em; color:{palette['text_muted']}; margin-bottom:0.25rem;'>Reporting Period</div>",
            unsafe_allow_html=True,
        )
        current_idx = (
            PERIOD_OPTIONS.index(st.session_state.reporting_period)
            if st.session_state.reporting_period in PERIOD_OPTIONS
            else 0
        )
        selected = st.selectbox(
            "Reporting Period",
            options=PERIOD_OPTIONS,
            index=current_idx,
            label_visibility="collapsed",
            key="dashboard_period_select",
        )
        if selected != st.session_state.reporting_period:
            st.session_state.reporting_period = selected
            st.rerun()
        st.caption(f"Data: {st.session_state.data_source_label}")


def render_dashboard(summary_df: pd.DataFrame, palette: dict, currency: str) -> None:
    """Render the clean white-and-blue academic Dashboard."""
    _render_academic_header(palette)
    kpis = compute_financial_kpis(summary_df)

    # ── Financial Summary Cards ──────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            label="Total Income",
            value=format_currency(kpis["total_income"], currency),
            subtitle=f"Average: {format_currency(kpis['avg_monthly_income'], currency)} / month",
            icon="↗",
            accent_bg=palette["primary_soft"],
            accent_fg=palette["primary"],
        )
    with c2:
        render_kpi_card(
            label="Total Expenses",
            value=format_currency(kpis["total_expenses"], currency),
            subtitle=f"{kpis['expense_ratio']:.1f}% of total income",
            icon="↘",
            accent_bg=palette["expense_soft"],
            accent_fg=palette["expense"],
        )
    with c3:
        render_kpi_card(
            label="Total Savings",
            value=format_currency(kpis["total_savings"], currency),
            subtitle=f"Highest month: {kpis['best_month']}",
            icon="◆",
            accent_bg=palette["primary_soft"],
            accent_fg=palette["primary"],
        )
    with c4:
        render_kpi_card(
            label="Savings Percentage",
            value=f"{kpis['savings_rate']:.1f}%",
            subtitle="(Savings / Income) × 100",
            icon="%",
            accent_bg=palette["primary_soft"],
            accent_fg=palette["primary"],
        )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    if summary_df.empty or (kpis["total_income"] == 0 and kpis["total_expenses"] == 0):
        st.info("No financial records in the selected period. Add entries or switch the reporting period.")
        return

    # ── Row 1: Simple Income vs Expenses + Expense Distribution ─────
    left, right = st.columns([1.65, 1.0])
    with left:
        with st.container(border=True):
            st.markdown(
                "<div class='exec-section-title'>Income vs. Expenses</div>"
                "<div class='exec-section-sub'>Simple monthly comparison (blue = income, slate = expenses)</div>",
                unsafe_allow_html=True,
            )
            fig_ivse = go.Figure()
            fig_ivse.add_trace(go.Bar(
                x=summary_df["month"],
                y=summary_df["income"],
                name="Income",
                marker_color=palette["primary"],
                marker_line_width=0,
                marker_cornerradius=4,
                hovertemplate=f"<b>%{{x}}</b><br>Income: {currency}%{{y:,.2f}}<extra></extra>",
            ))
            fig_ivse.add_trace(go.Bar(
                x=summary_df["month"],
                y=summary_df["expenses"],
                name="Expenses",
                marker_color="#94A3B8",
                marker_line_width=0,
                marker_cornerradius=4,
                hovertemplate=f"<b>%{{x}}</b><br>Expenses: {currency}%{{y:,.2f}}<extra></extra>",
            ))
            fig_ivse.update_layout(barmode="group", bargap=0.30, bargroupgap=0.10)
            style_plotly(fig_ivse, palette, height=320)
            st.plotly_chart(fig_ivse, width='stretch')

    with right:
        with st.container(border=True):
            st.markdown(
                "<div class='exec-section-title'>Expense Distribution</div>"
                "<div class='exec-section-sub'>Share of total spending by category</div>",
                unsafe_allow_html=True,
            )
            cat_totals = {
                c: float(summary_df[c].sum())
                for c in EXPENSE_CATEGORIES
                if c in summary_df.columns and float(summary_df[c].sum()) > 0
            }
            if cat_totals:
                pie_df = pd.DataFrame({
                    "Category": list(cat_totals.keys()),
                    "Amount": list(cat_totals.values()),
                })
                fig_pie = px.pie(
                    pie_df,
                    names="Category",
                    values="Amount",
                    hole=0.58,
                    color_discrete_sequence=palette["chart_colors"],
                )
                fig_pie.update_traces(
                    textposition="inside",
                    textinfo="percent",
                    textfont_size=11,
                    hovertemplate=f"<b>%{{label}}</b><br>{currency}%{{value:,.2f}} (%{{percent}})<extra></extra>",
                )
                fig_pie.add_annotation(
                    text=f"<b>{format_currency(kpis['total_expenses'], currency)}</b><br>Total",
                    showarrow=False,
                    font=dict(size=12, color=palette["text"], family="Inter"),
                )
                style_plotly(fig_pie, palette, height=320)
                fig_pie.update_layout(
                    showlegend=True,
                    legend=dict(orientation="h", y=-0.10, x=0.5, xanchor="center", font=dict(size=10.5)),
                    margin=dict(l=8, r=8, t=10, b=28),
                )
                st.plotly_chart(fig_pie, width='stretch')
            else:
                st.info("No categorized expenses yet.")

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    # ── Row 2: Simple Monthly Savings Chart + Key Insights ───────────
    col_sav, col_ins = st.columns([1.65, 1.0])
    with col_sav:
        with st.container(border=True):
            st.markdown(
                "<div class='exec-section-title'>Monthly Savings Trend</div>"
                "<div class='exec-section-sub'>Net savings computed as Savings = Income − Expenses</div>",
                unsafe_allow_html=True,
            )
            fig_sav = go.Figure()
            fig_sav.add_trace(go.Scatter(
                x=summary_df["month"],
                y=summary_df["savings"],
                mode="lines+markers",
                name="Monthly Savings",
                line=dict(color=palette["primary"], width=2.8),
                marker=dict(size=8, color="#FFFFFF", line=dict(width=2.2, color=palette["primary"])),
                fill="tozeroy",
                fillcolor="rgba(29, 78, 216, 0.08)",
                hovertemplate=f"<b>%{{x}}</b><br>Savings: {currency}%{{y:,.2f}}<extra></extra>",
            ))
            fig_sav.add_hline(
                y=kpis["avg_monthly_savings"],
                line_dash="dash",
                line_color="#64748B",
                annotation_text=f"Average: {format_currency(kpis['avg_monthly_savings'], currency)}",
                annotation_position="top right",
                annotation_font=dict(color="#475569", size=11),
            )
            style_plotly(fig_sav, palette, height=290)
            st.plotly_chart(fig_sav, width='stretch')

    with col_ins:
        with st.container(border=True):
            st.markdown(
                "<div class='exec-section-title'>Key Findings</div>"
                "<div class='exec-section-sub'>Easy-to-read summary of results</div>",
                unsafe_allow_html=True,
            )
            for ins in generate_financial_insights(summary_df, currency):
                render_insight_card("info", ins["title"], ins["detail"])

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    # ── Row 3: Clean Academic Summary Table + Core Formulas ──────────
    with st.container(border=True):
        st.markdown(
            "<div class='exec-section-title'>Monthly Financial Summary Table</div>"
            "<div class='exec-section-sub'>Structured numerical data used for matrix operations in the Linear Algebra section</div>",
            unsafe_allow_html=True,
        )
        tbl = summary_df[["month", "income", "expenses", "savings", "savings_rate"]].copy()
        tbl.columns = [
            "Month",
            f"Income ({currency})",
            f"Expenses ({currency})",
            f"Savings ({currency})",
            "Savings Rate (%)",
        ]
        st.dataframe(
            tbl,
            width='stretch',
            hide_index=True,
            column_config={
                f"Income ({currency})": st.column_config.NumberColumn(format=f"{currency}%,.2f"),
                f"Expenses ({currency})": st.column_config.NumberColumn(format=f"{currency}%,.2f"),
                f"Savings ({currency})": st.column_config.NumberColumn(format=f"{currency}%,.2f"),
                "Savings Rate (%)": st.column_config.NumberColumn(format="%.2f%%"),
            },
        )
        st.markdown(
            """
            <div class="formula-box">
                <strong>Mathematical Formulas Used:</strong> &nbsp;&nbsp;
                Savings = Income − Expenses &nbsp;|&nbsp;
                Savings Rate = (Savings / Income) × 100
            </div>
            """,
            unsafe_allow_html=True,
        )
