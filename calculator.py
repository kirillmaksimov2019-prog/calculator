"""Логика калькулятора: 12 операций из ТЗ (ПР2).

Класс Calculator вызывается из gui.py. Ошибки передаются исключениями,
которые интерфейс показывает пользователю:
  ZeroDivisionError - деление или остаток на ноль, 0 в отрицательной степени;
  ValueError        - корень из отрицательного числа и т.п.
"""
import math


class Calculator:

    def __init__(self):
        self.memory = 0.0

    # 1. Сложение
    def add(self, a: float, b: float) -> float:
        """Сложение: a + b."""
        return a + b

    # 2. Вычитание
    def subtract(self, a: float, b: float) -> float:
        """Вычитание: a - b."""
        return a - b

    # 3. Умножение
    def multiply(self, a: float, b: float) -> float:
        """Умножение: a * b."""
        return a * b

    # 4. Деление
    def divide(self, a: float, b: float) -> float:
        """Деление: a / b. При b == 0 бросает ZeroDivisionError."""
        if b == 0:
            raise ZeroDivisionError("Деление на ноль невозможно")
        return a / b

    # 5. Остаток от деления
    def modulo(self, a: float, b: float) -> float:
        """Остаток a % b. При b == 0 бросает ZeroDivisionError."""
        if b == 0:
            raise ZeroDivisionError("Остаток от деления на ноль невозможен")
        return a % b

    # 6. Синус (по умолчанию в радианах)
    def sin(self, x: float, degrees: bool = False) -> float:
        """Синус. По умолчанию x в радианах, degrees=True - в градусах."""
        return math.sin(math.radians(x) if degrees else x)

    # 7. Косинус (по умолчанию в радианах)
    def cos(self, x: float, degrees: bool = False) -> float:
        """Косинус. По умолчанию x в радианах, degrees=True - в градусах."""
        return math.cos(math.radians(x) if degrees else x)

    # 8. Возведение в степень
    def power(self, base: float, exp: float) -> float:
        """base ** exp. 0 в отрицательной степени -> ZeroDivisionError,
        отрицательное основание с дробной степенью -> ValueError."""
        if base == 0 and exp < 0:
            raise ZeroDivisionError("0 нельзя возводить в отрицательную степень")
        return math.pow(base, exp)

    # 9. Квадратный корень
    def sqrt(self, x: float) -> float:
        """Квадратный корень. При x < 0 бросает ValueError."""
        if x < 0:
            raise ValueError(
                "Невозможно извлечь квадратный корень из отрицательного числа"
            )
        return math.sqrt(x)

    # 10. Округление в меньшую сторону (floor)
    def floor(self, x: float) -> int:
        """Округление вниз."""
        return math.floor(x)

    # 11. Округление в большую сторону (ceil)
    def ceil(self, x: float) -> int:
        """Округление вверх."""
        return math.ceil(x)

    # 12. Работа с памятью (M+, M-, MR, MC, MS)
    def memory_add(self, value: float) -> None:
        """M+: прибавить value к памяти."""
        self.memory += value

    def memory_subtract(self, value: float) -> None:
        """M-: вычесть value из памяти."""
        self.memory -= value

    def memory_recall(self) -> float:
        """MR: прочитать значение из памяти."""
        return self.memory

    def memory_clear(self) -> None:
        """MC: очистить память."""
        self.memory = 0.0

    def memory_store(self, value: float) -> None:
        """MS: записать value в память (заменив старое значение)."""
        self.memory = value
