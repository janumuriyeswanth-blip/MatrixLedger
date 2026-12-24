"""Main Entry Point: Financial Data Analysis Using Linear Algebra."""

from __future__ import annotations

import streamlit as st

from core.data_manager import (
    build_monthly_summary,
    get_period_months,
    import_csv_data,
    init_session_state,
    reset_to_sample_data,
)
from core.theme import inject_theme_css
from pages_ui.dashboard import render_dashboard
from pages_ui.expense_mgmt import render_expense_management
from pages_ui.financial_trends import render_financial_trends
from pages_ui.income_mgmt import render_income_management
from pages_ui.linear_algebra_page import render_linear_algebra
from pages_ui.reports import render_reports
from pages_ui.savings_analysis import render_savings_analysis

st.set_page_config(
    page_title="Financial Data Analysis Using Linear Algebra",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize persistent state
init_session_state()

NAV_ITEMS = {
    "Dashboard": "📊  Dashboard",
    "Income Management": "💰  Income Management",
    "Expense Management": "🧾  Expense Management",
    "Savings Analysis": "💎  Savings Analysis",
    "Linear Algebra": "📐  Linear Algebra",
    "Financial Trends": "📈  Financial Trends",
    "Reports": "📄  Reports",
}

with st.sidebar:
    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-icon" style="font-size:0.9rem; letter-spacing:0.04em;">ML</div>
            <div>
                <div class="brand-title">MatrixLedger</div>
                <div class="brand-sub">Smart Financial Analytics</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page_key = st.session_state.active_page
    for key, label in NAV_ITEMS.items():
        is_active = (key == page_key)
        if st.button(
            label,
            key=f"nav_btn_{key}",
            type="primary" if is_active else "secondary",
            width="stretch",
        ):
            st.session_state.active_page = key
            st.rerun()

    st.markdown("---")

    # Theme toggle & Currency selector
    col_t, col_c = st.columns([1.2, 1.0])
    with col_t:
        dark_on = st.toggle(
            "Dark mode",
            value=(st.session_state.theme == "dark"),
            key="theme_toggle",
        )
        new_theme = "dark" if dark_on else "light"
        if new_theme != st.session_state.theme:
            st.session_state.theme = new_theme
            st.rerun()
    with col_c:
        currency = st.selectbox(
            "Currency",
            options=["$", "₹", "€", "£"],
            index=["$", "₹", "€", "£"].index(st.session_state.currency),
            label_visibility="collapsed",
            key="currency_select",
        )
        st.session_state.currency = currency

    # Data Upload / Reset Controls
    with st.expander("📂 Import / Reset Data", expanded=False):
        uploaded = st.file_uploader(
            "Upload CSV",
            type=["csv"],
            help="Supports wide 12-month matrix CSV, simple monthly (month, income, expenses), or transaction ledger CSV.",
        )
        if uploaded is not None:
            file_sig = f"{uploaded.name}:{uploaded.size}"
            if st.session_state.get("last_uploaded_sig") != file_sig:
                ok, msg = import_csv_data(uploaded)
                st.session_state.last_uploaded_sig = file_sig
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        if st.button("↺ Reset to Sample Data", width='stretch'):
            reset_to_sample_data()
            st.session_state.last_uploaded_sig = None
            st.success("Restored 12-month sample dataset.")
            st.rerun()

    st.caption(f"Period: **{st.session_state.reporting_period}**")
    st.caption("Built with Python · NumPy · Pandas · Plotly · Matplotlib")

# Apply Light/Dark theme CSS
palette = inject_theme_css(st.session_state.theme)

# Build filtered monthly summary matrix dynamically from session state
selected_months = get_period_months(st.session_state.reporting_period)
summary_df = build_monthly_summary(
    st.session_state.income_df,
    st.session_state.expense_df,
    months=selected_months,
)

# Route to selected page
if page_key == "Dashboard":
    render_dashboard(summary_df, palette, st.session_state.currency)
elif page_key == "Income Management":
    render_income_management(summary_df, palette, st.session_state.currency)
elif page_key == "Expense Management":
    render_expense_management(summary_df, palette, st.session_state.currency)
elif page_key == "Savings Analysis":
    render_savings_analysis(summary_df, palette, st.session_state.currency)
elif page_key == "Linear Algebra":
    render_linear_algebra(summary_df, palette, st.session_state.currency)
elif page_key == "Financial Trends":
    render_financial_trends(summary_df, palette, st.session_state.currency)
elif page_key == "Reports":
    render_reports(summary_df, palette, st.session_state.currency)
