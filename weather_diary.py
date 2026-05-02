import tkinter as tk
from tkinter import ttk, messagebox
import json
from datetime import datetime

FILENAME = "weather_data.json"

class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary / Дневник погоды")
        self.data = []
        self.load_data()

        # ---------- Фрейм ввода ----------
        input_frame = ttk.LabelFrame(root, text="Новая запись")
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.entry_date = ttk.Entry(input_frame)
        self.entry_date.grid(row=0, column=1, sticky="ew", padx=5, pady=2)

        ttk.Label(input_frame, text="Температура:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.entry_temp = ttk.Entry(input_frame)
        self.entry_temp.grid(row=1, column=1, sticky="ew", padx=5, pady=2)

        ttk.Label(input_frame, text="Описание:").grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.entry_desc = ttk.Entry(input_frame)
        self.entry_desc.grid(row=2, column=1, sticky="ew", padx=5, pady=2)

        self.precip_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(input_frame, text="Осадки", variable=self.precip_var).grid(row=3, column=0, columnspan=2, pady=5)

        ttk.Button(input_frame, text="Добавить запись", command=self.add_entry).grid(row=4, column=0, columnspan=2, pady=5)
        input_frame.columnconfigure(1, weight=1)

        # ---------- Фрейм фильтрации ----------
        filter_frame = ttk.LabelFrame(root, text="Фильтрация")
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Фильтр по дате:").grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.filter_date = ttk.Entry(filter_frame)
        self.filter_date.grid(row=0, column=1, sticky="ew", padx=5, pady=2)

        ttk.Label(filter_frame, text="Температура выше:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.filter_temp = ttk.Entry(filter_frame)
        self.filter_temp.grid(row=1, column=1, sticky="ew", padx=5, pady=2)

        ttk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(row=2, column=0, pady=5)
        ttk.Button(filter_frame, text="Сбросить фильтр", command=self.load_entries).grid(row=2, column=1, pady=5)
        filter_frame.columnconfigure(1, weight=1)

        # ---------- Таблица записей ----------
        tree_frame = ttk.Frame(root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("Дата", "Температура", "Описание", "Осадки")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Температура", text="Температура (°C)")
        self.tree.heading("Описание", text="Описание")
        self.tree.heading("Осадки", text="Осадки")
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.load_entries()

    # ---------- Валидация и добавление ----------
    def add_entry(self):
        date_str = self.entry_date.get().strip()
        temp_str = self.entry_temp.get().strip()
        desc = self.entry_desc.get().strip()

        # Проверка даты
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ДД.ММ.ГГГГ")
            return

        # Проверка температуры
        try:
            temp = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом!")
            return

        if not desc:
            messagebox.showerror("Ошибка", "Описание не может быть пустым!")
            return

        entry = {
            "date": date_str,
            "temperature": temp,
            "description": desc,
            "precipitation": self.precip_var.get()
        }
        self.data.append(entry)
        self.save_data()
        self.load_entries()

        # Очистка полей
        self.entry_date.delete(0, tk.END)
        self.entry_temp.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)
        self.precip_var.set(False)

    # ---------- Работа с таблицей ----------
    def load_entries(self, data=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
        source = data if data is not None else self.data
        for entry in source:
            precip = "Да" if entry.get("precipitation", False) else "Нет"
            self.tree.insert("", tk.END, values=(
                entry.get("date", ""),
                entry.get("temperature", ""),
                entry.get("description", ""),
                precip
            ))

    def apply_filter(self):
        filtered = self.data[:]
        filter_date = self.filter_date.get().strip()
        filter_temp = self.filter_temp.get().strip()

        if filter_date:
            filtered = [e for e in filtered if e.get("date", "") == filter_date]

        if filter_temp:
            try:
                min_temp = float(filter_temp)
                filtered = [e for e in filtered if float(e.get("temperature", 0)) > min_temp]
            except ValueError:
                messagebox.showerror("Ошибка", "Фильтр температуры должен быть числом!")
                return

        self.load_entries(filtered)

    # ---------- Сохранение / загрузка JSON ----------
    def save_data(self):
        try:
            with open(FILENAME, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    def load_data(self):
        try:
            with open(FILENAME, "r", encoding="utf-8") as f:
                self.data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.data = []

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()
