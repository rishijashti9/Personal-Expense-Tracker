# Project Explanation

## Goal

The goal of this project is to build a working personal expense tracker website where users can record income and expense transactions, modify them, delete them, and analyze spending patterns.

## Core Learning Focus

1. SQL CRUD operations
2. Database table design
3. Python Flask web development
4. SQLite database usage
5. Pandas data analysis
6. Matplotlib data visualization
7. Category-wise expense tracking
8. Monthly spending summaries

## Main Pages

### Dashboard

The dashboard allows the user to:

- Add a new transaction
- View all recent transactions
- Filter records by month, type, category, and search text
- Edit a record
- Delete a record
- Export data as CSV

### Analytics

The analytics page uses Pandas and Matplotlib to show:

- Total income
- Total expenses
- Balance
- Monthly income vs expense summary
- Category-wise expense summary
- Expense trend chart

## Database Table

The main table is `transactions`.

Important columns:

- `id`: unique transaction ID
- `transaction_date`: date of income or expense
- `transaction_type`: income or expense
- `category`: category like Food, Rent, Salary, Transport
- `description`: optional note
- `amount`: transaction amount
- `payment_method`: Cash, UPI, Debit Card, Credit Card, etc.
- `created_at`: record creation timestamp
- `updated_at`: record update timestamp

## How SQL is Used

### Insert

Used when adding a new transaction.

### Select

Used when showing transactions and filtering data.

### Update

Used when editing an existing transaction.

### Delete

Used when deleting an existing transaction.

## How Pandas is Used

Pandas loads transaction records from SQLite into a DataFrame. Then it calculates monthly summaries, category-wise summaries, and total income/expense values.

## How Matplotlib is Used

Matplotlib generates PNG charts and saves them into `static/charts/`. Flask then displays those chart images on the analytics page.

## Resume Project Points

- Built a full-stack expense tracker web application using Python, Flask, SQLite, Pandas, and Matplotlib.
- Implemented SQL CRUD operations for adding, updating, deleting, filtering, and exporting financial transactions.
- Designed relational database schema for transaction records with category-wise tracking.
- Created monthly income/expense summaries using Pandas DataFrames and SQL data extraction.
- Generated category-wise and monthly trend visualizations using Matplotlib.
