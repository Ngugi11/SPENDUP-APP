import json
import math
from datetime import datetime, timedelta
from collections import defaultdict
import customtkinter as ctk
from tkinter import messagebox

# Data file
DATA_FILE = "expenses.json"

# Categories
CATEGORIES = {
    "Food": "🍕",
    "Transport": "🚕",
    "Tech": "📱",
    "Rent": "🏠",
    "Shopping": "🛍️",
    "Entertainment": "🎬",
    "Health": "🏥"
}

# Theme
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("💰 Expense Tracker")
        self.root.geometry("900x700")

        # Main container
        self.main_frame = ctk.CTkFrame(root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Expense data
        self.expenses = self.load_expenses()

        # Sections
        self.create_add_expense_section()
        self.create_summary_section()
        self.create_chart_section()

    def load_expenses(self):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except:
            return []

    def save_expenses(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.expenses, f, indent=2)

    def create_add_expense_section(self):
        frame = ctk.CTkFrame(self.main_frame)
        frame.pack(fill="x", pady=10)

        ctk.CTkLabel(frame, text="Amount ($):").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = ctk.CTkEntry(frame)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkLabel(frame, text="Category:").grid(row=1, column=0, padx=5, pady=5)
        self.category_dropdown = ctk.CTkComboBox(frame, values=list(CATEGORIES.keys()))
        self.category_dropdown.grid(row=1, column=1, padx=5, pady=5)
        self.category_dropdown.set("Food")

        ctk.CTkLabel(frame, text="Note (optional):").grid(row=2, column=0, padx=5, pady=5)
        self.note_entry = ctk.CTkEntry(frame)
        self.note_entry.grid(row=2, column=1, padx=5, pady=5)

        add_button = ctk.CTkButton(frame, text="Add Expense", fg_color="blue", hover_color="gray", command=self.add_expense)
        add_button.grid(row=3, column=0, columnspan=2, pady=10)

    def create_summary_section(self):
        frame = ctk.CTkFrame(self.main_frame)
        frame.pack(fill="x", pady=10)

        self.period_var = ctk.StringVar(value="today")
        ctk.CTkLabel(frame, text="Summary Period:").pack(anchor="w", padx=10)

        period_frame = ctk.CTkFrame(frame)
        period_frame.pack(fill="x", padx=10)

        for period in ["today", "week", "month"]:
            ctk.CTkRadioButton(period_frame, text=period.capitalize(), variable=self.period_var, value=period).pack(side="left", padx=10)

        self.summary_textbox = ctk.CTkTextbox(frame, height=150)
        self.summary_textbox.pack(fill="both", expand=True, padx=10, pady=5)

        update_button = ctk.CTkButton(frame, text="Update Summary", command=self.update_summary)
        update_button.pack(pady=5)

    def create_chart_section(self):
        frame = ctk.CTkFrame(self.main_frame)
        frame.pack(fill="both", expand=True, pady=10)

        self.trend_canvas = ctk.CTkCanvas(frame, height=200, bg="white")
        self.trend_canvas.pack(fill="x", padx=5, pady=5)

        self.category_canvas = ctk.CTkCanvas(frame, height=200, bg="white")
        self.category_canvas.pack(fill="x", padx=5, pady=5)

        ai_btn = ctk.CTkButton(frame, text="🤖 AI Summary", command=self.show_ai_summary)
        ai_btn.pack(pady=10)

    def add_expense(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount.")
            return

        category = self.category_dropdown.get()
        note = self.note_entry.get()

        self.expenses.append({
            "amount": amount,
            "category": category,
            "note": note,
            "date": datetime.now().strftime("%Y-%m-%d")
        })

        self.save_expenses()
        messagebox.showinfo("Success", f"Added ${amount:.2f} to {category} {CATEGORIES.get(category)}")

        self.amount_entry.delete(0, 'end')
        self.note_entry.delete(0, 'end')
        self.update_summary()
        self.draw_charts()

    def update_summary(self):
        period = self.period_var.get()
        today = datetime.now().date()

        if period == "today":
            filtered = [e for e in self.expenses if e["date"] == today.strftime("%Y-%m-%d")]
        elif period == "week":
            week_ago = today - timedelta(days=7)
            filtered = [e for e in self.expenses if datetime.strptime(e["date"], "%Y-%m-%d").date() >= week_ago]
        else:
            month_ago = today - timedelta(days=30)
            filtered = [e for e in self.expenses if datetime.strptime(e["date"], "%Y-%m-%d").date() >= month_ago]

        total = sum(e["amount"] for e in filtered)
        breakdown = defaultdict(float)
        for e in filtered:
            breakdown[e["category"]] += e["amount"]

        self.summary_textbox.delete("0.0", "end")
        self.summary_textbox.insert("0.0", f"💵 Total: ${total:.2f}\n\n")
        self.summary_textbox.insert("end", "💸 Category Breakdown:\n")
        for cat, amt in breakdown.items():
            pct = (amt / total) * 100 if total else 0
            self.summary_textbox.insert("end", f"{CATEGORIES.get(cat, '')} {cat}: ${amt:.2f} ({pct:.1f}%)\n")

    def draw_charts(self):
        self.trend_canvas.delete("all")
        self.category_canvas.delete("all")

        if not self.expenses:
            return

        # Simple placeholders
        self.trend_canvas.create_text(150, 100, text="📊 Trend Chart Coming Soon...", font=("Arial", 14))
        self.category_canvas.create_text(150, 100, text="🥧 Pie Chart Coming Soon...", font=("Arial", 14))

    def show_ai_summary(self):
        messagebox.showinfo("AI Summary", "🤖 AI summary logic can be added here.")

# Main loop
if __name__ == "__main__":
    print("Launching Expense Tracker...")
    app = ctk.CTk()
    ExpenseTracker(app)
    app.mainloop()