"""Page 4: Savings Analysis — Monthly, Annual, Rates & Goal Progress."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.data_manager import build_monthly_summary, format_currency
from core.linear_algebra import compute_financial_kpis
from core.theme import render_hero, render_kpi_card, style_plotly


def render_savings_analysis(summary_df: pd.DataFrame, palette: dict, currency: str) -> None:
    """Render Savings Analysis page."""
    render_hero(
        badge="SAVINGS ANALYTICS",
        title="Savings Analysis",
        description=(
            "Evaluate monthly and annual savings performance, track your savings rate percentage, "
            "compare months side-by-side, and monitor progress toward your annual savings target."
        ),
    )

    full_summary = build_monthly_summary(st.session_state.income_df, st.session_state.expense_df)
    kpis = compute_financial_kpis(summary_df)
    annual_kpis = compute_financial_kpis(full_summary)

    # Annual Goal Input
    g_col1, g_col2 = st.columns([2.2, 1.0], vertical_alignment="center")
    with g_col1:
        goal_val = float(st.session_state.annual_goal)
        progress = min(max(annual_kpis["total_savings"] / goal_val, 0.0), 1.0) if goal_val > 0 else 0.0
        st.markdown(
            f"**Annual Savings Goal Progress:** {format_currency(annual_kpis['total_savings'], currency)} "
            f"of {format_currency(goal_val, currency)} (**{progress * 100:.1f}%**)"
        )
        st.progress(progress)
    with g_col2:
        new_goal = st.number_input(
            f"Target Goal ({currency})",
            min_value=1000.0,
            value=float(st.session_state.annual_goal),
            step=1000.0,
        )
        if new_goal != st.session_state.annual_goal:
            st.session_state.annual_goal = new_goal
            st.rerun()

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Period Savings",
            format_currency(kpis["total_savings"], currency),
            "Selected reporting period",
            "◆",
            palette["savings_soft"],
            palette["savings"],
        )
    with c2:
        render_kpi_card(
            "Annual Savings",
            format_currency(annual_kpis["total_savings"], currency),
            f"Avg {format_currency(annual_kpis['avg_monthly_savings'], currency)} / mo",
            "Σ",
            palette["income_soft"],
            palette["income"],
        )
    with c3:
        render_kpi_card(
            "Savings Rate",
            f"{kpis['savings_rate']:.2f}%",
            "Target benchmark: ≥ 20%",
            "%",
            palette["primary_soft"],
            palette["primary"],
        )
    with c4:
        render_kpi_card(
            "Volatility (Std Dev)",
            format_currency(float(np.std(summary_df["savings"].to_numpy(dtype=float))) if not summary_df.empty else 0.0, currency),
            f"Best: {kpis['best_month']} · Low: {kpis['worst_month']}",
            "σ",
            palette["amber_soft"],
            palette["amber"],
        )

    st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)

    if summary_df.empty:
        st.info("No data available for the selected reporting period.")
        return

    left, right = st.columns(2)
    with left:
        colors = [palette["income"] if v >= 0 else palette["expense"] for v in summary_df["savings"]]
        fig_bar = go.Figure(go.Bar(
            x=summary_df["month"],
            y=summary_df["savings"],
            marker_color=colors,
            hovertemplate=f"<b>%{{x}}</b><br>Savings: {currency}%{{y:,.2f}}<extra></extra>",
        ))
        style_plotly(fig_bar, palette, height=330, title="Monthly Savings Comparison")
        st.plotly_chart(fig_bar, width='stretch')

    with right:
        fig_rate = go.Figure(go.Scatter(
            x=summary_df["month"],
            y=summary_df["savings_rate"],
            mode="lines+markers",
            name="Savings Rate (%)",
            line=dict(color=palette["income"], width=3),
            marker=dict(size=8),
            fill="tozeroy",
            fillcolor=palette["income_soft"],
            hovertemplate="<b>%{x}</b><br>Rate: %{y:.2f}%<extra></extra>",
        ))
        fig_rate.add_hline(
            y=20.0,
            line_dash="dash",
            line_color=palette["amber"],
            annotation_text="20% Benchmark",
            annotation_position="top left",
            annotation_font=dict(color=palette["amber"], size=11),
        )
        style_plotly(fig_rate, palette, height=330, title="Monthly Savings Rate (%)")
        st.plotly_chart(fig_rate, width='stretch')

    # Cumulative savings chart + table
    fig_cum = go.Figure(go.Scatter(
        x=summary_df["month"],
        y=summary_df["cumulative_savings"],
        mode="lines+markers",
        name="Cumulative Savings",
        line=dict(color=palette["primary"], width=3),
        fill="tozeroy",
        fillcolor=palette["primary_soft"],
        hovertemplate=f"<b>%{{x}}</b><br>Cumulative: {currency}%{{y:,.2f}}<extra></extra>",
    ))
    style_plotly(fig_cum, palette, height=280, title="Cumulative Savings Growth (Prefix Sum Vector)")
    st.plotly_chart(fig_cum, width='stretch')

    st.markdown("#### Month-by-Month Savings Table")
    display_df = summary_df[["month", "income", "expenses", "savings", "savings_rate", "cumulative_savings"]].copy()
    st.dataframe(
        display_df.rename(columns={
            "month": "Month",
            "income": f"Income ({currency})",
            "expenses": f"Expenses ({currency})",
            "savings": f"Savings ({currency})",
            "savings_rate": "Savings Rate (%)",
            "cumulative_savings": f"Cumulative ({currency})",
        }),
        width='stretch',
        hide_index=True,
    )
