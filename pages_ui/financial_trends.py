"""Page 6: Financial Trends — Growth Analysis & OLS Linear Algebra Forecasting."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.data_manager import build_monthly_summary, format_currency
from core.linear_algebra import ndarray_to_latex, ols_trend_regression
from core.theme import render_hero, render_kpi_card, style_plotly


def render_financial_trends(summary_df: pd.DataFrame, palette: dict, currency: str) -> None:
    """Render Financial Trends & Future Savings Estimation page."""
    render_hero(
        badge="TREND & FORECASTING ENGINE",
        title="Financial Trends & Future Savings Estimation",
        description=(
            "Analyze month-over-month income and expense growth rates, compare spending velocity, "
            "and project future savings using Linear Algebra Ordinary Least Squares (Normal Equations)."
        ),
    )

    if summary_df.empty or len(summary_df) < 2:
        st.info("At least 2 months of financial data are needed to compute trends and forecasts.")
        return

    forecast_months = st.slider("Forecast Horizon (months ahead)", min_value=1, max_value=12, value=6)

    inc_arr = summary_df["income"].to_numpy(dtype=float)
    exp_arr = summary_df["expenses"].to_numpy(dtype=float)
    sav_arr = summary_df["savings"].to_numpy(dtype=float)

    avg_inc_growth = float(np.mean(summary_df["income_growth_pct"].iloc[1:]))
    avg_exp_growth = float(np.mean(summary_df["expense_growth_pct"].iloc[1:]))
    reg = ols_trend_regression(sav_arr, forecast_periods=forecast_months)
    projected_total = float(np.sum(reg.future_y))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Avg Income Growth",
            f"{avg_inc_growth:+.2f}%",
            "Month-over-month average",
            "↗",
            palette["income_soft"],
            palette["income"],
        )
    with c2:
        render_kpi_card(
            "Avg Expense Growth",
            f"{avg_exp_growth:+.2f}%",
            "Month-over-month average",
            "↘",
            palette["expense_soft"],
            palette["expense"],
        )
    with c3:
        render_kpi_card(
            "Trend Slope (m)",
            f"{currency}{reg.slope:+,.2f}",
            f"Model fit R² = {reg.r_squared:.3f}",
            "θ",
            palette["primary_soft"],
            palette["primary"],
        )
    with c4:
        render_kpi_card(
            f"Next {forecast_months} Mo Est. Savings",
            format_currency(projected_total, currency),
            "Projected via OLS regression",
            "★",
            palette["amber_soft"],
            palette["amber"],
        )

    st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)

    # Forecast Chart
    future_labels = [f"F+{i}" for i in range(1, forecast_months + 1)]
    hist_labels = summary_df["month"].tolist()

    fig_fc = go.Figure()
    fig_fc.add_trace(go.Scatter(
        x=hist_labels,
        y=sav_arr,
        mode="lines+markers",
        name="Actual Savings",
        line=dict(color=palette["savings"], width=3),
        marker=dict(size=8),
        hovertemplate=f"<b>%{{x}}</b><br>Actual: {currency}%{{y:,.2f}}<extra></extra>",
    ))
    fig_fc.add_trace(go.Scatter(
        x=hist_labels,
        y=reg.fitted_y,
        mode="lines",
        name="Linear Trend Line",
        line=dict(color=palette["amber"], width=2, dash="dash"),
        hovertemplate=f"<b>%{{x}}</b><br>Trend: {currency}%{{y:,.2f}}<extra></extra>",
    ))
    fig_fc.add_trace(go.Scatter(
        x=[hist_labels[-1]] + future_labels,
        y=[float(reg.fitted_y[-1])] + reg.future_y.tolist(),
        mode="lines+markers",
        name="Forecasted Savings",
        line=dict(color=palette["income"], width=3, dash="dot"),
        marker=dict(size=7, symbol="diamond"),
        hovertemplate=f"<b>%{{x}}</b><br>Projected: {currency}%{{y:,.2f}}<extra></extra>",
    ))
    style_plotly(fig_fc, palette, height=360, title="Savings Trend & Future Savings Projection")
    st.plotly_chart(fig_fc, width='stretch')

    # Income vs Expense Growth Rates
    left, right = st.columns(2)
    with left:
        fig_g = go.Figure()
        fig_g.add_trace(go.Bar(
            x=summary_df["month"].iloc[1:],
            y=summary_df["income_growth_pct"].iloc[1:],
            name="Income Growth (%)",
            marker_color=palette["income"],
        ))
        fig_g.add_trace(go.Bar(
            x=summary_df["month"].iloc[1:],
            y=summary_df["expense_growth_pct"].iloc[1:],
            name="Expense Growth (%)",
            marker_color=palette["expense"],
        ))
        fig_g.update_layout(barmode="group")
        style_plotly(fig_g, palette, height=310, title="MoM Growth Comparison (%)")
        st.plotly_chart(fig_g, width='stretch')

    with right:
        fig_lines = go.Figure()
        fig_lines.add_trace(go.Scatter(
            x=summary_df["month"], y=inc_arr, name="Income",
            mode="lines+markers", line=dict(color=palette["income"], width=2.5),
        ))
        fig_lines.add_trace(go.Scatter(
            x=summary_df["month"], y=exp_arr, name="Expenses",
            mode="lines+markers", line=dict(color=palette["expense"], width=2.5),
        ))
        style_plotly(fig_lines, palette, height=310, title="Income vs Expenses Velocity")
        st.plotly_chart(fig_lines, width='stretch')

    # Math Explanation Card
    with st.expander("📐 View Linear Algebra Derivation: Normal Equations (OLS)", expanded=False):
        st.markdown(
            "To fit the best-fit savings trend line $\\hat{y} = \\theta_0 + \\theta_1 x$, we solve the **Normal Equations**:"
        )
        st.latex(r"\boldsymbol{\theta} = (X^T X)^{-1} X^T \mathbf{y}")
        d1, d2, d3 = st.columns(3)
        with d1:
            st.markdown("**`XᵀX` Matrix**")
            st.latex(ndarray_to_latex(reg.xtx, 1))
        with d2:
            st.markdown("**`Xᵀy` Vector**")
            st.latex(ndarray_to_latex(reg.xty, 1))
        with d3:
            st.markdown("**Solved `θ = [intercept, slope]`**")
            st.latex(ndarray_to_latex(np.array([reg.intercept, reg.slope]), 2))

    # Forecast table
    fc_df = pd.DataFrame({
        "Projected Month": future_labels,
        "Period Index (x)": [int(x) for x in reg.future_x],
        f"Estimated Savings ({currency})": np.round(reg.future_y, 2),
        f"Cumulative Est. ({currency})": np.round(np.cumsum(reg.future_y), 2),
    })
    st.markdown("#### Future Savings Projection Table")
    st.dataframe(fc_df, width='stretch', hide_index=True)
