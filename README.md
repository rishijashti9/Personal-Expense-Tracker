# Personal Expense Tracker using Python and SQL

A working Flask website for recording, updating, deleting, and analyzing income and expense records.

## Tech Stack

- Python
- Flask
- SQL
- SQLite
- Pandas
- Matplotlib
- HTML, CSS, JavaScript

## Features

- Add income and expense records
- Edit existing transactions
- Delete transactions
- Filter transactions by month, type, category, and search text
- SQLite database with SQL CRUD operations
- Category-wise expense tracking
- Monthly income, expense, and balance summaries
- Pandas-powered analysis
- Matplotlib charts
- Export transactions as CSV
- Download SQLite database file
- Sample data route for quick testing

## Project Structure

```text
personal_expense_tracker/
│── app.py
│── database.py
│── requirements.txt
│── README.md
│── .gitignore
│── templates/
│   │── base.html
│   │── dashboard.html
│   │── edit.html
│   └── analytics.html
│── static/
│   │── css/styles.css
│   │── js/main.js
│   └── charts/
└── instance/
    └── expenses.db  # created automatically when you run the app
```

## How to Run

### 1. Open the project folder in VS Code

```bash
cd personal_expense_tracker
```

### 2. Create a virtual environment

Windows PowerShell:

```bash
python -m venv venv
.\venv\Scripts\activate
```

Mac/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the website

```bash
python app.py
```

Open this URL in your browser:

```text
http://127.0.0.1:5000
```

### 5. Add sample data

Click **Add Sample Data** on the dashboard or open:

```text
http://127.0.0.1:5000/seed
```

Then go to:

```text
http://127.0.0.1:5000/analytics
```

## SQL Table Used

```sql
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_date TEXT NOT NULL,
    transaction_type TEXT NOT NULL CHECK(transaction_type IN ('income', 'expense')),
    category TEXT NOT NULL,
    description TEXT,
    amount REAL NOT NULL CHECK(amount > 0),
    payment_method TEXT DEFAULT 'Cash',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

## CRUD Operations Practiced

### Create

```sql
INSERT INTO transactions
(transaction_date, transaction_type, category, description, amount, payment_method)
VALUES (?, ?, ?, ?, ?, ?);
```

### Read

```sql
SELECT * FROM transactions
ORDER BY transaction_date DESC, id DESC;
```

### Update

```sql
UPDATE transactions
SET transaction_date = ?, transaction_type = ?, category = ?, description = ?, amount = ?, payment_method = ?
WHERE id = ?;
```

### Delete

```sql
DELETE FROM transactions WHERE id = ?;
```

## Pandas Analysis Used

- `read_sql_query()` to load SQL data into a DataFrame
- `groupby()` for category-wise expense summary
- `pivot_table()` for monthly income vs expense summary
- Date parsing using `pd.to_datetime()`

## Good Resume Description

**Personal Expense Tracker using Python and SQL**  
Built a Flask-based expense tracking web application using Python, SQLite, Pandas, and Matplotlib. Implemented SQL CRUD operations to add, update, delete, and filter income/expense records. Created monthly spending summaries, category-wise expense analysis, CSV export, and Matplotlib visualizations for income vs expense trends.

## Future Improvements

- User login system
- Budget limits by category
- MySQL support
- PDF monthly reports
- Recurring transactions
- API endpoints
- Deployment on Render or Railway
