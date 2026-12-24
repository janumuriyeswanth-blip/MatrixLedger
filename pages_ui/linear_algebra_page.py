"""Page 5: Linear Algebra Lab — Interactive Matrix Operations on Real Financial Data."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from core.data_manager import EXPENSE_CATEGORIES, INCOME_CATEGORIES, format_currency
from core.linear_algebra import (
    build_financial_matrices,
    matrix_add,
    matrix_multiply,
    matrix_subtract,
    ndarray_to_latex,
    scalar_multiply,
    solve_linear_system,
)
from core.theme import render_hero


def _plot_matrix_heatmap(
    matrix: np.ndarray,
    row_labels: list[str],
    col_labels: list[str],
    title: str,
    theme: str,
    fmt: str = ",.0f",
    cmap: str = "Blues",
) -> plt.Figure:
    """Render a crisp, publication-quality Matplotlib heatmap for any matrix."""
    is_dark = theme == "dark"
    bg = "#111827" if is_dark else "#FFFFFF"
    fg = "#F8FAFC" if is_dark else "#0F172A"
    muted = "#94A3B8" if is_dark else "#64748B"

    fig, ax = plt.subplots(figsize=(max(5.5, len(col_labels) * 1.15), max(2.6, len(row_labels) * 0.42 + 1.1)))
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)

    im = ax.imshow(matrix, aspect="auto", cmap=cmap)
    ax.set_xticks(np.arange(len(col_labels)))
    ax.set_yticks(np.arange(len(row_labels)))
    ax.set_xticklabels(col_labels, color=fg, fontsize=9, fontweight="bold")
    ax.set_yticklabels(row_labels, color=fg, fontsize=9, fontweight="bold")
    ax.tick_params(top=False, bottom=True, labeltop=False, labelbottom=True, length=0)

    # Subtle white gridlines between cells
    for spine in ax.spines.values():
        spine.set_visible(False)

    vmin, vmax = float(np.min(matrix)), float(np.max(matrix))
    mid = (vmin + vmax) / 2.0 if vmax > vmin else vmin

    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]):
            val = matrix[i, j]
            text_color = "#FFFFFF" if val > mid else "#0F172A"
            if is_dark and cmap in ("Blues", "Greens", "Purples"):
                text_color = "#0F172A" if val > mid else "#F8FAFC"
            ax.text(j, i, format(val, fmt), ha="center", va="center", color=text_color, fontsize=8.5, fontweight="bold")

    ax.set_title(title, color=fg, fontsize=11, fontweight="bold", pad=12)
    cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.03)
    cbar.ax.tick_params(colors=muted, labelsize=8)
    cbar.outline.set_visible(False)
    fig.tight_layout()
    return fig


def render_linear_algebra(summary_df: pd.DataFrame, palette: dict, currency: str) -> None:
    """Render the Linear Algebra interactive mathematics laboratory."""
    theme = st.session_state.theme
    render_hero(
        badge="MATHEMATICS ENGINE · NUMPY",
        title="Linear Algebra Operations on Financial Data",
        description=(
            "See how matrices, vectors, and systems of linear equations model real-world "
            "financial planning. Every calculation below uses your live dataset via NumPy."
        ),
    )

    if summary_df.empty:
        st.info("Please add financial data or select a non-empty reporting period to run matrix operations.")
        return

    mats = build_financial_matrices(summary_df)
    months = mats["months"]
    summary_mat = mats["summary_matrix"]      # n x 3: [Income, Expenses, Savings]
    inc_mat = mats["income_matrix"]           # n x 3: [Salary, Freelance, Other]
    exp_mat = mats["expense_matrix"]          # n x 6: [Food..Other]

    tabs = st.tabs([
        "📐 Matrix Representation",
        "➕ Addition (A + B)",
        "➖ Subtraction (A − B)",
        "✖️ Multiplication (A × B)",
        "🔢 Scalar (k · A)",
        "🧮 Linear Equations (Ax = b)",
    ])

    # ------------------------------------------------------------------
    # TAB 1: Matrix Representation
    # ------------------------------------------------------------------
    with tabs[0]:
        st.markdown("### Representing Monthly Finances as Matrices")
        st.markdown(
            "Each row represents a **month**, and each column represents a **financial variable**. "
            "This turns tabular accounting records into structured vectors and matrices that computers can process rapidly."
        )
        st.latex(r"\mathbf{s} = \mathbf{i} - \mathbf{e}, \qquad \mathbf{M} = \begin{bmatrix} \mathbf{i} & \mathbf{e} & \mathbf{s} \end{bmatrix} \in \mathbb{R}^{" + str(len(months)) + r" \times 3}")

        left, right = st.columns([1.2, 1.0])
        with left:
            st.markdown(f"**Summary Matrix `M`** (Shape: `{summary_mat.shape[0]} × {summary_mat.shape[1]}`)")
            m_df = pd.DataFrame(summary_mat, index=months, columns=["Income", "Expenses", "Savings"])
            st.dataframe(m_df.style.format(f"{currency}{{:,.2f}}"), width='stretch')
        with right:
            fig_m = _plot_matrix_heatmap(
                summary_mat, months, ["Income", "Expenses", "Savings"],
                "Financial Summary Matrix M", theme, cmap="Blues",
            )
            st.pyplot(fig_m, width='stretch')
            plt.close(fig_m)

        st.markdown("#### Categorized Expense Matrix `E`")
        st.caption(f"Shape: `{exp_mat.shape[0]} × {exp_mat.shape[1]}` — Columns: {', '.join(EXPENSE_CATEGORIES)}")
        fig_e = _plot_matrix_heatmap(
            exp_mat, months, EXPENSE_CATEGORIES,
            "Expense Category Matrix E", theme, cmap="Reds",
        )
        st.pyplot(fig_e, width='stretch')
        plt.close(fig_e)

    # ------------------------------------------------------------------
    # TAB 2: Matrix Addition
    # ------------------------------------------------------------------
    with tabs[1]:
        st.markdown("### Matrix Addition: Combining Period Budgets (`C = A + B`)")
        st.markdown(
            "Matrix addition adds corresponding elements from two matrices of identical dimensions. "
            "In finance, this is ideal for **adding a bonus/adjustment matrix or combining two periods**."
        )
        st.latex(r"C_{ij} = A_{ij} + B_{ij} \qquad (\text{requires } \dim(A) = \dim(B))")

        half = max(1, len(months) // 2)
        n_rows = min(3, half)
        A = exp_mat[:n_rows, :3]  # First n months, [Food, Education, Travel]
        row_labels_A = months[:n_rows]
        col_labels_A = EXPENSE_CATEGORIES[:3]

        bonus_val = st.slider(
            f"Projected Extra Allocation per Category ({currency})",
            min_value=0, max_value=500, value=100, step=25,
        )
        B = np.full_like(A, float(bonus_val))
        C = matrix_add(A, B)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**Matrix A** (Actual Expenses)")
            st.latex(r"A = " + ndarray_to_latex(A, 0))
            st.caption(f"Rows: {', '.join(row_labels_A)} | Cols: {', '.join(col_labels_A)}")
        with c2:
            st.markdown("**Matrix B** (Budget Buffer)")
            st.latex(r"B = " + ndarray_to_latex(B, 0))
        with c3:
            st.markdown("**Result C = A + B**")
            st.latex(r"C = " + ndarray_to_latex(C, 0))

        st.success(
            f"**Step-by-step check (top-left element `C[0,0]`):** "
            f"`{A[0,0]:,.0f} + {B[0,0]:,.0f} = {C[0,0]:,.0f}` ({row_labels_A[0]} {col_labels_A[0]})."
        )

    # ------------------------------------------------------------------
    # TAB 3: Matrix Subtraction
    # ------------------------------------------------------------------
    with tabs[2]:
        st.markdown("### Matrix Subtraction: Savings Vector & Budget Variance (`S = I − E`)")
        st.markdown(
            "Matrix subtraction computes element-wise differences. Our core financial equation "
            "**Savings = Income − Expenses** is literally vector/matrix subtraction!"
        )
        st.latex(r"\mathbf{s} = \mathbf{i} - \mathbf{e}, \qquad s_t = i_t - e_t \quad \forall t \in \{1, \dots, n\}")

        show_n = min(6, len(months))
        i_sub = mats["income_vector"][:show_n].reshape(-1, 1)
        e_sub = mats["expense_vector"][:show_n].reshape(-1, 1)
        s_sub = matrix_subtract(i_sub, e_sub)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"**Income Vector `i`** (first {show_n} mo)")
            st.latex(r"\mathbf{i} = " + ndarray_to_latex(i_sub, 0))
        with c2:
            st.markdown(f"**Expense Vector `e`** (first {show_n} mo)")
            st.latex(r"\mathbf{e} = " + ndarray_to_latex(e_sub, 0))
        with c3:
            st.markdown("**Savings Vector `s = i − e`**")
            st.latex(r"\mathbf{s} = " + ndarray_to_latex(s_sub, 0))

        st.markdown("#### Element-by-Element Calculation Table")
        step_df = pd.DataFrame({
            "Month": months[:show_n],
            f"Income ({currency})": i_sub.ravel(),
            "Operator": ["−"] * show_n,
            f"Expenses ({currency})": e_sub.ravel(),
            "Equals": ["="] * show_n,
            f"Savings ({currency})": s_sub.ravel(),
        })
        st.dataframe(step_df, width='stretch', hide_index=True)

    # ------------------------------------------------------------------
    # TAB 4: Matrix Multiplication
    # ------------------------------------------------------------------
    with tabs[3]:
        st.markdown("### Matrix Multiplication: Weighted Spending & Net Retention (`C = A × W`)")
        st.markdown(
            "Matrix multiplication computes **dot products** between rows of `A` and columns of `W`. "
            "Here we multiply your **Income Source Matrix `I`** (`n × 3`) by a **Net-After-Tax & Allocation Matrix `W`** (`3 × 2`) "
            "to compute exact monthly **Estimated Tax** and **Net Take-Home Pay** in one operation!"
        )
        st.latex(r"C = I \cdot W, \qquad C_{ij} = \sum_{k=1}^{3} I_{ik} W_{kj}")

        col_t1, col_t2, col_t3 = st.columns(3)
        with col_t1:
            tax_salary = st.slider("Salary Tax Rate (%)", 0, 40, 15) / 100.0
        with col_t2:
            tax_freelance = st.slider("Freelance Tax Rate (%)", 0, 40, 20) / 100.0
        with col_t3:
            tax_other = st.slider("Other Income Tax Rate (%)", 0, 40, 10) / 100.0

        W = np.array([
            [tax_salary, 1.0 - tax_salary],
            [tax_freelance, 1.0 - tax_freelance],
            [tax_other, 1.0 - tax_other],
        ])
        show_n = min(6, len(months))
        I_sub = inc_mat[:show_n, :]
        result = matrix_multiply(I_sub, W)

        mc1, mc2, mc3 = st.columns([1.2, 0.9, 1.1])
        with mc1:
            st.markdown(f"**Income Matrix `I`** (`{show_n} × 3`)")
            st.latex(r"I = " + ndarray_to_latex(I_sub, 0))
            st.caption("Columns: Salary, Freelance, Other")
        with mc2:
            st.markdown("**Weight Matrix `W`** (`3 × 2`)")
            st.latex(r"W = " + ndarray_to_latex(W, 2))
            st.caption("Cols: Tax Rate, Net Retention")
        with mc3:
            st.markdown(f"**Result `C = I × W`** (`{show_n} × 2`)")
            st.latex(r"C = " + ndarray_to_latex(result, 0))
            st.caption("Cols: Est. Tax, Net Income")

        # Step-by-step dot product for first month
        s0, f0, o0 = I_sub[0, 0], I_sub[0, 1], I_sub[0, 2]
        st.info(
            f"**Dot Product Breakdown for {months[0]} Net Income (`C[0,1]`):**  \n"
            f"`({s0:,.0f} × {W[0,1]:.2f}) + ({f0:,.0f} × {W[1,1]:.2f}) + ({o0:,.0f} × {W[2,1]:.2f}) = "
            f"{currency}{result[0,1]:,.2f}`"
        )

    # ------------------------------------------------------------------
    # TAB 5: Scalar Multiplication
    # ------------------------------------------------------------------
    with tabs[4]:
        st.markdown("### Scalar Multiplication: Inflation & Budget Scaling (`k · A`)")
        st.markdown(
            "Multiplying a matrix by a single number (**scalar `k`**) scales every entry proportionally. "
            "Use this to simulate **inflation**, **salary raises**, or **cost-reduction scenarios**."
        )
        st.latex(r"(k \cdot A)_{ij} = k \times A_{ij}")

        k = st.slider("Scaling Factor `k` (e.g., 1.10 = +10% inflation, 0.85 = −15% cut)", 0.50, 2.00, 1.10, 0.05)
        pct_change = (k - 1.0) * 100.0
        direction_lbl = f"+{pct_change:.0f}% increase" if pct_change >= 0 else f"{pct_change:.0f}% decrease"

        show_n = min(6, len(months))
        base_E = exp_mat[:show_n, :]
        scaled_E = scalar_multiply(k, base_E)

        total_base = float(np.sum(base_E))
        total_scaled = float(np.sum(scaled_E))
        diff = total_scaled - total_base

        m1, m2, m3 = st.columns(3)
        m1.metric("Original Total (subset)", format_currency(total_base, currency))
        m2.metric(f"Scaled Total (k = {k:.2f})", format_currency(total_scaled, currency), delta=f"{diff:+,.2f}")
        m3.metric("Scenario Impact", direction_lbl)

        col_a, col_b = st.columns(2)
        with col_a:
            fig1 = _plot_matrix_heatmap(base_E, months[:show_n], EXPENSE_CATEGORIES, "Original Expense Matrix E", theme, cmap="Blues")
            st.pyplot(fig1, width='stretch')
            plt.close(fig1)
        with col_b:
            fig2 = _plot_matrix_heatmap(scaled_E, months[:show_n], EXPENSE_CATEGORIES, f"Scaled Matrix ({k:.2f} · E)", theme, cmap="Purples")
            st.pyplot(fig2, width='stretch')
            plt.close(fig2)

    # ------------------------------------------------------------------
    # TAB 6: Linear Equations (Ax = b)
    # ------------------------------------------------------------------
    with tabs[5]:
        st.markdown("### Solving Systems of Linear Equations (`Ax = b`)")
        st.markdown(
            "Suppose you split a **total annual/monthly budget** across **two investment funds** or want to solve "
            "a **2×2 financial allocation problem** where total amount and expected return are known."
        )
        st.latex(r"A\mathbf{x} = \mathbf{b} \implies \mathbf{x} = A^{-1}\mathbf{b} \quad (\text{when } \det(A) \neq 0)")

        default_savings = max(1000.0, float(np.sum(mats["savings_vector"])))
        preset = st.radio(
            "Choose a real-world financial equation scenario:",
            ["Investment Split (2×2)", "Custom 2×2 System"],
            horizontal=True,
        )

        if preset == "Investment Split (2×2)":
            c1, c2, c3 = st.columns(3)
            with c1:
                total_invest = st.number_input(f"Total to Invest ({currency})", min_value=100.0, value=round(default_savings, 0), step=500.0)
            with c2:
                r1 = st.number_input("Safe Fund Return (%)", min_value=0.1, max_value=30.0, value=5.0, step=0.5) / 100.0
                r2 = st.number_input("Growth Fund Return (%)", min_value=0.1, max_value=30.0, value=10.0, step=0.5) / 100.0
            with c3:
                default_target = round(total_invest * ((r1 + r2) / 2.0), 2)
                target_return = st.number_input(f"Target Annual Return ({currency})", min_value=0.0, value=default_target, step=100.0)

            A = np.array([[1.0, 1.0], [r1, r2]])
            b = np.array([total_invest, target_return])
            st.markdown(
                f"- **Equation 1 (Total Capital):** `x₁ + x₂ = {total_invest:,.2f}`\n"
                f"- **Equation 2 (Target Return):** `{r1:.2f}·x₁ + {r2:.2f}·x₂ = {target_return:,.2f}`"
            )
            labels = ["Safe Fund (x₁)", "Growth Fund (x₂)"]
        else:
            st.markdown("Enter coefficients for `a₁₁x₁ + a₁₂x₂ = b₁` and `a₂₁x₁ + a₂₂x₂ = b₂`:")
            g1, g2, g3 = st.columns(3)
            with g1:
                a11 = st.number_input("a₁₁", value=2.0)
                a21 = st.number_input("a₂₁", value=1.0)
            with g2:
                a12 = st.number_input("a₁₂", value=1.0)
                a22 = st.number_input("a₂₂", value=3.0)
            with g3:
                b1 = st.number_input("b₁", value=5000.0)
                b2 = st.number_input("b₂", value=8500.0)
            A = np.array([[a11, a12], [a21, a22]])
            b = np.array([b1, b2])
            labels = ["x₁", "x₂"]

        res = solve_linear_system(A, b)

        eq1, eq2, eq3 = st.columns(3)
        with eq1:
            st.markdown("**Coefficient Matrix `A`**")
            st.latex(r"A = " + ndarray_to_latex(res.A, 2))
            st.caption(f"Determinant: `det(A) = {res.determinant:.4f}`")
        with eq2:
            st.markdown("**Constants Vector `b`**")
            st.latex(r"\mathbf{b} = " + ndarray_to_latex(res.b, 2))
        with eq3:
            if res.is_singular:
                st.error(res.message)
            else:
                st.markdown("**Solution Vector `x`**")
                st.latex(r"\mathbf{x} = " + ndarray_to_latex(res.solution, 2))
                st.caption(f"Residual `||Ax − b||` = `{res.residual_norm:.2e}`")

        if not res.is_singular and res.solution is not None:
            st.markdown("#### Step-by-Step Inverse Matrix Solution")
            st.latex(r"A^{-1} = " + ndarray_to_latex(res.inverse_A, 3) + r", \qquad \mathbf{x} = A^{-1}\mathbf{b} = " + ndarray_to_latex(res.solution, 2))
            s_c1, s_c2 = st.columns(2)
            s_c1.metric(labels[0], format_currency(float(res.solution[0]), currency))
            s_c2.metric(labels[1], format_currency(float(res.solution[1]), currency))
            if preset == "Investment Split (2×2)" and np.any(res.solution < 0):
                st.warning("One allocation is negative because the target return lies outside the range between the two fund rates.")
