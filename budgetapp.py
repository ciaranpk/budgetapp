import tkinter as tk
from tkinter import messagebox, simpledialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# --- 1. Data Model and Core Calculations ---

# Dummy secure storage for demonstration (In a real app, use a database and secure hashing)
USER_CREDENTIALS = {"user": "password123"} 
FINANCIAL_DATA = {
    "income": 0.0,
    "expenses": [] # List of (amount, category) tuples
}

def calculate_summary():
    """Calculates total expense, total income, and net balance."""
    total_income = FINANCIAL_DATA["income"]
    total_expense = sum(amount for amount, category in FINANCIAL_DATA["expenses"])
    net_balance = total_income - total_expense
    return total_income, total_expense, net_balance

def get_expense_data_for_chart():
    """Aggregates expenses by category for the pie chart."""
    category_totals = {}
    for amount, category in FINANCIAL_DATA["expenses"]:
        category_totals[category] = category_totals.get(category, 0) + amount
    return category_totals

# --- 2. Graphical User Interface (GUI) Class ---

class FinancialTrackerApp:
    def __init__(self, master):
        self.master = master
        master.title("💰 Financial Tracker GUI")
        master.geometry("800x600")

        # Start with the Authentication Screen
        self.auth_frame = None
        self.main_frame = None
        self.create_auth_screen()

    # --- Authentication Methods ---

    def create_auth_screen(self):
        """Creates the initial login screen."""
        if self.main_frame:
            self.main_frame.destroy()
        
        self.auth_frame = tk.Frame(self.master, padx=50, pady=50)
        self.auth_frame.pack(expand=True)

        tk.Label(self.auth_frame, text="Secure Login", font=('Arial', 16, 'bold')).pack(pady=10)
        
        tk.Label(self.auth_frame, text="Username:").pack(pady=5)
        self.username_entry = tk.Entry(self.auth_frame)
        self.username_entry.pack(pady=5)

        tk.Label(self.auth_frame, text="Password:").pack(pady=5)
        self.password_entry = tk.Entry(self.auth_frame, show="*")
        self.password_entry.pack(pady=5)
        
        tk.Button(self.auth_frame, text="Login", command=self.authenticate).pack(pady=20)

    def authenticate(self):
        """Validates user credentials."""
        user = self.username_entry.get()
        pwd = self.password_entry.get()

        if USER_CREDENTIALS.get(user) == pwd:
            messagebox.showinfo("Success", "Login successful!")
            self.auth_frame.destroy()
            self.create_main_app_interface()
        else:
            messagebox.showerror("Error", "Invalid username or password.")
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)

    # --- Main Application Methods ---
    
    def create_main_app_interface(self):
        """Sets up the main budgeting interface."""
        self.main_frame = tk.Frame(self.master)
        self.main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Labels for Summary
        self.balance_label = tk.Label(self.main_frame, text="", font=('Arial', 12, 'bold'))
        self.balance_label.pack(pady=5)

        # Controls Frame (Buttons)
        controls_frame = tk.Frame(self.main_frame)
        controls_frame.pack(pady=10)
        
        tk.Button(controls_frame, text="Add Income", command=self.add_income).pack(side=tk.LEFT, padx=10)
        tk.Button(controls_frame, text="Add Expense", command=self.add_expense).pack(side=tk.LEFT, padx=10)
        tk.Button(controls_frame, text="Update Chart", command=self.update_all).pack(side=tk.LEFT, padx=10)
        
        # Chart Frame
        self.chart_frame = tk.Frame(self.main_frame)
        self.chart_frame.pack(fill='both', expand=True, pady=10)
        
        self.update_all() # Initial data load

    def add_income(self):
        """Prompts user to add income and updates data."""
        global FINANCIAL_DATA
        try:
            amount = simpledialog.askfloat("Income", "Enter income amount:")
            if amount is not None and amount > 0:
                FINANCIAL_DATA["income"] += amount
                self.update_all()
        except TypeError:
            pass # User cancelled dialog

    def add_expense(self):
        """Prompts user for expense details and updates data."""
        global FINANCIAL_DATA
        try:
            amount = simpledialog.askfloat("Expense", "Enter expense amount:")
            if amount is None or amount <= 0: return

            category = simpledialog.askstring("Expense", "Enter expense category (e.g., Food, Rent):")
            if category:
                FINANCIAL_DATA["expenses"].append((amount, category.capitalize()))
                self.update_all()
        except TypeError:
            pass # User cancelled dialog

    def update_summary_label(self, total_income, total_expense, net_balance):
        """Updates the top summary label with calculated data."""
        color = "green" if net_balance >= 0 else "red"
        summary_text = (
            f"Income: ${total_income:,.2f} | "
            f"Expenses: ${total_expense:,.2f} | "
            f"Net Balance: "
        )
        # Use a separate label part for coloring the balance figure
        self.balance_label.config(text=summary_text)
        
        # Create/update a sub-label for the colored net balance
        try:
            self.net_balance_value.destroy()
        except AttributeError:
            pass
            
        self.net_balance_value = tk.Label(self.main_frame, text=f"${net_balance:,.2f}", font=('Arial', 12, 'bold'), fg=color)
        self.net_balance_value.place(relx=0.5, y=30, anchor=tk.W, x=150) # Positioning next to the main text (approx)

    def generate_chart(self, category_data):
        """Generates and displays the Matplotlib Pie Chart."""
        # Clear previous chart elements
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        if not category_data:
            tk.Label(self.chart_frame, text="No expenses to display chart.", font=('Arial', 12)).pack(pady=50)
            return

        categories = list(category_data.keys())
        amounts = list(category_data.values())

        # Create the figure and axes
        fig, ax = plt.subplots(figsize=(6, 5))
        ax.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90, textprops={'fontsize': 10})
        ax.axis('equal') # Ensures pie chart is circular
        ax.set_title("Expense Distribution by Category", fontsize=14)

        # Embed the Matplotlib chart into the Tkinter frame
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas_widget = canvas.get_tk_widget()
        canvas_widget.pack(fill=tk.BOTH, expand=True)
        canvas.draw()
        plt.close(fig) # Close the plot to free memory

    def update_all(self):
        """Master function to run all calculations and refresh the GUI."""
        total_income, total_expense, net_balance = calculate_summary()
        expense_data = get_expense_data_for_chart()
        
        self.update_summary_label(total_income, total_expense, net_balance)
        self.generate_chart(expense_data)


# --- 3. Run Application ---
if __name__ == "__main__":
    # Initialize the main Tkinter window
    root = tk.Tk()
    
    # Create and run the application
    app = FinancialTrackerApp(root)
    
    # Start the Tkinter event loop
    root.mainloop()