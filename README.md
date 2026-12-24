# Financial Data Analysis Using Linear Algebra

A modern, interactive financial analytics web application built with **Python, Streamlit, NumPy, Pandas, Plotly, and Matplotlib**. It demonstrates how Linear Algebra concepts—vectors, matrices, matrix arithmetic, linear equation solving, and ordinary least squares (OLS) regression—can solve real-world personal finance problems.

## Features

1. **Dashboard** — Welcome banner, reporting period selector, 4 KPI cards (Total Income, Total Expenses, Total Savings, Savings Percentage), Income vs Expenses chart, Expense Distribution donut chart, Monthly Savings trajectory, and Smart Financial Insights.
2. **Income Management** — Add, edit, and delete monthly income entries across Salary, Freelance, and Other Income streams with full history and analytics.
3. **Expense Management** — Track and categorize expenses across Food, Education, Travel, Shopping, Healthcare, and Other with full CRUD and category breakdowns.
4. **Savings Analysis** — Monthly/annual savings, savings rate percentage vs 20% benchmark, annual savings goal progress bar, volatility (std dev), and cumulative savings curve.
5. **Linear Algebra Lab** — Interactive mathematical demonstrations using live financial data:
   - Matrix Representation (`M`, `E`) with Matplotlib heatmaps
   - Matrix Addition (`C = A + B`)
   - Matrix Subtraction (`s = i − e`)
   - Matrix Multiplication (`C = I × W` for tax & net retention)
   - Scalar Multiplication (`k · E` for inflation & budget scaling)
   - Linear Equations (`Ax = b` solved with `np.linalg.solve` + singularity check)
6. **Financial Trends** — Month-over-month income/expense growth rates, velocity charts, and future savings forecasting using the OLS Normal Equations $\theta = (X^T X)^{-1} X^T y$.
7. **Reports & Exports** — Monthly statements, annual executive summary, and downloadable CSV exports.

## Core Formulas

- $\text{Savings} = \text{Income} - \text{Expenses}$ (`s = i - e`)
- $\text{Savings Rate} = \frac{\text{Savings}}{\text{Income}} \times 100$
- $\boldsymbol{\theta} = (X^T X)^{-1} X^T \mathbf{y}$ (Linear Trend Regression)

## Running Locally

```bash
# Activate virtual environment
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Launch the Streamlit app
streamlit run app.py
```

## CSV Upload Formats

Upload custom data via the sidebar (`Import / Reset Data`). Supported schemas:
- **Wide monthly matrix CSV:** `month, income_salary, income_freelance, income_other, food, education, travel, shopping, healthcare, other_expense`
- **Simple monthly CSV:** `month, income, expenses`
- **Transaction ledger CSV:** `type, month, category, description, amount`
