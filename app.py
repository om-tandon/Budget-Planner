"""A standalone Tkinter revision of the Budget Planner.

Run from this folder with:  python app.py
"""

import calendar
import csv
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import messagebox, ttk


APP_DIR = Path(__file__).resolve().parent
EXPENSES_FILE = APP_DIR / "expenses.csv"
BUDGET_FILE = APP_DIR / "budget.csv"
CATEGORIES = ("Food", "Transport", "Clothes", "Devices", "Outing", "Other")


def money(amount):
    return f"Rs. {amount:,.2f}"


class BudgetPlannerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Budget Planner")
        self.geometry("940x680")
        self.minsize(820, 560)
        self.configure(bg="#f5f7fb")
        self.budget = self.load_budget()
        self.expenses = self.load_expenses()
        self.make_style()
        self.make_header()
        self.make_tabs()
        self.refresh_all()

    def make_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background="#f5f7fb", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 10), font=("Segoe UI", 10, "bold"))
        style.configure("Treeview", rowheight=28, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=8,
                        background="#2563eb", foreground="white")
        style.map("Accent.TButton", background=[("active", "#1d4ed8")])

    def make_header(self):
        header = tk.Frame(self, bg="#172554", padx=28, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="Budget Planner", bg="#172554", fg="white",
                 font=("Segoe UI", 22, "bold")).pack(side="left")
        self.header_budget = tk.Label(header, bg="#172554", fg="#bfdbfe",
                                      font=("Segoe UI", 12))
        self.header_budget.pack(side="right")

    def make_tabs(self):
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=18)
        self.dashboard_tab = tk.Frame(self.tabs, bg="#f5f7fb")
        self.add_tab = tk.Frame(self.tabs, bg="#f5f7fb")
        self.expenses_tab = tk.Frame(self.tabs, bg="#f5f7fb")
        self.analysis_tab = tk.Frame(self.tabs, bg="#f5f7fb")
        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.add_tab, text="Add Expense")
        self.tabs.add(self.expenses_tab, text="Expenses")
        self.tabs.add(self.analysis_tab, text="Analysis")
        self.build_dashboard()
        self.build_add_expense()
        self.build_expenses()
        self.build_analysis()

    def card(self, parent, title, value_var, column):
        box = tk.Frame(parent, bg="white", padx=18, pady=14, highlightbackground="#dbe3f0",
                       highlightthickness=1)
        box.grid(row=0, column=column, sticky="nsew", padx=6)
        tk.Label(box, text=title, bg="white", fg="#64748b", font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(box, textvariable=value_var, bg="white", fg="#0f172a",
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(5, 0))

    def build_dashboard(self):
        top = tk.Frame(self.dashboard_tab, bg="#f5f7fb")
        top.pack(fill="x", padx=10, pady=(14, 10))
        top.columnconfigure((0, 1, 2), weight=1)
        self.spent_var = tk.StringVar()
        self.remaining_var = tk.StringVar()
        self.projected_var = tk.StringVar()
        self.card(top, "This month's spending", self.spent_var, 0)
        self.card(top, "Budget remaining", self.remaining_var, 1)
        self.card(top, "Projected month total", self.projected_var, 2)

        content = tk.Frame(self.dashboard_tab, bg="#f5f7fb")
        content.pack(fill="both", expand=True, padx=16, pady=8)
        left = tk.Frame(content, bg="white", padx=20, pady=18, highlightbackground="#dbe3f0", highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        tk.Label(left, text="Monthly budget", bg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        budget_row = tk.Frame(left, bg="white")
        budget_row.pack(fill="x", pady=12)
        self.budget_entry = ttk.Entry(budget_row, width=18, font=("Segoe UI", 12))
        self.budget_entry.pack(side="left")
        ttk.Button(budget_row, text="Save budget", style="Accent.TButton", command=self.save_budget_from_ui).pack(side="left", padx=8)
        self.progress = ttk.Progressbar(left, maximum=100, length=350)
        self.progress.pack(fill="x", pady=(8, 5))
        self.status_var = tk.StringVar()
        tk.Label(left, textvariable=self.status_var, bg="white", fg="#334155", wraplength=350,
                 justify="left", font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 0))

        right = tk.Frame(content, bg="white", padx=20, pady=18, highlightbackground="#dbe3f0", highlightthickness=1)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))
        tk.Label(right, text="Spending by category", bg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.category_text = tk.Text(right, height=14, borderwidth=0, bg="white", fg="#334155",
                                     font=("Consolas", 10), state="disabled")
        self.category_text.pack(fill="both", expand=True, pady=(12, 0))

    def build_add_expense(self):
        form = tk.Frame(self.add_tab, bg="white", padx=32, pady=26, highlightbackground="#dbe3f0", highlightthickness=1)
        form.pack(fill="x", padx=26, pady=28)
        tk.Label(form, text="Add an expense", bg="white", font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 16))
        self.amount_input = self.form_row(form, 1, "Amount paid (Rs.)")
        self.people_input = self.form_row(form, 2, "People sharing (including you)", "1")
        self.description_input = self.form_row(form, 3, "Description")
        self.date_input = self.form_row(form, 4, "Date (YYYY-MM-DD)", str(date.today()))
        tk.Label(form, text="Category", bg="white", font=("Segoe UI", 10)).grid(row=5, column=0, sticky="w", pady=8)
        self.category_input = ttk.Combobox(form, values=CATEGORIES, state="readonly", width=28)
        self.category_input.set(CATEGORIES[0])
        self.category_input.grid(row=5, column=1, sticky="w", pady=8)
        ttk.Button(form, text="Save expense", style="Accent.TButton", command=self.add_expense).grid(row=6, column=1, sticky="w", pady=(18, 0))
        tk.Label(form, text="For shared bills, the planner saves only your equal share.", bg="white", fg="#64748b").grid(row=7, column=0, columnspan=2, sticky="w", pady=(16, 0))

    def form_row(self, parent, row, label, default=""):
        tk.Label(parent, text=label, bg="white", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=8)
        entry = ttk.Entry(parent, width=31)
        entry.insert(0, default)
        entry.grid(row=row, column=1, sticky="w", pady=8)
        return entry

    def build_expenses(self):
        toolbar = tk.Frame(self.expenses_tab, bg="#f5f7fb")
        toolbar.pack(fill="x", padx=16, pady=14)
        tk.Label(toolbar, text="Month:", bg="#f5f7fb").pack(side="left")
        self.expense_month = ttk.Combobox(toolbar, state="readonly", width=14)
        self.expense_month.pack(side="left", padx=8)
        self.expense_month.bind("<<ComboboxSelected>>", lambda _event: self.refresh_expenses())
        self.expense_total = tk.StringVar()
        tk.Label(toolbar, textvariable=self.expense_total, bg="#f5f7fb", fg="#334155").pack(side="left", padx=10)
        ttk.Button(toolbar, text="Delete selected", command=self.delete_selected).pack(side="right")
        columns = ("date", "category", "description", "amount")
        self.tree = ttk.Treeview(self.expenses_tab, columns=columns, show="headings", selectmode="browse")
        for name, heading, width in (("date", "Date", 120), ("category", "Category", 130), ("description", "Description", 420), ("amount", "Your share", 150)):
            self.tree.heading(name, text=heading)
            self.tree.column(name, width=width, anchor="e" if name == "amount" else "w")
        self.tree.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def build_analysis(self):
        toolbar = tk.Frame(self.analysis_tab, bg="#f5f7fb")
        toolbar.pack(fill="x", padx=16, pady=14)
        tk.Label(toolbar, text="Analyse month:", bg="#f5f7fb").pack(side="left")
        self.analysis_month = ttk.Combobox(toolbar, state="readonly", width=14)
        self.analysis_month.pack(side="left", padx=8)
        self.analysis_month.bind("<<ComboboxSelected>>", lambda _event: self.refresh_analysis())
        self.analysis_note = tk.StringVar()
        tk.Label(toolbar, textvariable=self.analysis_note, bg="#f5f7fb", fg="#64748b").pack(side="left", padx=10)
        self.analysis_text = tk.Text(self.analysis_tab, bg="white", fg="#1e293b", borderwidth=0,
                                     padx=24, pady=18, font=("Segoe UI", 10), wrap="word", state="disabled")
        self.analysis_text.pack(fill="both", expand=True, padx=16, pady=(0, 16))

    def load_budget(self):
        try:
            with BUDGET_FILE.open(newline="", encoding="utf-8") as file:
                row = next(csv.reader(file))
                return float(row[1])
        except (FileNotFoundError, StopIteration, ValueError, IndexError):
            return 0.0

    def load_expenses(self):
        items = []
        try:
            with EXPENSES_FILE.open(newline="", encoding="utf-8") as file:
                for row in csv.reader(file):
                    if len(row) == 4:
                        try:
                            item_date = date.fromisoformat(row[0])
                            item_amount = float(row[3])
                            if item_date >= date(2000, 1, 1) and row[1] in CATEGORIES and 0 < item_amount <= 1_000_000:
                                items.append({"date": str(item_date), "category": row[1], "description": row[2], "amount": item_amount})
                        except ValueError:
                            pass
        except FileNotFoundError:
            pass
        return items

    def save_budget_from_ui(self):
        try:
            amount = round(float(self.budget_entry.get()), 2)
            if not 0 < amount <= 1_000_000:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid budget", "Enter a budget from Rs. 0.01 to Rs. 1,000,000.")
            return
        self.budget = amount
        with BUDGET_FILE.open("w", newline="", encoding="utf-8") as file:
            csv.writer(file).writerow(["total", f"{amount:.2f}"])
        self.refresh_all()

    def add_expense(self):
        try:
            amount = round(float(self.amount_input.get()), 2)
            people = int(self.people_input.get())
            expense_date = str(date.fromisoformat(self.date_input.get().strip()))
            description = self.description_input.get().strip()
            if not 0 < amount <= 1_000_000 or not 1 <= people <= 20 or not description or len(description) > 40 or expense_date < "2000-01-01" or expense_date > str(date.today()):
                raise ValueError
        except ValueError:
            messagebox.showerror("Check the details", "Use a positive amount, 1–20 people, a past or current date, and a description up to 40 characters.")
            return
        item = {"date": expense_date, "category": self.category_input.get(), "description": description, "amount": round(amount / people, 2)}
        self.expenses.append(item)
        self.write_expenses()
        self.amount_input.delete(0, "end")
        self.description_input.delete(0, "end")
        self.people_input.delete(0, "end")
        self.people_input.insert(0, "1")
        self.refresh_all()
        lines = [f"Saved: {money(item['amount'])} on {item['category']} ({description})."]
        if people > 1:
            lines.extend((f"Your share of the {money(amount)} bill: {money(item['amount'])}.",
                          f"The others owe you {money(amount - item['amount'])} in total."))
        if self.budget:
            stats = self.month_stats(expense_date[:7])
            level, message = self.budget_alert(stats["total"], stats["projected"])
            lines.extend((f"\n{expense_date[:7]}: spent {money(stats['total'])} of {money(self.budget)}", f"[{level}] {message}"))
        else:
            lines.append("\nTip: set a budget to get overspending alerts.")
        messagebox.showinfo("Expense saved", "\n".join(lines))

    def delete_selected(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Choose an expense", "Select an expense first.")
            return
        item = self.expenses[int(selection[0])]
        if messagebox.askyesno("Delete expense", f"Delete {item['description']} ({money(item['amount'])})?"):
            del self.expenses[int(selection[0])]
            self.write_expenses()
            self.refresh_all()

    def write_expenses(self):
        with EXPENSES_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            for item in self.expenses:
                writer.writerow([item["date"], item["category"], item["description"], f"{item['amount']:.2f}"])

    def months_with_data(self):
        return sorted({item["date"][:7] for item in self.expenses})

    def month_stats(self, month):
        """Equivalent of the original analysis.month_stats function."""
        items = [item for item in self.expenses if item["date"].startswith(month)]
        year, number = (int(part) for part in month.split("-"))
        days_in_month = calendar.monthrange(year, number)[1]
        first = date(year, number, 1)
        days_passed = (date.today() - first).days + 1 if month == str(date.today())[:7] else days_in_month
        total = round(sum(item["amount"] for item in items), 2)
        return {"items": items, "total": total, "daily_average": total / days_passed,
                "projected": total / days_passed * days_in_month, "days_left": days_in_month - days_passed}

    def budget_alert(self, spent, projected):
        """The original Budget.alert decision tree."""
        percent = spent / self.budget * 100
        if percent >= 100:
            return "DANGER", "You have reached or crossed your budget!"
        if percent >= 80:
            return ("WARNING", "Over 80% used and you are on pace to exceed the budget.") if projected > self.budget else ("WARNING", "Over 80% used, but your pace is still within budget.")
        if percent >= 50:
            return ("CAUTION", "Half used and spending fast - you may exceed the budget.") if projected > self.budget else ("CAUTION", "More than half of the budget is used.")
        return ("CAUTION", "Under half used, but spending fast. Slow down.") if projected > self.budget else ("OK", "You are within a safe range.")

    def refresh_all(self):
        month = str(date.today())[:7]
        current = [item for item in self.expenses if item["date"].startswith(month)]
        spent = sum(item["amount"] for item in current)
        days_passed = date.today().day
        days_in_month = ((date.today().replace(day=28) + __import__("datetime").timedelta(days=4)).replace(day=1) - __import__("datetime").timedelta(days=1)).day
        projected = spent / days_passed * days_in_month
        self.header_budget.config(text=f"Monthly budget: {money(self.budget) if self.budget else 'Not set'}")
        self.budget_entry.delete(0, "end")
        if self.budget:
            self.budget_entry.insert(0, f"{self.budget:.2f}")
        self.spent_var.set(money(spent))
        self.remaining_var.set(money(self.budget - spent) if self.budget else "Set a budget")
        self.projected_var.set(money(projected))
        percent = spent / self.budget * 100 if self.budget else 0
        self.progress["value"] = min(percent, 100)
        if not self.budget:
            message = "Set a monthly budget to receive spending alerts."
        elif percent >= 100:
            message = "DANGER: You have reached or crossed your monthly budget."
        elif percent >= 80:
            message = "WARNING: Over 80% of your budget is used." if projected <= self.budget else "WARNING: Over 80% used and on pace to exceed your budget."
        elif projected > self.budget:
            message = "CAUTION: Your current spending pace may exceed the budget."
        else:
            message = "OK: Your spending is currently within a safe range."
        self.status_var.set(message)
        totals = {name: 0 for name in CATEGORIES}
        for item in current:
            totals[item["category"]] = totals.get(item["category"], 0) + item["amount"]
        maximum = max(totals.values(), default=0)
        lines = ["This month"]
        for name, amount in sorted(totals.items(), key=lambda pair: pair[1], reverse=True):
            if amount:
                lines.append(f"{name:<10} {money(amount):>12}  {'#' * max(1, int(amount / maximum * 20))}")
        if len(lines) == 1:
            lines.append("No expenses have been added this month.")
        self.category_text.config(state="normal")
        self.category_text.delete("1.0", "end")
        self.category_text.insert("1.0", "\n".join(lines))
        self.category_text.config(state="disabled")
        months = self.months_with_data()
        self.expense_month["values"] = ("All months", *months)
        if self.expense_month.get() not in self.expense_month["values"]:
            self.expense_month.set("All months")
        self.analysis_month["values"] = months
        if self.analysis_month.get() not in months:
            self.analysis_month.set(month if month in months else (months[-1] if months else ""))
        self.refresh_expenses()
        self.refresh_analysis()

    def refresh_expenses(self):
        chosen = self.expense_month.get() or "All months"
        visible = [(index, item) for index, item in enumerate(self.expenses)
                   if chosen == "All months" or item["date"].startswith(chosen)]
        visible.sort(key=lambda pair: pair[1]["date"])
        for row in self.tree.get_children():
            self.tree.delete(row)
        for index, item in visible:
            self.tree.insert("", "end", iid=str(index), values=(item["date"], item["category"], item["description"], money(item["amount"])))
        total = sum(item["amount"] for _, item in visible)
        self.expense_total.set("No expenses found." if not visible else f"Total: {money(total)}")

    def refresh_analysis(self):
        month = self.analysis_month.get()
        self.analysis_text.config(state="normal")
        self.analysis_text.delete("1.0", "end")
        if not month:
            self.analysis_note.set("Add an expense first.")
            self.analysis_text.insert("1.0", "No expenses yet. Add some first in the Add Expense tab.")
            self.analysis_text.config(state="disabled")
            return
        self.analysis_note.set(f"Months with data: {', '.join(self.months_with_data())}")
        stats = self.month_stats(month)
        items, total, projected = stats["items"], stats["total"], stats["projected"]
        by_category = {name: 0 for name in CATEGORIES}
        by_weekday = {}
        for item in items:
            by_category[item["category"]] += item["amount"]
            weekday = date.fromisoformat(item["date"]).strftime("%A")
            by_weekday[weekday] = by_weekday.get(weekday, 0) + item["amount"]
        ranked = sorted(by_category.items(), key=lambda pair: pair[1], reverse=True)
        top_name, top_amount = ranked[0]
        biggest = max(items, key=lambda item: item["amount"])
        busiest = max(by_weekday, key=by_weekday.get)
        lines = [f"ANALYSIS — {month}   ({len(items)} transactions)", "=" * 62, f"Total spent: {money(total)}"]
        if self.budget:
            remaining = self.budget - total
            percent = total / self.budget * 100
            level, message = self.budget_alert(total, projected)
            filled = min(30, int(percent / 100 * 30))
            lines.extend((f"Budget: {money(self.budget)} ({percent:.1f}% used)", f"Remaining: {money(remaining)}", f"Progress: [{'#' * filled}{'.' * (30 - filled)}]", f"Status: [{level}] {message}"))
        else:
            lines.append("Budget: not set (set it on the Dashboard tab to get alerts)")
        lines.extend(("", "CATEGORY SUMMARY", f"{'Category':<12}{'Spent':>14}{'Share':>9}  Chart"))
        for name, amount in ranked:
            if amount:
                lines.append(f"{name:<12}{money(amount):>14}{amount / total * 100:>8.1f}%  {'#' * max(1, int(amount / top_amount * 30))}")
        lines.extend(("", "PATTERNS", f"Biggest category: {top_name}", f"Biggest expense: {money(biggest['amount'])} — {biggest['description']} ({biggest['date']})", f"Busiest weekday: {busiest} ({money(by_weekday[busiest])})", f"Daily average: {money(stats['daily_average'])}", f"Projected month-end spending: {money(projected)}", "", "KEY INSIGHTS"))
        share = top_amount / total * 100
        if share >= 40:
            lines.append(f"• {top_name} is {share:.0f}% of your spending. Cut down here first.")
        lines.append(f"• You spend the most on {busiest}s. Plan that day carefully.")
        if self.budget and stats["days_left"] > 0 and projected > self.budget:
            lines.append(f"• At this pace you will end the month {money(projected - self.budget)} over budget.")
            if self.budget - total > 0:
                lines.append(f"• Keep to {money((self.budget - total) / stats['days_left'])} per day for the last {stats['days_left']} days.")
            else:
                lines.append("• The budget is already used up. Avoid non-essential spending.")
        self.analysis_text.insert("1.0", "\n".join(lines))
        self.analysis_text.config(state="disabled")


if __name__ == "__main__":
    BudgetPlannerApp().mainloop()
