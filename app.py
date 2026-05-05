"""Flask website for a Personal Expense Tracker using Python, SQL, SQLite, Pandas, and Matplotlib."""

from __future__ import annotations

import csv
import io
from datetime import date, datetime
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask, Response, flash, redirect, render_template, request, send_file, url_for

from database import DB_PATH, get_connection, init_db, run_action, run_query

app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-secret-key"

BASE_DIR = Path(__file__).resolve().parent
CHART_DIR = BASE_DIR / "static" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other Income"]
EXPENSE_CATEGORIES = [
    "Food",
    "Rent",
    "Groceries",
    "Transport",
    "Shopping",
    "Bills",
    "Health",
    "Education",
    "Entertainment",
    "Travel",
    "Savings",
    "Other Expense",
]
PAYMENT_METHODS = ["Cash", "UPI", "Debit Card", "Credit Card", "Bank Transfer", "Wallet", "Other"]


@app.before_request
def setup_database() -> None:
    init_db()


def money(value: float | int | None) -> str:
    """Format value as Indian rupees."""
    value = float(value or 0)
    return f"₹{value:,.2f}"


app.jinja_env.filters["money"] = money


def validate_transaction(form: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    """Validate and normalize transaction form data."""
    transaction_date = form.get("transaction_date", "").strip()
    transaction_type = form.get("transaction_type", "").strip().lower()
    category = form.get("category", "").strip()
    description = form.get("description", "").strip()
    payment_method = form.get("payment_method", "Cash").strip() or "Cash"
    amount_text = form.get("amount", "").strip()

    if transaction_type not in {"income", "expense"}:
        return None, "Please choose a valid transaction type."

    try:
        datetime.strptime(transaction_date, "%Y-%m-%d")
    except ValueError:
        return None, "Please enter a valid date."

    try:
        amount = float(amount_text)
        if amount <= 0:
            raise ValueError
    except ValueError:
        return None, "Amount must be a positive number."

    if not category:
        return None, "Category is required."

    return {
        "transaction_date": transaction_date,
        "transaction_type": transaction_type,
        "category": category,
        "description": description,
        "amount": amount,
        "payment_method": payment_method,
    }, None


def build_where_clause(args: dict[str, Any]) -> tuple[str, list[Any]]:
    """Build SQL WHERE clause for dashboard filters."""
    where = []
    params: list[Any] = []

    month = args.get("month", "").strip()
    transaction_type = args.get("type", "").strip().lower()
    category = args.get("category", "").strip()
    search = args.get("search", "").strip()

    if month:
        where.append("substr(transaction_date, 1, 7) = ?")
        params.append(month)

    if transaction_type in {"income", "expense"}:
        where.append("transaction_type = ?")
        params.append(transaction_type)

    if category:
        where.append("category = ?")
        params.append(category)

    if search:
        where.append("(description LIKE ? OR category LIKE ? OR payment_method LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

    if not where:
        return "", params
    return "WHERE " + " AND ".join(where), params


def load_dataframe() -> pd.DataFrame:
    """Load all transactions into a Pandas DataFrame."""
    init_db()
    with get_connection() as conn:
        df = pd.read_sql_query(
            """
            SELECT id, transaction_date, transaction_type, category, description,
                   amount, payment_method, created_at, updated_at
            FROM transactions
            ORDER BY transaction_date DESC, id DESC
            """,
            conn,
        )

    if df.empty:
        return df

    df["transaction_date"] = pd.to_datetime(df["transaction_date"])
    df["month"] = df["transaction_date"].dt.to_period("M").astype(str)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    return df


def create_charts(df: pd.DataFrame) -> dict[str, str | None]:
    """Create Matplotlib charts and return static paths for templates."""
    for file in CHART_DIR.glob("*.png"):
        file.unlink(missing_ok=True)

    charts: dict[str, str | None] = {
        "category_expense": None,
        "monthly_flow": None,
        "expense_trend": None,
    }

    if df.empty:
        return charts

    expenses = df[df["transaction_type"] == "expense"].copy()

    if not expenses.empty:
        category_sum = expenses.groupby("category", as_index=True)["amount"].sum().sort_values(ascending=False)
        plt.figure(figsize=(9, 5))
        category_sum.plot(kind="bar")
        plt.title("Expense by Category")
        plt.xlabel("Category")
        plt.ylabel("Amount")
        plt.xticks(rotation=35, ha="right")
        plt.tight_layout()
        category_file = CHART_DIR / "category_expense.png"
        plt.savefig(category_file)
        plt.close()
        charts["category_expense"] = "charts/category_expense.png"

        expense_trend = expenses.groupby("month", as_index=True)["amount"].sum().sort_index()
        plt.figure(figsize=(9, 5))
        expense_trend.plot(kind="line", marker="o")
        plt.title("Monthly Expense Trend")
        plt.xlabel("Month")
        plt.ylabel("Expense")
        plt.xticks(rotation=30)
        plt.tight_layout()
        trend_file = CHART_DIR / "expense_trend.png"
        plt.savefig(trend_file)
        plt.close()
        charts["expense_trend"] = "charts/expense_trend.png"

    monthly = df.pivot_table(
        index="month",
        columns="transaction_type",
        values="amount",
        aggfunc="sum",
        fill_value=0,
    ).sort_index()

    if not monthly.empty:
        for column in ["income", "expense"]:
            if column not in monthly.columns:
                monthly[column] = 0
        monthly[["income", "expense"]].plot(kind="bar", figsize=(9, 5))
        plt.title("Monthly Income vs Expense")
        plt.xlabel("Month")
        plt.ylabel("Amount")
        plt.xticks(rotation=30)
        plt.tight_layout()
        monthly_file = CHART_DIR / "monthly_flow.png"
        plt.savefig(monthly_file)
        plt.close()
        charts["monthly_flow"] = "charts/monthly_flow.png"

    return charts


def get_summary_cards(df: pd.DataFrame) -> dict[str, float]:
    if df.empty:
        return {"income": 0, "expense": 0, "balance": 0, "transactions": 0}

    total_income = df.loc[df["transaction_type"] == "income", "amount"].sum()
    total_expense = df.loc[df["transaction_type"] == "expense", "amount"].sum()
    return {
        "income": float(total_income),
        "expense": float(total_expense),
        "balance": float(total_income - total_expense),
        "transactions": int(len(df)),
    }


@app.route("/")
def dashboard() -> str:
    where_clause, params = build_where_clause(request.args)
    transactions = run_query(
        f"""
        SELECT * FROM transactions
        {where_clause}
        ORDER BY transaction_date DESC, id DESC
        LIMIT 100
        """,
        params,
    )

    df = load_dataframe()
    if request.args.get("month"):
        df = df[df["month"] == request.args.get("month")]

    summary = get_summary_cards(df)
    categories = sorted(set(INCOME_CATEGORIES + EXPENSE_CATEGORIES + [row["category"] for row in transactions]))

    return render_template(
        "dashboard.html",
        transactions=transactions,
        summary=summary,
        categories=categories,
        income_categories=INCOME_CATEGORIES,
        expense_categories=EXPENSE_CATEGORIES,
        payment_methods=PAYMENT_METHODS,
        today=date.today().isoformat(),
        filters=request.args,
    )


@app.route("/add", methods=["POST"])
def add_transaction() -> Response:
    data, error = validate_transaction(request.form)
    if error:
        flash(error, "danger")
        return redirect(url_for("dashboard"))

    assert data is not None
    run_action(
        """
        INSERT INTO transactions
        (transaction_date, transaction_type, category, description, amount, payment_method)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            data["transaction_date"],
            data["transaction_type"],
            data["category"],
            data["description"],
            data["amount"],
            data["payment_method"],
        ),
    )
    flash("Transaction added successfully.", "success")
    return redirect(url_for("dashboard"))


@app.route("/edit/<int:transaction_id>", methods=["GET", "POST"])
def edit_transaction(transaction_id: int) -> str | Response:
    rows = run_query("SELECT * FROM transactions WHERE id = ?", (transaction_id,))
    if not rows:
        flash("Transaction not found.", "danger")
        return redirect(url_for("dashboard"))

    transaction = rows[0]

    if request.method == "POST":
        data, error = validate_transaction(request.form)
        if error:
            flash(error, "danger")
            return redirect(url_for("edit_transaction", transaction_id=transaction_id))

        assert data is not None
        run_action(
            """
            UPDATE transactions
            SET transaction_date = ?, transaction_type = ?, category = ?, description = ?,
                amount = ?, payment_method = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                data["transaction_date"],
                data["transaction_type"],
                data["category"],
                data["description"],
                data["amount"],
                data["payment_method"],
                transaction_id,
            ),
        )
        flash("Transaction updated successfully.", "success")
        return redirect(url_for("dashboard"))

    return render_template(
        "edit.html",
        transaction=transaction,
        income_categories=INCOME_CATEGORIES,
        expense_categories=EXPENSE_CATEGORIES,
        payment_methods=PAYMENT_METHODS,
    )


@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id: int) -> Response:
    run_action("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    flash("Transaction deleted successfully.", "success")
    return redirect(url_for("dashboard"))


@app.route("/analytics")
def analytics() -> str:
    df = load_dataframe()
    selected_month = request.args.get("month", "").strip()
    if selected_month and not df.empty:
        df = df[df["month"] == selected_month]

    summary = get_summary_cards(df)
    charts = create_charts(df)

    monthly_summary: list[dict[str, Any]] = []
    category_summary: list[dict[str, Any]] = []

    if not df.empty:
        monthly = df.pivot_table(
            index="month",
            columns="transaction_type",
            values="amount",
            aggfunc="sum",
            fill_value=0,
        ).reset_index()
        for column in ["income", "expense"]:
            if column not in monthly.columns:
                monthly[column] = 0
        monthly["balance"] = monthly["income"] - monthly["expense"]
        monthly_summary = monthly.sort_values("month", ascending=False).to_dict("records")

        expenses = df[df["transaction_type"] == "expense"]
        if not expenses.empty:
            category = expenses.groupby("category", as_index=False)["amount"].sum()
            category = category.sort_values("amount", ascending=False)
            category_summary = category.to_dict("records")

    months = []
    full_df = load_dataframe()
    if not full_df.empty:
        months = sorted(full_df["month"].unique(), reverse=True)

    return render_template(
        "analytics.html",
        summary=summary,
        charts=charts,
        monthly_summary=monthly_summary,
        category_summary=category_summary,
        months=months,
        selected_month=selected_month,
    )


@app.route("/export")
def export_csv() -> Response:
    rows = run_query("SELECT * FROM transactions ORDER BY transaction_date DESC, id DESC")
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "date", "type", "category", "description", "amount", "payment_method", "created_at", "updated_at"])
    for row in rows:
        writer.writerow([
            row["id"],
            row["transaction_date"],
            row["transaction_type"],
            row["category"],
            row["description"],
            row["amount"],
            row["payment_method"],
            row["created_at"],
            row["updated_at"],
        ])

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=expense_transactions.csv"},
    )


@app.route("/download-db")
def download_db() -> Response:
    init_db()
    return send_file(DB_PATH, as_attachment=True, download_name="expenses.db")


@app.route("/seed")
def seed_data() -> Response:
    sample_transactions = [
        ("2026-05-01", "income", "Salary", "Monthly salary", 45000, "Bank Transfer"),
        ("2026-05-02", "expense", "Rent", "Room rent", 10000, "UPI"),
        ("2026-05-03", "expense", "Food", "Breakfast and lunch", 280, "UPI"),
        ("2026-05-04", "expense", "Transport", "Metro and cab", 450, "UPI"),
        ("2026-05-05", "expense", "Education", "Online course", 799, "Debit Card"),
        ("2026-04-10", "income", "Freelance", "Small website work", 6500, "Bank Transfer"),
        ("2026-04-11", "expense", "Groceries", "Monthly groceries", 3200, "UPI"),
        ("2026-04-12", "expense", "Health", "Gym supplements", 1500, "UPI"),
        ("2026-03-20", "expense", "Shopping", "Shoes", 2200, "Credit Card"),
        ("2026-03-22", "income", "Gift", "Birthday gift", 3000, "Cash"),
    ]

    for item in sample_transactions:
        run_action(
            """
            INSERT INTO transactions
            (transaction_date, transaction_type, category, description, amount, payment_method)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            item,
        )
    flash("Sample data added. You can now test analytics and charts.", "success")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
