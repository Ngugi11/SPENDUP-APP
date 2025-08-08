import json
from datetime import datetime, timedelta
from collections import defaultdict
import tkinter as tk
from tkinter import ttk, messagebox

# File to store expenses
DATA_FILE = "expenses.json"

# Emoji mapping for categories
CATEGORIES = {
    "Food": "🍕",
    "Transport": "🚕",
    "Tech": "📱",
    "Rent": "🏠",
    "Shopping": "🛍️",
    "Entertainment": "🎬",
    "Health": "🏥"
}

class ExpenseTracker:
    def _init_(self, root):
        self.root = root
        self.root.title("💰 Daily Expense Tracker")
        self.root.geometry("800x600")
        
        # Create main container
        self.main_frame = ttk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Add Expense Section
        self.create_add_expense_section()
        
        # Summary Section
        self.create_summary_section()
        
        # Charts Section
        self.create_charts_section()
        
        # Load existing expenses
        self.expenses = self.load_expenses()
        
    def load_expenses(self):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_expenses(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.expenses, f, indent=2)
    
    def create_add_expense_section(self):
        frame = ttk.LabelFrame(self.main_frame, text="➕ Add New Expense")
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Amount
        ttk.Label(frame, text="Amount ($):").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = ttk.Entry(frame)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Category
        ttk.Label(frame, text="Category:").grid(row=1, column=0, padx=5, pady=5)
        self.category_var = tk.StringVar()
        self.category_dropdown = ttk.Combobox(frame, textvariable=self.category_var, 
                                            values=list(CATEGORIES.keys()))
        self.category_dropdown.grid(row=1, column=1, padx=5, pady=5)
        self.category_dropdown.current(0)
        
        # Note
        ttk.Label(frame, text="Note (optional):").grid(row=2, column=0, padx=5, pady=5)
        self.note_entry = ttk.Entry(frame)
        self.note_entry.grid(row=2, column=1, padx=5, pady=5)
        
        # Add Button
        add_btn = ttk.Button(frame, text="Add Expense", command=self.add_expense)
        add_btn.grid(row=3, columnspan=2, pady=10)
    
    def create_summary_section(self):
        frame = ttk.LabelFrame(self.main_frame, text="📊 Summary")
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Period selection
        self.period_var = tk.StringVar(value="today")
        ttk.Radiobutton(frame, text="Today", variable=self.period_var, value="today").grid(row=0, column=0)
        ttk.Radiobutton(frame, text="Week", variable=self.period_var, value="week").grid(row=0, column=1)
        ttk.Radiobutton(frame, text="Month", variable=self.period_var, value="month").grid(row=0, column=2)
        
        # Summary Text
        self.summary_text = tk.Text(frame, height=10, wrap=tk.WORD)
        self.summary_text.grid(row=1, columnspan=3, padx=5, pady=5, sticky="ew")
        
        # Update Button
        update_btn = ttk.Button(frame, text="Update Summary", command=self.update_summary)
        update_btn.grid(row=2, columnspan=3, pady=5)
    
    def create_charts_section(self):
        frame = ttk.LabelFrame(self.main_frame, text="📈 Charts")
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Trend Chart Canvas
        self.trend_canvas = tk.Canvas(frame, bg="white", height=200)
        self.trend_canvas.pack(fill=tk.X, padx=5, pady=5)
        
        # Category Chart Canvas
        self.category_canvas = tk.Canvas(frame, bg="white", height=200)
        self.category_canvas.pack(fill=tk.X, padx=5, pady=5)
        
        # AI Summary Button
        ai_btn = ttk.Button(frame, text="🤖 Get AI Summary", command=self.show_ai_summary)
        ai_btn.pack(pady=5)
    
    def add_expense(self):
        try:
            amount = float(self.amount_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive!")
                return
        except ValueError:
            messagebox.showerror("Error", "Invalid amount! Please enter a number.")
            return
        
        category = self.category_var.get()
        note = self.note_entry.get()
        
        self.expenses.append({
            "amount": amount,
            "category": category,
            "note": note,
            "date": datetime.now().strftime("%Y-%m-%d")
        })
        self.save_expenses()
        
        messagebox.showinfo("Success", f"Added ${amount:.2f} to {category}{CATEGORIES.get(category, '')}")
        
        # Clear fields
        self.amount_entry.delete(0, tk.END)
        self.note_entry.delete(0, tk.END)
        
        # Update displays
        self.update_summary()
        self.draw_charts()
    
    def update_summary(self):
        period = self.period_var.get()
        today = datetime.now().date()
        
        if period == "today":
            date_str = today.strftime("%Y-%m-%d")
            period_expenses = [e for e in self.expenses if e["date"] == date_str]
            title = "📅 TODAY'S SUMMARY"
        elif period == "week":
            week_ago = (today - timedelta(days=7)).strftime("%Y-%m-%d")
            period_expenses = [e for e in self.expenses if e["date"] >= week_ago]
            title = "📅 WEEKLY SUMMARY (Last 7 Days)"
        elif period == "month":
            month_ago = (today - timedelta(days=30)).strftime("%Y-%m-%d")
            period_expenses = [e for e in self.expenses if e["date"] >= month_ago]
            title = "📅 MONTHLY SUMMARY (Last 30 Days)"
        
        total = sum(e["amount"] for e in period_expenses)
        
        # Group by category
        categories_spent = defaultdict(float)
        for e in period_expenses:
            categories_spent[e["category"]] += e["amount"]
        
        # Update summary text
        self.summary_text.delete(1.0, tk.END)
        self.summary_text.insert(tk.END, f"{title}\n")
        self.summary_text.insert(tk.END, f"💵 TOTAL: ${total:.2f}\n\n")
        self.summary_text.insert(tk.END, "💸 CATEGORY BREAKDOWN:\n")
        
        for cat, amount in sorted(categories_spent.items(), key=lambda x: x[1], reverse=True):
            percentage = (amount / total) * 100 if total > 0 else 0
            self.summary_text.insert(tk.END, 
                                   f"{CATEGORIES.get(cat, '')} {cat}: ${amount:.2f} ({percentage:.1f}%)\n")
    
    def draw_charts(self):
        # Clear existing drawings
        self.trend_canvas.delete("all")
        self.category_canvas.delete("all")
        
        if not self.expenses:
            return
        
        # Prepare data for trend chart (last 30 days)
        daily_expenses = defaultdict(float)
        for e in self.expenses[-30:]:
            daily_expenses[e["date"]] += e["amount"]
        
        dates = sorted(daily_expenses.keys())
        amounts = [daily_expenses[d] for d in dates]
        
        # Draw trend chart
        self.draw_bar_chart(self.trend_canvas, dates, amounts, "Weekly Spending Trend")
        
        # Prepare data for category chart
        categories = defaultdict(float)
        for e in self.expenses:
            categories[e["category"]] += e["amount"]
        
        # Draw category chart
        self.draw_pie_chart(self.category_canvas, categories, "Spending by Category")
    
    def draw_bar_chart(self, canvas, labels, values, title):
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        if canvas_width <= 1 or not labels:
            return
        
        max_value = max(values) if values else 1
        bar_width = canvas_width / (len(labels) * 1.5)
        
        # Draw title
        canvas.create_text(canvas_width/2, 15, text=title, font=("Arial", 10, "bold"))
        
        # Draw bars
        for i, (label, value) in enumerate(zip(labels, values)):
            x0 = i * (bar_width * 1.5) + 20
            x1 = x0 + bar_width
            y0 = canvas_height - 30
            y1 = y0 - (value / max_value) * (canvas_height - 60)
            
            canvas.create_rectangle(x0, y0, x1, y1, fill="skyblue")
            canvas.create_text((x0+x1)/2, y0+10, text=label.split("-")[-1], angle=45, anchor=tk.NE)
            canvas.create_text((x0+x1)/2, y1-5, text=f"${value:.0f}")
    
    def draw_pie_chart(self, canvas, categories, title):
        canvas_width = canvas.winfo_width()
        canvas_height = canvas.winfo_height()
        
        if canvas_width <= 1 or not categories:
            return
        
        total = sum(categories.values())
        if total == 0:
            return
        
        # Draw title
        canvas.create_text(canvas_width/2, 15, text=title, font=("Arial", 10, "bold"))
        
        # Draw pie chart
        colors = ["#FF9999", "#66B2FF", "#99FF99", "#FFCC99", "#FFD700", "#BA55D3", "#FFA07A"]
        start_angle = 0
        center_x, center_y = canvas_width/2, canvas_height/2 + 20
        radius = min(canvas_width, canvas_height) / 3
        
        for i, (category, amount) in enumerate(categories.items()):
            percentage = (amount / total) * 360
            end_angle = start_angle + percentage
            
            # Draw pie slice
            canvas.create_arc(center_x - radius, center_y - radius,
                            center_x + radius, center_y + radius,
                            start=start_angle, extent=percentage,
                            fill=colors[i % len(colors)], outline="black")
            
            # Draw label
            mid_angle = start_angle + percentage/2
            label_x = center_x + (radius * 0.7) * math.cos(math.radians(mid_angle))
            label_y = center_y + (radius * 0.7) * math.sin(math.radians(mid_angle))
            
            canvas.create_text(label_x, label_y, 
                             text=f"{category}{CATEGORIES.get(category, '')} {amount/total:.0%}",
                             font=("Arial", 8))
            
            start_angle = end_angle
    
    def show_ai_summary(self):
        if len(self.expenses) < 7:
            messagebox.showinfo("Info", "Need at least 7 days of data for AI summary.")
            return
        
        today = datetime.now().date()
        last_week_start = (today - timedelta(days=14)).strftime("%Y-%m-%d")
        week_ago_start = (today - timedelta(days=7)).strftime("%Y-%m-%d")
        
        # Get expenses for last week and previous week
        last_week_expenses = [e for e in self.expenses if week_ago_start <= e["date"] <= today.strftime("%Y-%m-%d")]
        prev_week_expenses = [e for e in self.expenses if last_week_start <= e["date"] < week_ago_start]
        
        # Calculate totals
        last_week_total = sum(e["amount"] for e in last_week_expenses)
        prev_week_total = sum(e["amount"] for e in prev_week_expenses)
        
        if prev_week_total == 0:
            messagebox.showinfo("AI Summary", "Not enough data to compare weeks.")
            return
        
        total_change = ((last_week_total - prev_week_total) / prev_week_total) * 100
        
        # Prepare summary message
        message = "🤖 AI WEEKLY SUMMARY\n\n"
        if total_change >= 0:
            message += f"• You spent {abs(total_change):.1f}% MORE than last week\n"
        else:
            message += f"• You SAVED {abs(total_change):.1f}% compared to last week\n"
        
        # Compare categories
        last_week_cats = defaultdict(float)
        prev_week_cats = defaultdict(float)
        
        for e in last_week_expenses:
            last_week_cats[e["category"]] += e["amount"]
        
        for e in prev_week_expenses:
            prev_week_cats[e["category"]] += e["amount"]
        
        # Find biggest changes
        significant_changes = []
        for cat in set(last_week_cats.keys()).union(set(prev_week_cats.keys())):
            current = last_week_cats.get(cat, 0)
            previous = prev_week_cats.get(cat, 0)
            if previous == 0:
                continue
            change = ((current - previous) / previous) * 100
            if abs(change) > 10:  # Only show significant changes
                significant_changes.append((cat, change, current, previous))
        
        # Sort by absolute change
        significant_changes.sort(key=lambda x: abs(x[1]), reverse=True)
        
        for cat, change, current, previous in significant_changes[:3]:  # Show top 3
            if change > 0:
                message += f"• ↑ Spent {abs(change):.1f}% more on {cat}{CATEGORIES.get(cat, '')}\n"
            else:
                message += f"• ↓ Spent {abs(change):.1f}% less on {cat}{CATEGORIES.get(cat, '')}\n"
        
        messagebox.showinfo("AI Summary", message)

# Run the application
if __name__ == "_main_":
    import math  # Needed for pie chart calculations
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()