import tkinter as tk
from tkinter import messagebox
from calculator import Calculator


class CalculatorGUI:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Калькулятор")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.calc = Calculator()
        self.first_operand = None
        self.pending_op = None
        self.reset_next_input = False

        self._create_display()
        self._create_buttons()
        self._bind_keys()

    def _create_display(self):
        self.status_var = tk.StringVar(value="Память (M): 0")
        status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            anchor="e",
            bg="#181825",
            fg="#a6adc8",
            font=("Consolas", 10),
            padx=12,
            pady=4,
        )
        status_label.pack(fill="x")

        self.display_var = tk.StringVar(value="0")
        display = tk.Entry(
            self.root,
            textvariable=self.display_var,
            justify="right",
            state="readonly",
            readonlybackground="#181825",
            fg="#cdd6f4",
            font=("Consolas", 24, "bold"),
            bd=0,
            highlightthickness=0,
        )
        display.pack(fill="x", ipady=12, padx=8, pady=(0, 8))

    def _update_memory_status(self):
        mem = self.calc.memory_recall()
        formatted = int(mem) if mem == int(mem) else round(mem, 6)
        self.status_var.set(f"Память (M): {formatted}")

    def _get_current_value(self) -> float:
        text = self.display_var.get().replace(",", ".")
        return float(text)

    def _set_display_value(self, value: float):
        if isinstance(value, int):
            self.display_var.set(str(value))
            return
        if abs(value) > 1e12 or (abs(value) < 1e-8 and value != 0):
            self.display_var.set(f"{value:.6e}")
        else:
            rounded = round(value, 10)
            if rounded == int(rounded):
                self.display_var.set(str(int(rounded)))
            else:
                self.display_var.set(str(rounded))

    def _show_error(self, message: str):
        messagebox.showerror("Ошибка вычисления", message)
        self.clear_all()

    def clear_all(self):
        self.first_operand = None
        self.pending_op = None
        self.reset_next_input = False
        self.display_var.set("0")

    def backspace(self):
        if self.reset_next_input:
            self.display_var.set("0")
            self.reset_next_input = False
            return
        current = self.display_var.get()
        if len(current) > 1:
            self.display_var.set(current[:-1])
        else:
            self.display_var.set("0")

    def on_digit_or_dot(self, char: str):
        current = self.display_var.get()

        if self.reset_next_input:
            current = "0"
            self.reset_next_input = False

        if char == ".":
            if "." in current:
                return
            self.display_var.set(current + ".")
        else:
            if current == "0":
                self.display_var.set(char)
            else:
                self.display_var.set(current + char)

    def toggle_sign(self):
        current = self.display_var.get()
        if current == "0":
            return
        if current.startswith("-"):
            self.display_var.set(current[1:])
        else:
            self.display_var.set("-" + current)

    def set_binary_operation(self, op: str):
        try:
            val = self._get_current_value()
        except ValueError:
            self._show_error("Некорректное число")
            return

        if self.first_operand is not None and self.pending_op is not None and not self.reset_next_input:
            self.calculate_equals()
            val = self._get_current_value()

        self.first_operand = val
        self.pending_op = op
        self.reset_next_input = True

    def calculate_equals(self):
        if self.first_operand is None or self.pending_op is None:
            return

        try:
            second = self._get_current_value()
            a = self.first_operand

            if self.pending_op == "+":
                res = self.calc.add(a, second)
            elif self.pending_op == "-":
                res = self.calc.subtract(a, second)
            elif self.pending_op == "*":
                res = self.calc.multiply(a, second)
            elif self.pending_op == "/":
                res = self.calc.divide(a, second)
            elif self.pending_op == "%":
                res = self.calc.modulo(a, second)
            elif self.pending_op == "^":
                res = self.calc.power(a, second)
            else:
                return

            self._set_display_value(res)
            self.first_operand = None
            self.pending_op = None
            self.reset_next_input = True
        except ZeroDivisionError as e:
            self._show_error(str(e))
        except Exception as e:
            self._show_error(f"Ошибка: {e}")

    def apply_unary_operation(self, op: str):
        try:
            x = self._get_current_value()
            if op == "sin":
                res = self.calc.sin(x)
            elif op == "cos":
                res = self.calc.cos(x)
            elif op == "sqrt":
                res = self.calc.sqrt(x)
            elif op == "floor":
                res = self.calc.floor(x)
            elif op == "ceil":
                res = self.calc.ceil(x)
            else:
                return

            self._set_display_value(res)
            self.reset_next_input = True
        except ValueError as e:
            self._show_error(str(e))
        except Exception as e:
            self._show_error(f"Ошибка: {e}")

    def memory_action(self, action: str):
        try:
            val = self._get_current_value()
            if action == "M+":
                self.calc.memory_add(val)
                self.reset_next_input = True
            elif action == "M-":
                self.calc.memory_subtract(val)
                self.reset_next_input = True
            elif action == "MR":
                self._set_display_value(self.calc.memory_recall())
                self.reset_next_input = True
            elif action == "MC":
                self.calc.memory_clear()
            self._update_memory_status()
        except ValueError:
            self._show_error("Некорректное число для работы с памятью")

    def _create_buttons(self):
        frame = tk.Frame(self.root, bg="#1e1e2e", padx=8, pady=4)
        frame.pack()

        btn_cfg = {
            "font": ("Segoe UI", 12, "bold"),
            "bd": 0,
            "width": 6,
            "height": 2,
            "activeforeground": "#ffffff",
        }

        # (текст, строка, колонка, цвет_фона, обработчик)
        buttons = [
            # Строка 0: Память (M+, M-, MR, MC, +/-)
            ("M+", 0, 0, "#313244", lambda: self.memory_action("M+")),
            ("M-", 0, 1, "#313244", lambda: self.memory_action("M-")),
            ("MR", 0, 2, "#313244", lambda: self.memory_action("MR")),
            ("MC", 0, 3, "#313244", lambda: self.memory_action("MC")),
            ("+/-", 0, 4, "#45475a", self.toggle_sign),

            # Строка 1: Функции (sin, cos, √, floor, ceil)
            ("sin", 1, 0, "#45475a", lambda: self.apply_unary_operation("sin")),
            ("cos", 1, 1, "#45475a", lambda: self.apply_unary_operation("cos")),
            ("√", 1, 2, "#45475a", lambda: self.apply_unary_operation("sqrt")),
            ("floor", 1, 3, "#45475a", lambda: self.apply_unary_operation("floor")),
            ("ceil", 1, 4, "#45475a", lambda: self.apply_unary_operation("ceil")),

            # Строка 2: 7, 8, 9, /, %
            ("7", 2, 0, "#585b70", lambda: self.on_digit_or_dot("7")),
            ("8", 2, 1, "#585b70", lambda: self.on_digit_or_dot("8")),
            ("9", 2, 2, "#585b70", lambda: self.on_digit_or_dot("9")),
            ("/", 2, 3, "#89b4fa", lambda: self.set_binary_operation("/")),
            ("%", 2, 4, "#89b4fa", lambda: self.set_binary_operation("%")),

            # Строка 3: 4, 5, 6, *, x^y
            ("4", 3, 0, "#585b70", lambda: self.on_digit_or_dot("4")),
            ("5", 3, 1, "#585b70", lambda: self.on_digit_or_dot("5")),
            ("6", 3, 2, "#585b70", lambda: self.on_digit_or_dot("6")),
            ("*", 3, 3, "#89b4fa", lambda: self.set_binary_operation("*")),
            ("x^y", 3, 4, "#89b4fa", lambda: self.set_binary_operation("^")),

            # Строка 4: 1, 2, 3, -, C
            ("1", 4, 0, "#585b70", lambda: self.on_digit_or_dot("1")),
            ("2", 4, 1, "#585b70", lambda: self.on_digit_or_dot("2")),
            ("3", 4, 2, "#585b70", lambda: self.on_digit_or_dot("3")),
            ("-", 4, 3, "#89b4fa", lambda: self.set_binary_operation("-")),
            ("C", 4, 4, "#f38ba8", self.clear_all),

            # Строка 5: 0, ., <-, +, =
            ("0", 5, 0, "#585b70", lambda: self.on_digit_or_dot("0")),
            (".", 5, 1, "#585b70", lambda: self.on_digit_or_dot(".")),
            ("<-", 5, 2, "#45475a", self.backspace),
            ("+", 5, 3, "#89b4fa", lambda: self.set_binary_operation("+")),
            ("=", 5, 4, "#a6e3a1", self.calculate_equals),
        ]

        for text, row, col, bg, cmd in buttons:
            fg = "#11111b" if bg in ("#89b4fa", "#a6e3a1", "#f38ba8") else "#cdd6f4"
            btn = tk.Button(
                frame,
                text=text,
                bg=bg,
                fg=fg,
                activebackground="#74c7ec",
                command=cmd,
                **btn_cfg,
            )
            btn.grid(row=row, column=col, padx=3, pady=3)

    def _bind_keys(self):
        for digit in "0123456789":
            self.root.bind(digit, lambda e, d=digit: self.on_digit_or_dot(d))
        self.root.bind(".", lambda e: self.on_digit_or_dot("."))
        self.root.bind("+", lambda e: self.set_binary_operation("+"))
        self.root.bind("-", lambda e: self.set_binary_operation("-"))
        self.root.bind("*", lambda e: self.set_binary_operation("*"))
        self.root.bind("/", lambda e: self.set_binary_operation("/"))
        self.root.bind("%", lambda e: self.set_binary_operation("%"))
        self.root.bind("^", lambda e: self.set_binary_operation("^"))
        self.root.bind("<Return>", lambda e: self.calculate_equals())
        self.root.bind("=", lambda e: self.calculate_equals())
        self.root.bind("<BackSpace>", lambda e: self.backspace())
        self.root.bind("<Escape>", lambda e: self.clear_all())


if __name__ == "__main__":
    root = tk.Tk()
    app = CalculatorGUI(root)
    root.mainloop()