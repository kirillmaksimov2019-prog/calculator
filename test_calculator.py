"""ПР3: unittest для 12 функций калькулятора (класс Calculator из calculator.py)."""
import math
import unittest

from calculator import Calculator


class CalculatorTestCase(unittest.TestCase):
    """Общая подготовка: новый калькулятор перед каждым тестом."""

    def setUp(self):
        self.calc = Calculator()


class TestArithmetic(CalculatorTestCase):
    # 1. Сложение
    def test_add(self):
        cases = [(2, 3, 5), (-2, 3, 1), (-2, -3, -5), (0, 0, 0)]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(self.calc.add(a, b), expected)

    def test_add_floats(self):
        self.assertAlmostEqual(self.calc.add(0.1, 0.2), 0.3, places=7)

    # 2. Вычитание
    def test_subtract(self):
        cases = [(5, 3, 2), (3, 5, -2), (-5, -3, -2), (7, 0, 7)]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(self.calc.subtract(a, b), expected)

    # 3. Умножение
    def test_multiply(self):
        cases = [(4, 3, 12), (-4, 3, -12), (-4, -3, 12), (5, 0, 0)]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(self.calc.multiply(a, b), expected)

    # 4. Деление
    def test_divide(self):
        self.assertEqual(self.calc.divide(10, 4), 2.5)
        self.assertEqual(self.calc.divide(-9, 3), -3)
        self.assertEqual(self.calc.divide(0, 5), 0)

    def test_divide_by_zero(self):
        with self.assertRaisesRegex(ZeroDivisionError, "ноль"):
            self.calc.divide(1, 0)

    # 5. Остаток от деления
    def test_modulo(self):
        cases = [(10, 3, 1), (9, 3, 0), (3, 10, 3), (-7, 3, 2)]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertEqual(self.calc.modulo(a, b), expected)

    def test_modulo_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            self.calc.modulo(5, 0)


class TestTrigonometry(CalculatorTestCase):
    # 6. Синус
    def test_sin_radians(self):
        self.assertAlmostEqual(self.calc.sin(0), 0.0, places=7)
        self.assertAlmostEqual(self.calc.sin(math.pi / 2), 1.0, places=7)
        self.assertAlmostEqual(self.calc.sin(math.pi), 0.0, places=7)

    def test_sin_degrees(self):
        self.assertAlmostEqual(self.calc.sin(30, degrees=True), 0.5, places=7)
        self.assertAlmostEqual(self.calc.sin(90, degrees=True), 1.0, places=7)
        self.assertAlmostEqual(self.calc.sin(180, degrees=True), 0.0, places=7)

    # 7. Косинус
    def test_cos_radians(self):
        self.assertAlmostEqual(self.calc.cos(0), 1.0, places=7)
        self.assertAlmostEqual(self.calc.cos(math.pi), -1.0, places=7)

    def test_cos_degrees(self):
        self.assertAlmostEqual(self.calc.cos(60, degrees=True), 0.5, places=7)
        self.assertAlmostEqual(self.calc.cos(90, degrees=True), 0.0, places=7)

    def test_sin_cos_identity(self):
        for x in (0.3, 1.0, 2.5, -4.0):
            with self.subTest(x=x):
                total = self.calc.sin(x) ** 2 + self.calc.cos(x) ** 2
                self.assertAlmostEqual(total, 1.0, places=7)


class TestPowerAndSqrt(CalculatorTestCase):
    # 8. Возведение в степень
    def test_power(self):
        self.assertEqual(self.calc.power(2, 10), 1024)
        self.assertEqual(self.calc.power(5, 0), 1)
        self.assertAlmostEqual(self.calc.power(2, -1), 0.5, places=7)
        self.assertAlmostEqual(self.calc.power(9, 0.5), 3.0, places=7)

    def test_power_zero_negative_exponent(self):
        with self.assertRaises(ZeroDivisionError):
            self.calc.power(0, -1)

    def test_power_negative_base_fractional_exponent(self):
        with self.assertRaises(ValueError):
            self.calc.power(-8, 0.5)

    # 9. Квадратный корень
    def test_sqrt(self):
        self.assertEqual(self.calc.sqrt(16), 4)
        self.assertEqual(self.calc.sqrt(0), 0)
        self.assertAlmostEqual(self.calc.sqrt(2), 1.41421356, places=7)

    def test_sqrt_negative(self):
        with self.assertRaisesRegex(ValueError, "отрицательного"):
            self.calc.sqrt(-1)


class TestRounding(CalculatorTestCase):
    # 10. Округление вниз
    def test_floor(self):
        cases = [(2.7, 2), (2.0, 2), (-2.1, -3), (-0.5, -1), (0.0, 0)]
        for x, expected in cases:
            with self.subTest(x=x):
                self.assertEqual(self.calc.floor(x), expected)

    # 11. Округление вверх
    def test_ceil(self):
        cases = [(2.1, 3), (2.0, 2), (-2.7, -2), (-0.5, 0), (0.0, 0)]
        for x, expected in cases:
            with self.subTest(x=x):
                self.assertEqual(self.calc.ceil(x), expected)

    def test_rounding_returns_int(self):
        self.assertIsInstance(self.calc.floor(2.5), int)
        self.assertIsInstance(self.calc.ceil(2.5), int)


class TestMemory(CalculatorTestCase):
    # 12. Работа с памятью
    def test_initial_value_is_zero(self):
        self.assertEqual(self.calc.memory_recall(), 0)

    def test_memory_add(self):
        self.calc.memory_add(15)
        self.calc.memory_add(5)
        self.assertEqual(self.calc.memory_recall(), 20)

    def test_memory_subtract(self):
        self.calc.memory_add(20)
        self.calc.memory_subtract(8)
        self.assertEqual(self.calc.memory_recall(), 12)

    def test_memory_store_overwrites(self):
        self.calc.memory_store(7)
        self.calc.memory_store(5)
        self.assertEqual(self.calc.memory_recall(), 5)

    def test_memory_clear(self):
        self.calc.memory_add(10)
        self.calc.memory_clear()
        self.assertEqual(self.calc.memory_recall(), 0)

    def test_memory_does_not_change_on_recall(self):
        self.calc.memory_add(3)
        self.calc.memory_recall()
        self.assertEqual(self.calc.memory_recall(), 3)

    def test_memory_is_per_instance(self):
        other = Calculator()
        self.calc.memory_add(1)
        self.assertEqual(other.memory_recall(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
