import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "book_data.json"

# Выносим категории в константу
CATEGORIES = ["Еда", "Транспорт", "Развлечения", "Жильё", "Другое"]

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker")
        self.root.geometry("750x520")
        self.expenses = []

        self.build_interface()
        self.load_from_file()

    def build_interface(self):
        input_frame = ttk.LabelFrame(self.root, text="Добавление расхода")
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=12)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, padx=5, pady=5)
        self.category_combo = ttk.Combobox(input_frame, values=CATEGORIES, state="readonly", width=12)
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        self.category_combo.current(0)

        ttk.Label(input_frame, text="Дата (YYYY-MM-DD):").grid(row=0, column=4, padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=12)
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(input_frame, text="Добавить", command=self.add_expense).grid(row=0, column=6, padx=5, pady=5)

        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация и расчёт")
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, padx=5, pady=5)
        # ИСПРАВЛЕНИЕ: используем константу CATEGORIES вместо чтения из виджета
        self.filter_category = ttk.Combobox(filter_frame, values=["Все"] + CATEGORIES, state="readonly", width=10)
        self.filter_category.grid(row=0, column=1, padx=5, pady=5)
        self.filter_category.current(0)

        ttk.Label(filter_frame, text="С:").grid(row=0, column=2, padx=5, pady=5)
        self.date_start = ttk.Entry(filter_frame, width=10)
        self.date_start.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="По:").grid(row=0, column=4, padx=5, pady=5)
        self.date_end = ttk.Entry(filter_frame, width=10)
        self.date_end.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(filter_frame, text="Применить", command=self.apply_filters).grid(row=0, column=6, padx=5, pady=5)
        self.result_label = ttk.Label(filter_frame, text="Итого: 0.00 ₽", font=("Segoe UI", 10, "bold"))
        self.result_label.grid(row=0, column=7, padx=5, pady=5)

        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(table_frame, columns=("date", "category", "amount"), show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("category", text="Категория")
        self.tree.heading("amount", text="Сумма")
        self.tree.column("date", width=110, anchor="center")
        self.tree.column("category", width=130, anchor="center")
        self.tree.column("amount", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def add_expense(self):
        amount_raw = self.amount_entry.get().strip().replace(",", ".")
        category = self.category_combo.get()
        date_raw = self.date_entry.get().strip()

        if not self.is_valid_amount(amount_raw):
            messagebox.showerror("Ошибка ввода", "Укажите корректную положительную сумму.")
            return
        if not self.is_valid_date(date_raw):
            messagebox.showerror("Ошибка ввода", "Дата должна соответствовать формату YYYY-MM-DD.")
            return

        new_expense = {
            "date": date_raw,
            "category": category,
            "amount": float(amount_raw)
        }
        self.expenses.append(new_expense)
        self.save_to_file()
        self.refresh_view()
        self.amount_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)

    def is_valid_amount(self, value):
        try:
            return float(value) > 0
        except ValueError:
            return False

    def is_valid_date(self, value):
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def save_to_file(self):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(self.expenses, file, ensure_ascii=False, indent=4)

    def load_from_file(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as file:
                    self.expenses = json.load(file)
            except json.JSONDecodeError:
                self.expenses = []
        self.refresh_view()

    def refresh_view(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for entry in self.expenses:
            self.tree.insert("", "end", values=(entry["date"], entry["category"], f"{entry['amount']:.2f}"))

    def apply_filters(self):
        selected_category = self.filter_category.get()
        start_raw = self.date_start.get().strip()
        end_raw = self.date_end.get().strip()

        start_date = datetime.strptime(start_raw, "%Y-%m-%d") if self.is_valid_date(start_raw) else None
        end_date = datetime.strptime(end_raw, "%Y-%m-%d") if self.is_valid_date(end_raw) else None

        visible_total = 0.0
        self.tree.delete(*self.tree.get_children())

        for entry in self.expenses:
            entry_date = datetime.strptime(entry["date"], "%Y-%m-%d")

            if selected_category != "Все" and entry["category"] != selected_category:
                continue
            if start_date and entry_date < start_date:
                continue
            if end_date and entry_date > end_date:
                continue

            visible_total += entry["amount"]
            self.tree.insert("", "end", values=(entry["date"], entry["category"], f"{entry['amount']:.2f}"))

        self.result_label.config(text=f"Итого: {visible_total:.2f} ₽")

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()