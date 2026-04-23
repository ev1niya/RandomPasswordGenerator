import random
import string
import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
import unittest
import sys


# ==================== БИЗНЕС-ЛОГИКА ====================

class PasswordManager:
    """Класс для управления генерацией паролей и историей"""
    
    def __init__(self, history_file="history.json"):
        self.history_file = history_file
        self.history = []
        self.load_history()

    def generate_password(self, length, use_digits, use_letters, use_symbols):
        """
        Генерация случайного пароля на основе параметров
        
        Args:
            length (int): длина пароля (4-128)
            use_digits (bool): использовать цифры
            use_letters (bool): использовать буквы
            use_symbols (bool): использовать спецсимволы
        
        Returns:
            str: сгенерированный пароль
        
        Raises:
            ValueError: при некорректных параметрах
        """
        # Валидация длины
        if length < 4:
            raise ValueError("Длина пароля должна быть не менее 4 символов")
        if length > 128:
            raise ValueError("Длина пароля должна быть не более 128 символов")
        
        # Сбор доступных символов
        chars = ""
        if use_digits:
            chars += string.digits
        if use_letters:
            chars += string.ascii_letters
        if use_symbols:
            chars += string.punctuation
        
        # Проверка, что выбран хотя бы один тип
        if not chars:
            raise ValueError("Выберите хотя бы один тип символов")
        
        # Гарантируем включение каждого выбранного типа
        password_chars = []
        if use_digits:
            password_chars.append(random.choice(string.digits))
        if use_letters:
            password_chars.append(random.choice(string.ascii_letters))
        if use_symbols:
            password_chars.append(random.choice(string.punctuation))
        
        # Добавляем остальные символы
        for _ in range(length - len(password_chars)):
            password_chars.append(random.choice(chars))
        
        # Перемешиваем для случайного порядка
        random.shuffle(password_chars)
        password = ''.join(password_chars)
        
        # Сохраняем в историю
        self.add_to_history(password, length, use_digits, use_letters, use_symbols)
        
        return password

    def add_to_history(self, password, length, use_digits, use_letters, use_symbols):
        """Добавление пароля в историю"""
        entry = {
            "id": len(self.history) + 1,
            "password": password,
            "length": length,
            "use_digits": use_digits,
            "use_letters": use_letters,
            "use_symbols": use_symbols,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.insert(0, entry)  # Новые записи в начало
        # Ограничиваем историю 50 записями
        if len(self.history) > 50:
            self.history = self.history[:50]
        self.save_history()

    def load_history(self):
        """Загрузка истории из JSON файла"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
                    # Обновляем ID для корректной нумерации
                    for i, entry in enumerate(self.history, 1):
                        entry["id"] = i
            except (json.JSONDecodeError, IOError):
                self.history = []
        else:
            self.history = []

    def save_history(self):
        """Сохранение истории в JSON файл"""
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=4, ensure_ascii=False)

    def clear_history(self):
        """Очистка всей истории"""
        self.history = []
        self.save_history()

    def get_history(self):
        """Получение всей истории"""
        return self.history


# ==================== GUI ПРИЛОЖЕНИЕ ====================

class PasswordGeneratorApp:
    """Графическое приложение для генерации паролей"""
    
    def __init__(self, root):
        self.manager = PasswordManager()
        self.root = root
        self.root.title("Генератор случайных паролей")
        self.root.geometry("800x650")
        self.root.resizable(True, True)
        
        # Переменные для хранения состояния
        self.password_length = tk.IntVar(value=12)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_letters = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)
        
        self.create_widgets()
        self.load_history_to_table()
    
    def create_widgets(self):
        """Создание всех виджетов интерфейса"""
        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        # ===== Фрейм настроек =====
        settings_frame = ttk.LabelFrame(main_frame, text="Настройки пароля", padding="15")
        settings_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Ползунок длины пароля
        ttk.Label(settings_frame, text="Длина пароля:", font=("Arial", 10)).grid(
            row=0, column=0, sticky=tk.W, pady=5
        )
        
        length_frame = ttk.Frame(settings_frame)
        length_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=10)
        
        self.length_scale = ttk.Scale(
            length_frame, 
            from_=4, 
            to=128, 
            orient=tk.HORIZONTAL,
            variable=self.password_length,
            command=self.update_length_label
        )
        self.length_scale.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.length_label = ttk.Label(length_frame, text="12", width=5, font=("Arial", 10, "bold"))
        self.length_label.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Чекбоксы
        checkbox_frame = ttk.Frame(settings_frame)
        checkbox_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Checkbutton(
            checkbox_frame, 
            text="✓ Цифры (0-9)", 
            variable=self.use_digits,
            style="Switch.TCheckbutton"
        ).pack(side=tk.LEFT, padx=10)
        
        ttk.Checkbutton(
            checkbox_frame, 
            text="✓ Буквы (A-Z, a-z)", 
            variable=self.use_letters
        ).pack(side=tk.LEFT, padx=10)
        
        ttk.Checkbutton(
            checkbox_frame, 
            text="✓ Спецсимволы (!@#$%^&*)", 
            variable=self.use_symbols
        ).pack(side=tk.LEFT, padx=10)
        
        # Кнопка генерации
        self.generate_btn = ttk.Button(
            settings_frame, 
            text="🔐 СГЕНЕРИРОВАТЬ ПАРОЛЬ 🔐", 
            command=self.generate_password,
            style="Accent.TButton"
        )
        self.generate_btn.grid(row=2, column=0, columnspan=2, pady=10)
        
        # ===== Фрейм результата =====
        result_frame = ttk.LabelFrame(main_frame, text="Сгенерированный пароль", padding="10")
        result_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.password_var = tk.StringVar()
        self.password_entry = ttk.Entry(
            result_frame, 
            textvariable=self.password_var, 
            font=("Courier", 14, "bold"),
            state="readonly",
            justify="center"
        )
        self.password_entry.pack(fill=tk.X, padx=5, pady=5, ipady=5)
        
        # Кнопка копирования
        copy_btn = ttk.Button(
            result_frame, 
            text="📋 Копировать в буфер обмена 📋", 
            command=self.copy_to_clipboard
        )
        copy_btn.pack(pady=5)
        
        # ===== Фрейм истории =====
        history_frame = ttk.LabelFrame(main_frame, text="История паролей (последние 50)", padding="10")
        history_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        history_frame.columnconfigure(0, weight=1)
        history_frame.rowconfigure(0, weight=1)
        
        # Таблица истории
        columns = ("ID", "Пароль", "Длина", "Цифры", "Буквы", "Символы", "Время")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=12)
        
        # Настройка заголовков
        self.tree.heading("ID", text="ID")
        self.tree.heading("Пароль", text="Пароль")
        self.tree.heading("Длина", text="Длина")
        self.tree.heading("Цифры", text="Цифры")
        self.tree.heading("Буквы", text="Буквы")
        self.tree.heading("Символы", text="Символы")
        self.tree.heading("Время", text="Время")
        
        # Настройка ширины колонок
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Пароль", width=200, anchor="w")
        self.tree.column("Длина", width=60, anchor="center")
        self.tree.column("Цифры", width=60, anchor="center")
        self.tree.column("Буквы", width=60, anchor="center")
        self.tree.column("Символы", width=60, anchor="center")
        self.tree.column("Время", width=150, anchor="center")
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(history_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Кнопки управления историей
        history_buttons_frame = ttk.Frame(history_frame)
        history_buttons_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(
            history_buttons_frame, 
            text="🔄 Обновить историю", 
            command=self.load_history_to_table
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            history_buttons_frame, 
            text="🗑️ Очистить историю", 
            command=self.clear_history
        ).pack(side=tk.LEFT, padx=5)
        
        # Настройка стилей
        style = ttk.Style()
        style.configure("Accent.TButton", font=("Arial", 11, "bold"))
        
        # Настройка весов для растягивания
        main_frame.rowconfigure(2, weight=1)
    
    def update_length_label(self, *args):
        """Обновление отображения текущей длины пароля"""
        self.length_label.config(text=str(int(self.password_length.get())))
    
    def generate_password(self):
        """Генерация пароля и отображение результата"""
        try:
            length = int(self.password_length.get())
            use_digits = self.use_digits.get()
            use_letters = self.use_letters.get()
            use_symbols = self.use_symbols.get()
            
            password = self.manager.generate_password(
                length, use_digits, use_letters, use_symbols
            )
            
            self.password_var.set(password)
            self.load_history_to_table()
            
            # Визуальный фидбек
            self.generate_btn.config(text="✅ СГЕНЕРИРОВАНО! ✅")
            self.root.after(2000, lambda: self.generate_btn.config(text="🔐 СГЕНЕРИРОВАТЬ ПАРОЛЬ 🔐"))
            
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
    
    def copy_to_clipboard(self):
        """Копирование пароля в буфер обмена"""
        password = self.password_var.get()
        if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Успех", "✅ Пароль скопирован в буфер обмена!")
        else:
            messagebox.showwarning("Предупреждение", "⚠️ Нет пароля для копирования. Сначала сгенерируйте пароль.")
    
    def load_history_to_table(self):
        """Загрузка истории из менеджера в таблицу"""
        # Очищаем таблицу
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        # Загружаем данные
        for entry in self.manager.get_history():
            self.tree.insert("", tk.END, values=(
                entry["id"],
                entry["password"],
                entry["length"],
                "✓" if entry["use_digits"] else "✗",
                "✓" if entry["use_letters"] else "✗",
                "✓" if entry["use_symbols"] else "✗",
                entry["timestamp"]
            ))
    
    def clear_history(self):
        """Очистка истории с подтверждением"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.manager.clear_history()
            self.load_history_to_table()
            messagebox.showinfo("Успех", "История очищена")


# ==================== ТЕСТИРОВАНИЕ ====================

class TestPasswordManager(unittest.TestCase):
    """Модульные тесты для PasswordManager"""
    
    def setUp(self):
        """Подготовка к тестам - создаём временный файл"""
        self.test_file = "test_history.json"
        self.manager = PasswordManager(self.test_file)
    
    def tearDown(self):
        """Очистка после тестов"""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
    
    # ===== ПОЗИТИВНЫЕ ТЕСТЫ =====
    def test_generate_valid_password_length(self):
        """Проверка генерации пароля корректной длины"""
        password = self.manager.generate_password(12, True, True, True)
        self.assertEqual(len(password), 12)
    
    def test_generate_only_digits(self):
        """Проверка генерации пароля только из цифр"""
        password = self.manager.generate_password(10, True, False, False)
        self.assertTrue(password.isdigit())
        self.assertEqual(len(password), 10)
    
    def test_generate_only_letters(self):
        """Проверка генерации пароля только из букв"""
        password = self.manager.generate_password(15, False, True, False)
        self.assertTrue(password.isalpha())
        self.assertEqual(len(password), 15)
    
    def test_generate_only_symbols(self):
        """Проверка генерации пароля только из спецсимволов"""
        password = self.manager.generate_password(8, False, False, True)
        for char in password:
            self.assertIn(char, string.punctuation)
    
    def test_generate_with_all_types(self):
        """Проверка генерации пароля со всеми типами символов"""
        password = self.manager.generate_password(20, True, True, True)
        # Проверяем, что есть хотя бы одна цифра, буква и спецсимвол
        has_digit = any(c.isdigit() for c in password)
        has_letter = any(c.isalpha() for c in password)
        has_symbol = any(c in string.punctuation for c in password)
        self.assertTrue(has_digit and has_letter and has_symbol)
    
    def test_save_to_history(self):
        """Проверка сохранения пароля в историю"""
        self.manager.generate_password(10, True, True, False)
        self.assertEqual(len(self.manager.get_history()), 1)
    
    def test_load_history_from_file(self):
        """Проверка загрузки истории из файла"""
        self.manager.generate_password(12, True, True, True)
        self.manager.save_history()
        
        new_manager = PasswordManager(self.test_file)
        self.assertEqual(len(new_manager.get_history()), 1)
    
    # ===== НЕГАТИВНЫЕ ТЕСТЫ =====
    def test_generate_too_short_password(self):
        """Проверка ошибки при слишком коротком пароле (<4)"""
        with self.assertRaises(ValueError) as context:
            self.manager.generate_password(3, True, True, True)
        self.assertIn("не менее 4", str(context.exception))
    
    def test_generate_too_long_password(self):
        """Проверка ошибки при слишком длинном пароле (>128)"""
        with self.assertRaises(ValueError) as context:
            self.manager.generate_password(129, True, True, True)
        self.assertIn("не более 128", str(context.exception))
    
    def test_no_characters_selected(self):
        """Проверка ошибки при отсутствии выбранных символов"""
        with self.assertRaises(ValueError) as context:
            self.manager.generate_password(12, False, False, False)
        self.assertIn("хотя бы один тип", str(context.exception))
    
    def test_load_corrupted_json(self):
        """Проверка обработки повреждённого JSON файла"""
        with open(self.test_file, "w") as f:
            f.write("{некорректный json файл{{{{")
        
        manager = PasswordManager(self.test_file)
        self.assertEqual(manager.get_history(), [])
    
    # ===== ГРАНИЧНЫЕ ТЕСТЫ =====
    def test_minimum_length_password(self):
        """Проверка генерации пароля минимальной длины (4 символа)"""
        password = self.manager.generate_password(4, True, True, True)
        self.assertEqual(len(password), 4)
    
    def test_maximum_length_password(self):
        """Проверка генерации пароля максимальной длины (128 символов)"""
        password = self.manager.generate_password(128, True, True, True)
        self.assertEqual(len(password), 128)
    
    def test_history_limit(self):
        """Проверка ограничения истории (не более 50 записей)"""
        for i in range(60):
            self.manager.generate_password(8, True, False, False)
        
        history = self.manager.get_history()
        self.assertLessEqual(len(history), 50)
    
    def test_history_order(self):
        """Проверка порядка записей в истории (новые сверху)"""
        self.manager.generate_password(8, True, False, False)
        self.manager.generate_password(10, True, True, False)
        
        history = self.manager.get_history()
        self.assertEqual(history[0]["length"], 10)
        self.assertEqual(history[1]["length"], 8)


# ==================== ЗАПУСК ПРИЛОЖЕНИЯ ====================

def run_tests():
    """Запуск всех тестов"""
    print("\n" + "="*60)
    print("ЗАПУСК ТЕСТИРОВАНИЯ")
    print("="*60)
    
    # Создаём тестовый набор
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestPasswordManager)
    
    # Запускаем тесты с подробным выводом
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "="*60)
    print(f"РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ:")
    print(f"  Всего тестов: {result.testsRun}")
    print(f"  Успешно: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"  Ошибок: {len(result.errors)}")
    print(f"  Провалено: {len(result.failures)}")
    print("="*60 + "\n")
    
    return result.wasSuccessful()

def main():
    """Главная функция для запуска приложения или тестов"""
    # Если передан аргумент --test, запускаем тесты
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        success = run_tests()
        sys.exit(0 if success else 1)
    
    # Иначе запускаем GUI приложение
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
