import json
import math
from datetime import datetime, timedelta
from collections import defaultdict
import customtkinter as ctk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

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

# Custom color theme
COLORS = {
    "sky_blue": "#87CEEB",
    "slate": "#708090",
    "teal": "#008080",
    "light_grey": "#F5F5F5",
    "dark_grey": "#333333",
    "white": "#FFFFFF"
}

# Theme configuration
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("💰 Expense Tracker")
        self.root.geometry("900x700")
        
        # Configure window background
        self.root.configure(fg_color=COLORS["light_grey"])
        
        # Main container
        self.main_frame = ctk.CTkFrame(root, fg_color=COLORS["light_grey"])
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Expense data
        self.expenses = self.load_expenses()

        # Sections
        self.create_add_expense_section()
        self.create_summary_section()
        self.create_chart_section()
        
        # Initial updates
        self.update_summary()
        self.draw_charts()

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
        frame = ctk.CTkFrame(self.main_frame, fg_color=COLORS["white"], border_color=COLORS["slate"], border_width=1)
        frame.pack(fill="x", pady=(0, 15), padx=5)
        
        # Title
        ctk.CTkLabel(frame, 
                    text="➕ Add New Expense", 
                    font=("Arial", 14, "bold"), 
                    text_color=COLORS["teal"]).pack(pady=(10, 15))

        # Form elements
        form_frame = ctk.CTkFrame(frame, fg_color=COLORS["white"])
        form_frame.pack(padx=20, pady=(0, 15))

        ctk.CTkLabel(form_frame, 
                    text="Amount ($):",
                    text_color=COLORS["slate"]).grid(row=0, column=0, padx=5, pady=5, sticky="e")
        
        self.amount_entry = ctk.CTkEntry(form_frame, 
                                       placeholder_text="0.00",
                                       border_color=COLORS["slate"],
                                       fg_color=COLORS["white"],
                                       text_color=COLORS["dark_grey"])
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkLabel(form_frame, 
                    text="Category:",
                    text_color=COLORS["slate"]).grid(row=1, column=0, padx=5, pady=5, sticky="e")
        
        self.category_dropdown = ctk.CTkComboBox(form_frame, 
                                               values=list(CATEGORIES.keys()),
                                               fg_color=COLORS["white"],
                                               button_color=COLORS["teal"],
                                               border_color=COLORS["slate"],
                                               text_color=COLORS["dark_grey"],
                                               dropdown_fg_color=COLORS["white"],
                                               dropdown_text_color=COLORS["dark_grey"])
        self.category_dropdown.grid(row=1, column=1, padx=5, pady=5)
        self.category_dropdown.set("Food")

        ctk.CTkLabel(form_frame, 
                    text="Note (optional):",
                    text_color=COLORS["slate"]).grid(row=2, column=0, padx=5, pady=5, sticky="e")
        
        self.note_entry = ctk.CTkEntry(form_frame,
                                      border_color=COLORS["slate"],
                                      fg_color=COLORS["white"],
                                      text_color=COLORS["dark_grey"])
        self.note_entry.grid(row=2, column=1, padx=5, pady=5)

        add_button = ctk.CTkButton(frame, 
                                 text="Add Expense", 
                                 fg_color=COLORS["teal"],
                                 hover_color=COLORS["sky_blue"],
                                 text_color=COLORS["white"],
                                 font=("Arial", 12, "bold"),
                                 command=self.add_expense)
        add_button.pack(pady=(0, 15))

    def create_summary_section(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=COLORS["white"], border_color=COLORS["slate"], border_width=1)
        frame.pack(fill="x", pady=(0, 15), padx=5)

        # Title
        ctk.CTkLabel(frame, 
                    text="📊 Expense Summary", 
                    font=("Arial", 14, "bold"), 
                    text_color=COLORS["teal"]).pack(pady=(10, 15))

        # Period selection
        self.period_var = ctk.StringVar(value="today")
        period_frame = ctk.CTkFrame(frame, fg_color=COLORS["white"])
        period_frame.pack(fill="x", padx=20, pady=(0, 10))

        for period in ["today", "week", "month"]:
            ctk.CTkRadioButton(period_frame, 
                             text=period.capitalize(), 
                             variable=self.period_var, 
                             value=period,
                             fg_color=COLORS["teal"],
                             text_color=COLORS["slate"],
                             command=self.update_summary).pack(side="left", padx=10)

        # Summary text box
        self.summary_textbox = ctk.CTkTextbox(frame, 
                                            height=150,
                                            fg_color=COLORS["white"],
                                            text_color=COLORS["dark_grey"],
                                            border_color=COLORS["slate"],
                                            border_width=1,
                                            font=("Arial", 12))
        self.summary_textbox.pack(fill="both", expand=True, padx=20, pady=(0, 15))

    def create_chart_section(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=COLORS["white"], border_color=COLORS["slate"], border_width=1)
        frame.pack(fill="both", expand=True, pady=(0, 15), padx=5)

        # Title
        ctk.CTkLabel(frame, 
                    text="📈 Visualization", 
                    font=("Arial", 14, "bold"), 
                    text_color=COLORS["teal"]).pack(pady=(10, 15))

        # Chart frames
        chart_container = ctk.CTkFrame(frame, fg_color=COLORS["white"])
        chart_container.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        # Trend chart
        trend_frame = ctk.CTkFrame(chart_container, fg_color=COLORS["white"])
        trend_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        ctk.CTkLabel(trend_frame, 
                    text="Spending Trend (Last 30 Days)",
                    text_color=COLORS["slate"]).pack(anchor="w")
        
        # Create matplotlib figure for trend chart
        self.trend_fig, self.trend_ax = plt.subplots(figsize=(8, 3), facecolor=COLORS["white"])
        self.trend_ax.set_facecolor(COLORS["white"])
        self.trend_canvas = FigureCanvasTkAgg(self.trend_fig, trend_frame)
        self.trend_canvas.get_tk_widget().pack(fill="both", expand=True)

        # Category chart
        category_frame = ctk.CTkFrame(chart_container, fg_color=COLORS["white"])
        category_frame.pack(fill="both", expand=True, pady=(10, 0))
        
        ctk.CTkLabel(category_frame, 
                    text="Category Distribution",
                    text_color=COLORS["slate"]).pack(anchor="w")
        
        # Create matplotlib figure for category chart
        self.category_fig, self.category_ax = plt.subplots(figsize=(8, 3), facecolor=COLORS["white"])
        self.category_ax.set_facecolor(COLORS["white"])
        self.category_canvas = FigureCanvasTkAgg(self.category_fig, category_frame)
        self.category_canvas.get_tk_widget().pack(fill="both", expand=True)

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
        self.summary_textbox.insert("0.0", f"💵 Total: ${total:.2f}\n\n", "bold")
        self.summary_textbox.insert("end", "💸 Category Breakdown:\n", "bold")
        for cat, amt in sorted(breakdown.items(), key=lambda x: x[1], reverse=True):
            pct = (amt / total) * 100 if total else 0
            self.summary_textbox.insert("end", f"{CATEGORIES.get(cat, '')} {cat}: ${amt:.2f} ({pct:.1f}%)\n")
            
        # Configure text tags
        # self.summary_textbox.tag_config("bold", font=("Arial", 12, "bold"))

    def draw_charts(self):
        # Clear existing charts
        self.trend_ax.clear()
        self.category_ax.clear()

        if not self.expenses:
            # Draw placeholder messages
            self.trend_ax.text(0.5, 0.5, "No data available\nAdd expenses to see trends", 
                             ha='center', va='center', color=COLORS["slate"])
            self.category_ax.text(0.5, 0.5, "No data available\nAdd expenses to see breakdown", 
                                ha='center', va='center', color=COLORS["slate"])
        else:
            # Prepare data for trend chart (last 30 days)
            today = datetime.now().date()
            date_range = [today - timedelta(days=i) for i in range(30)][::-1]
            date_labels = [d.strftime("%m-%d") for d in date_range]
            
            daily_totals = defaultdict(float)
            for e in self.expenses:
                exp_date = datetime.strptime(e["date"], "%Y-%m-%d").date()
                if exp_date in date_range:
                    daily_totals[exp_date] += e["amount"]
            
            amounts = [daily_totals.get(d, 0) for d in date_range]
            
            # Plot trend chart
            self.trend_ax.plot(date_labels, amounts, 
                              color=COLORS["teal"], 
                              marker='o', 
                              markersize=5,
                              markerfacecolor=COLORS["sky_blue"],
                              markeredgecolor=COLORS["teal"])
            
            self.trend_ax.set_ylabel('Amount ($)', color=COLORS["slate"])
            self.trend_ax.tick_params(axis='x', rotation=45, colors=COLORS["slate"])
            self.trend_ax.tick_params(axis='y', colors=COLORS["slate"])
            self.trend_ax.grid(color=COLORS["light_grey"], linestyle='--', alpha=0.7)
            
            # Only show every 5th date label to prevent crowding
            for i, label in enumerate(self.trend_ax.get_xticklabels()):
                if i % 5 != 0:
                    label.set_visible(False)
            
            # Prepare data for category chart
            category_totals = defaultdict(float)
            for e in self.expenses:
                category_totals[e["category"]] += e["amount"]
            
            if category_totals:
                categories = list(category_totals.keys())
                amounts = list(category_totals.values())
                colors = [COLORS["teal"], COLORS["sky_blue"], "#A7C7E7", "#779ECB", "#5F9EA0"]
                
                # Plot category chart
                self.category_ax.pie(amounts, 
                                   labels=categories, 
                                   colors=colors[:len(categories)],
                                   autopct='%1.1f%%',
                                   startangle=90,
                                   textprops={'color': COLORS["dark_grey"]})
                self.category_ax.axis('equal')  # Equal aspect ratio ensures pie is drawn as a circle
        
        # Redraw canvases
        self.trend_canvas.draw()
        self.category_canvas.draw()

# Main loop
if __name__ == "__main__":
    print("Launching Expense Tracker...")
    app = ctk.CTk()
    ExpenseTracker(app)
    app.mainloop()