# Budget Planner 💰

**Monthly Expense Tracking, Analysis & Budget Alerts**

A Python desktop application that helps students track their day-to-day expenses, set a monthly budget, and understand their spending habits. Users can add normal or shared expenses, view expenses by month, and receive useful alerts and insights based on their spending.

> Python Collaborative Project · Computational Thinking and Programming · End-Semester Project

---

## Features

- **Monthly budget:** set and save a monthly spending limit
- **Expense tracking:** record the date, category, description, and amount for every expense
- **Shared-expense splitting:** record only your equal share of a group bill and see how much the others owe you
- **Input validation:** invalid amounts, dates, categories, descriptions, and group sizes are rejected with an error message
- **Budget alerts:** shows OK, CAUTION, WARNING, or DANGER status depending on your spending and projected month-end total
- **Expense viewing:** view all expenses or filter them by a selected month, with a total for the displayed list
- **Expense removal:** remove a selected expense only after confirming the action
- **Category summary:** see how much was spent in each category with percentage shares and a text-based chart
- **Spending patterns:** find the biggest category, biggest individual expense, busiest spending weekday, and daily average
- **Key insights:** receive suggestions when one category dominates spending or when your current pace may exceed the budget
- **CSV storage:** saves the budget and expenses locally, so data remains available after closing the application

---

## How to run

**Requirements:** Python 3.10 or newer. Tkinter is included with most standard Python installations, so no additional package is needed.

1. Open the `budget_planner_ui` folder in VS Code.
2. Open `app.py`.
3. Click the **▷ Run** button, or run this command in the terminal:

```powershell
python app.py
```

The program creates `budget.csv` and `expenses.csv` in this folder when you save data. These files are separate from the original command-line version's data files.

---

## Example

| **Input** | **Value** |
| --- | --- |
| Monthly budget | 5,000 |
| Expense | Rs. 300 for a shared meal with 3 people |
| Your recorded share | Rs. 100 |
| Category | Food |
| Date | 2026-12-04 |

**Result:** The planner saves Rs. 100 as your Food expense, shows that the others owe Rs. 200, and updates the spending total and budget alert for December 2026.

---

## Project structure

```text
budget_planner_ui/
├── app.py          # Tkinter user interface, validation, analysis, and CSV handling
├── README.md       # Project documentation
├── budget.csv      # Saved monthly budget (created when a budget is saved)
└── expenses.csv    # Saved expenses (created when an expense is added)
```

---

## How it works

```makefile
your share          = amount paid ÷ people sharing
monthly total       = sum of your saved expenses for the month
daily average       = monthly total ÷ days passed
projected spending  = daily average × days in month
remaining budget    = monthly budget − monthly total
```

| **Budget status** | **Condition** |
| --- | --- |
| DANGER | 100% or more of the budget is used |
| WARNING | 80% or more of the budget is used |
| CAUTION | More than half is used, or the spending pace may exceed the budget |
| OK | Spending is within a safe range |

---

## Python concepts used

Functions and modules · classes and objects · inheritance concepts · lists and dictionaries · tuples · `for` loops · `if / elif / else` · `try / except` · date handling · CSV file handling · f-string formatting · Tkinter (`ttk`, `StringVar`, `Treeview`, `Progressbar`)

---

## Team

| **Member** | **Enrolment no.** | **Contribution** |
| --- | --- | --- |
| Om Tandon | S26CSEU1761 | |
| Yusuf Parwez | S26CSEU1734 | |
| Mahi Goyal | S26CSEU1753 | |
| Himanshi Gambhir | S26CSEU1752 | |
| Ojaswi gupta | S26CSEU1743 | |

---

## Future scope

- Edit an already saved expense
- Add graphs and charts using a charting library
- Export a monthly expense report as a PDF
- Add separate budgets for different categories
- Move data storage from CSV files to SQLite
.
