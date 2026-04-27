import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
import string
import hashlib  # Для хеширования паролей в истории (безопасность)

# --- 1. Создание элементов интерфейса ---

class PasswordGeneratorApp:
    def __init__(self, master):
        self.master = master
        master.title("Random Password Generator")

        # --- Настройка параметров пароля ---
        self.length_label = tk.Label(master, text="Длина пароля:")
        self.length_label.grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)

        self.length_slider = ttk.Scale(master, from_=6, to=32, orient=tk.HORIZONTAL, command=self.update_length)
        self.length_slider.set(12)  # Начальное значение
        self.length_slider.grid(row=0, column=1, columnspan=2, sticky=tk.EW, padx=5, pady=5)

        self.length_value_label = tk.Label(master, text="12")  # Отображение текущей длины
        self.length_value_label.grid(row=0, column=3, sticky=tk.W, padx=5, pady=5)

        self.use_digits = tk.BooleanVar(value=True)
        self.digits_check = tk.Checkbutton(master, text="Цифры", variable=self.use_digits)
        self.digits_check.grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)

        self.use_letters = tk.BooleanVar(value=True)
        self.letters_check = tk.Checkbutton(master, text="Буквы", variable=self.use_letters)
        self.letters_check.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)

        self.use_symbols = tk.BooleanVar(value=False)
        self.symbols_check = tk.Checkbutton(master, text="Спецсимволы", variable=self.use_symbols)
        self.symbols_check.grid(row=1, column=2, sticky=tk.W, padx=5, pady=5)

        # --- Кнопка генерации ---
        self.generate_button = tk.Button(master, text="Сгенерировать пароль", command=self.generate_password)
        self.generate_button.grid(row=2, column=0, columnspan=4, pady=10)

        # --- Отображение сгенерированного пароля ---
        self.password_label = tk.Label(master, text="Сгенерированный пароль:")
        self.password_label.grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)

        self.password_entry = tk.Entry(master, show="*")  # Маскировка пароля
        self.password_entry.grid(row=3, column=1, columnspan=3, sticky=tk.EW, padx=5, pady=5)
        self.password_entry.bind("<Button-1>", self.copy_password) # Копирование по клику

        # --- Таблица истории ---
        self.history_label = tk.Label(master, text="История паролей:")
        self.history_label.grid(row=4, column=0, columnspan=4, pady=5)

        self.history_tree = ttk.Treeview(master, columns=("Пароль", "Дата"), show="headings")
        self.history_tree.heading("Пароль", text="Пароль")
        self.history_tree.heading("Дата", text="Дата")
        self.history_tree.column("Пароль", width=150)
        self.history_tree.column("Дата", width=100)
        self.history_tree.grid(row=5, column=0, columnspan=4, padx=5, pady=5)

        # --- Загрузка истории при запуске ---
        self.history_file = "password_history.json"
        self.load_history()

    def update_length(self, value):
        """Обновляет отображение длины пароля при изменении ползунка."""
        self.length_value_label.config(text=str(int(float(value))))

    def generate_password(self):
        """Генерирует пароль на основе выбранных параметров."""
        length = int(self.length_slider.get())
        characters = ""
        if self.use_digits.get():
            characters += string.digits
        if self.use_letters.get():
            characters += string.ascii_letters
        if self.use_symbols.get():
            characters += string.punctuation

        if not characters:
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов.")
            return

        password = ''.join(random.choice(characters) for _ in range(length))
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, password)
        self.add_to_history(password)

    def copy_password(self, event):
        """Копирует пароль в буфер обмена при клике на поле ввода."""
        password = self.password_entry.get()
        if password:
            self.master.clipboard_clear()
            self.master.clipboard_append(password)
            messagebox.showinfo("Информация", "Пароль скопирован в буфер обмена.")

    def add_to_history(self, password):
        """Добавляет пароль в историю и сохраняет ее."""
        import datetime
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()  # Хеширование
        self.history_tree.insert("", tk.END, values=(hashed_password, now))  # Сохраняем хеш
        self.save_history()

    def load_history(self):
        """Загружает историю из файла."""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r") as f:
                    history = json.load(f)
                    for item in history:
                        self.history_tree.insert("", tk.END, values=(item["password"], item["date"]))
            except json.JSONDecodeError:
                messagebox.showerror("Ошибка", "Ошибка при загрузке истории. Файл поврежден.")

    def save_history(self):
        """Сохраняет историю в файл."""
        history = []
        for item in self.history_tree.get_children():
            password_hash, date = self.history_tree.item(item, "values")
            history.append({"password": password_hash, "date": date})  # Сохраняем хеш
        with open(self.history_file, "w") as f:
            json.dump(history, f, indent=4)


# --- 2. Использование random для генерации (внутри generate_password) ---
# (см. generate_password() выше)

# --- 3. Добавление сохранения истории в JSON и загрузку обратно (load_history, save_history, add_to_history) ---
# (см. load_history(), save_history(), add_to_history() выше)

# --- 4. Проверка корректности ввода (в generate_password) ---
# (проверка на выбор хотя бы одного типа символов в generate_password)

# --- Запуск приложения ---
root = tk.Tk()
app = PasswordGeneratorApp(root)
root.mainloop()
