"""NumPy Linear Algebra Engine for Financial Data Analysis.

Demonstrates matrix representation, matrix addition, subtraction, multiplication,
scalar multiplication, linear equation solving (Ax = b), and ordinary least
squares (OLS) trend forecasting using the normal equations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple
import numpy as np
import pandas as pd

from core.data_manager import EXPENSE_CATEGORIES, INCOME_CATEGORIES


@dataclass
class LinearSystemResult:
    """Result container for solving Ax = b."""
    A: np.ndarray
    b: np.ndarray
    determinant: float
    is_singular: bool
    solution: np.ndarray | None
    inverse_A: np.ndarray | None
    residual_norm: float | None
    message: str


@dataclass
class TrendRegressionResult:
    """Result container for OLS linear regression via normal equations."""
    slope: float
    intercept: float
    r_squared: float
    historical_x: np.ndarray
    historical_y: np.ndarray
    fitted_y: np.ndarray
    future_x: np.ndarray
    future_y: np.ndarray
    xtx: np.ndarray
    xty: np.ndarray


def compute_financial_kpis(summary_df: pd.DataFrame) -> dict:
    """Compute core financial KPIs using NumPy vector operations.

    Formulas:
        Savings vector:      s = i - e
        Savings Rate (%):    r = (sum(s) / sum(i)) * 100
    """
    if summary_df.empty:
        return {
            "total_income": 0.0,
            "total_expenses": 0.0,
            "total_savings": 0.0,
            "savings_rate": 0.0,
            "avg_monthly_income": 0.0,
            "avg_monthly_expenses": 0.0,
            "avg_monthly_savings": 0.0,
            "best_month": "—",
            "best_month_savings": 0.0,
            "worst_month": "—",
            "worst_month_savings": 0.0,
            "expense_ratio": 0.0,
        }

    income_vec = summary_df["income"].to_numpy(dtype=float)
    expense_vec = summary_df["expenses"].to_numpy(dtype=float)
    savings_vec = np.subtract(income_vec, expense_vec)  # s = i - e

    total_income = float(np.sum(income_vec))
    total_expenses = float(np.sum(expense_vec))
    total_savings = float(np.sum(savings_vec))
    savings_rate = (total_savings / total_income * 100.0) if total_income > 0 else 0.0
    expense_ratio = (total_expenses / total_income * 100.0) if total_income > 0 else 0.0

    best_idx = int(np.argmax(savings_vec))
    worst_idx = int(np.argmin(savings_vec))

    return {
        "total_income": round(total_income, 2),
        "total_expenses": round(total_expenses, 2),
        "total_savings": round(total_savings, 2),
        "savings_rate": round(savings_rate, 2),
        "avg_monthly_income": round(float(np.mean(income_vec)), 2),
        "avg_monthly_expenses": round(float(np.mean(expense_vec)), 2),
        "avg_monthly_savings": round(float(np.mean(savings_vec)), 2),
        "best_month": str(summary_df.iloc[best_idx]["month"]),
        "best_month_savings": round(float(savings_vec[best_idx]), 2),
        "worst_month": str(summary_df.iloc[worst_idx]["month"]),
        "worst_month_savings": round(float(savings_vec[worst_idx]), 2),
        "expense_ratio": round(expense_ratio, 2),
    }


def build_financial_matrices(summary_df: pd.DataFrame) -> dict:
    """Build structured NumPy matrices from the monthly financial summary."""
    months = summary_df["month"].tolist() if not summary_df.empty else []
    n = len(months)

    # 1. Core Summary Matrix M (n x 3): [Income, Expenses, Savings]
    if n > 0:
        inc_vec = summary_df["income"].to_numpy(dtype=float)
        exp_vec = summary_df["expenses"].to_numpy(dtype=float)
        sav_vec = np.subtract(inc_vec, exp_vec)
        summary_matrix = np.column_stack((inc_vec, exp_vec, sav_vec))
    else:
        inc_vec = np.zeros((0,))
        exp_vec = np.zeros((0,))
        sav_vec = np.zeros((0,))
        summary_matrix = np.zeros((0, 3))

    # 2. Income Source Matrix I (n x 3): [Salary, Freelance, Other Income]
    inc_cols = [f"inc_{s}" for s in INCOME_CATEGORIES]
    income_matrix = (
        summary_df[inc_cols].to_numpy(dtype=float)
        if n > 0 and all(c in summary_df.columns for c in inc_cols)
        else np.zeros((n, len(INCOME_CATEGORIES)))
    )

    # 3. Expense Category Matrix E (n x 6): [Food, Education, Travel, Shopping, Healthcare, Other]
    expense_matrix = (
        summary_df[EXPENSE_CATEGORIES].to_numpy(dtype=float)
        if n > 0 and all(c in summary_df.columns for c in EXPENSE_CATEGORIES)
        else np.zeros((n, len(EXPENSE_CATEGORIES)))
    )

    return {
        "months": months,
        "income_vector": inc_vec,
        "expense_vector": exp_vec,
        "savings_vector": sav_vec,
        "summary_matrix": summary_matrix,
        "income_matrix": income_matrix,
        "expense_matrix": expense_matrix,
        "income_cols": INCOME_CATEGORIES,
        "expense_cols": EXPENSE_CATEGORIES,
    }


def matrix_add(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Compute element-wise matrix addition C = A + B."""
    if A.shape != B.shape:
        raise ValueError(f"Dimension mismatch for addition: {A.shape} vs {B.shape}")
    return np.add(A, B)


def matrix_subtract(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Compute element-wise matrix subtraction C = A - B."""
    if A.shape != B.shape:
        raise ValueError(f"Dimension mismatch for subtraction: {A.shape} vs {B.shape}")
    return np.subtract(A, B)


def matrix_multiply(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Compute standard matrix multiplication C = A @ B."""
    if A.shape[1] != B.shape[0]:
        raise ValueError(f"Incompatible shapes for multiplication: {A.shape} @ {B.shape}")
    return np.matmul(A, B)


def scalar_multiply(scalar: float, A: np.ndarray) -> np.ndarray:
    """Compute scalar multiplication C = k * A."""
    return np.multiply(float(scalar), A)


def solve_linear_system(A: np.ndarray, b: np.ndarray) -> LinearSystemResult:
    """Solve a square linear system A x = b with singularity detection."""
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float).reshape(-1)
    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise ValueError("Coefficient matrix A must be square (n × n).")
    if A.shape[0] != b.shape[0]:
        raise ValueError(f"Dimension mismatch: A is {A.shape}, b has length {b.shape[0]}.")

    det = float(np.linalg.det(A))
    if abs(det) < 1e-10:
        return LinearSystemResult(
            A=A,
            b=b,
            determinant=det,
            is_singular=True,
            solution=None,
            inverse_A=None,
            residual_norm=None,
            message="The matrix A is singular (det(A) ≈ 0), so a unique solution does not exist.",
        )

    inv_A = np.linalg.inv(A)
    x = np.linalg.solve(A, b)
    residual = float(np.linalg.norm(A @ x - b))
    return LinearSystemResult(
        A=A,
        b=b,
        determinant=det,
        is_singular=False,
        solution=x,
        inverse_A=inv_A,
        residual_norm=residual,
        message="Unique solution computed successfully via LU decomposition (np.linalg.solve).",
    )


def ols_trend_regression(
    values: np.ndarray,
    forecast_periods: int = 6,
) -> TrendRegressionResult:
    """Fit a linear trend y = m*x + c using Normal Equations: θ = (XᵀX)⁻¹ Xᵀy."""
    y = np.asarray(values, dtype=float).reshape(-1)
    n = len(y)
    if n < 2:
        x = np.arange(1, n + 1, dtype=float)
        future_x = np.arange(n + 1, n + 1 + forecast_periods, dtype=float)
        val = float(y[0]) if n == 1 else 0.0
        return TrendRegressionResult(
            slope=0.0,
            intercept=val,
            r_squared=0.0,
            historical_x=x,
            historical_y=y,
            fitted_y=y.copy(),
            future_x=future_x,
            future_y=np.full(forecast_periods, val),
            xtx=np.zeros((2, 2)),
            xty=np.zeros((2,)),
        )

    x = np.arange(1, n + 1, dtype=float)
    X = np.column_stack((np.ones(n), x))  # Design matrix [1, x]
    xtx = X.T @ X
    xty = X.T @ y

    theta = np.linalg.solve(xtx, xty)  # [intercept, slope]
    intercept, slope = float(theta[0]), float(theta[1])
    fitted_y = X @ theta

    ss_res = float(np.sum((y - fitted_y) ** 2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0

    future_x = np.arange(n + 1, n + 1 + forecast_periods, dtype=float)
    future_X = np.column_stack((np.ones(forecast_periods), future_x))
    future_y = future_X @ theta

    return TrendRegressionResult(
        slope=round(slope, 4),
        intercept=round(intercept, 4),
        r_squared=round(r_squared, 4),
        historical_x=x,
        historical_y=y,
        fitted_y=fitted_y,
        future_x=future_x,
        future_y=future_y,
        xtx=xtx,
        xty=xty,
    )


def ndarray_to_latex(arr: np.ndarray, precision: int = 2) -> str:
    """Format a 1D or 2D NumPy array into clean LaTeX bmatrix syntax."""
    a = np.asarray(arr, dtype=float)
    if a.ndim == 1:
        a = a.reshape(-1, 1)
    rows = []
    for row in a:
        formatted = " & ".join(f"{val:,.{precision}f}" for val in row)
        rows.append(formatted)
    body = r" \\ ".join(rows)
    return r"\begin{bmatrix} " + body + r" \end{bmatrix}"


def generate_financial_insights(summary_df: pd.DataFrame, currency: str = "$") -> list[dict]:
    """Generate concise, data-backed financial insights for the dashboard."""
    if summary_df.empty:
        return [{
            "tone": "info",
            "title": "No Financial Data",
            "detail": "Add income or expense records or upload a CSV to unlock automated insights.",
        }]

    kpis = compute_financial_kpis(summary_df)
    insights: list[dict] = []

    rate = kpis["savings_rate"]
    if rate >= 40:
        insights.append({
            "tone": "positive",
            "title": "Strong Savings Efficiency",
            "detail": f"Your period savings rate is {rate:.1f}%, significantly above the classic 20% benchmark.",
        })
    elif rate >= 20:
        insights.append({
            "tone": "positive",
            "title": "Healthy Savings Rate",
            "detail": f"You are saving {rate:.1f}% of your income, meeting recommended personal finance targets.",
        })
    elif rate >= 0:
        insights.append({
            "tone": "warning",
            "title": "Moderate Savings Buffer",
            "detail": f"Your savings rate is {rate:.1f}%. Reducing top discretionary categories could lift it above 20%.",
        })
    else:
        insights.append({
            "tone": "negative",
            "title": "Deficit Alert",
            "detail": f"Expenses exceed income by {currency}{abs(kpis['total_savings']):,.2f} ({rate:.1f}% savings rate).",
        })

    # Top expense category
    cat_totals = {c: float(summary_df[c].sum()) for c in EXPENSE_CATEGORIES if c in summary_df.columns}
    if cat_totals and max(cat_totals.values()) > 0:
        top_cat = max(cat_totals, key=cat_totals.get)
        share = cat_totals[top_cat] / kpis["total_expenses"] * 100.0 if kpis["total_expenses"] > 0 else 0.0
        insights.append({
            "tone": "info",
            "title": f"Largest Expense: {top_cat}",
            "detail": f"{top_cat} accounts for {currency}{cat_totals[top_cat]:,.2f} ({share:.1f}% of total spending).",
        })

    # Trend slope via OLS
    if len(summary_df) >= 2:
        reg = ols_trend_regression(summary_df["savings"].to_numpy(dtype=float), forecast_periods=3)
        direction = "upward" if reg.slope >= 0 else "downward"
        tone = "positive" if reg.slope >= 0 else "warning"
        insights.append({
            "tone": tone,
            "title": f"Savings Trend is {direction.title()}",
            "detail": f"Linear regression slope is {currency}{reg.slope:,.2f}/month (R² = {reg.r_squared:.2f}).",
        })

    # Best month highlight
    insights.append({
        "tone": "info",
        "title": f"Peak Savings Month: {kpis['best_month']}",
        "detail": f"Saved {currency}{kpis['best_month_savings']:,.2f} in {kpis['best_month']} vs. {currency}{kpis['worst_month_savings']:,.2f} in {kpis['worst_month']}.",
    })

    return insights
