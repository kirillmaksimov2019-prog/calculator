"""ПР3: тесты логики интерфейса (gui.py) без открытия окна.

CalculatorGUI создаётся в обход __init__ (там строятся виджеты), а
tk.StringVar заменяется простой заглушкой. Если tkinter не установлен,
тесты пропускаются.
"""
import unittest
from unittest import mock

try:
    import gui
    HAVE_TK = True
except ImportError:
    HAVE_TK = False


class FakeVar:
    """Замена tk.StringVar: хранит строку, умеет get/set."""

    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


def make_gui():
    g = gui.CalculatorGUI.__new__(gui.CalculatorGUI)
    g.calc = gui.Calculator()
    g.first_operand = None
    g.pending_op = None
    g.reset_next_input = False
    g.display_var = FakeVar("0")
    g.status_var = FakeVar("Память (M): 0")
    return g


def press(g, keys):
    """Нажать последовательность: цифры, '.', операции + - * / % ^ и '='."""
    for ch in keys:
        if ch.isdigit() or ch == ".":
            g.on_digit_or_dot(ch)
        elif ch == "=":
            g.calculate_equals()
        else:
            g.set_binary_operation(ch)


@unittest.skipUnless(HAVE_TK, "tkinter не установлен")
class GuiTestCase(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(gui.messagebox, "showerror")
        self.showerror = patcher.start()
        self.addCleanup(patcher.stop)
        self.g = make_gui()

    @property
    def shown(self):
        return self.g.display_var.get()


class TestInput(GuiTestCase):
    def test_digits_build_number(self):
        press(self.g, "123")
        self.assertEqual(self.shown, "123")

    def test_leading_zeros_collapse(self):
        press(self.g, "007")
        self.assertEqual(self.shown, "7")

    def test_single_decimal_point(self):
        press(self.g, "7.5.")
        self.assertEqual(self.shown, "7.5")

    def test_dot_first_gives_zero_dot(self):
        press(self.g, ".5")
        self.assertEqual(self.shown, "0.5")

    def test_backspace(self):
        press(self.g, "123")
        self.g.backspace()
        self.assertEqual(self.shown, "12")
        self.g.backspace()
        self.g.backspace()
        self.assertEqual(self.shown, "0")

    def test_toggle_sign(self):
        press(self.g, "5")
        self.g.toggle_sign()
        self.assertEqual(self.shown, "-5")
        self.g.toggle_sign()
        self.assertEqual(self.shown, "5")

    def test_toggle_sign_on_zero_does_nothing(self):
        self.g.toggle_sign()
        self.assertEqual(self.shown, "0")

    def test_clear_all_resets_state(self):
        press(self.g, "5+3")
        self.g.clear_all()
        self.assertEqual(self.shown, "0")
        self.assertIsNone(self.g.first_operand)
        self.assertIsNone(self.g.pending_op)


class TestBinaryOperations(GuiTestCase):
    def test_all_operations(self):
        cases = [("2+3=", "5"), ("9-4=", "5"), ("6*7=", "42"),
                 ("10/4=", "2.5"), ("10%3=", "1"), ("2^10=", "1024")]
        for keys, expected in cases:
            with self.subTest(keys=keys):
                self.g.clear_all()
                press(self.g, keys)
                self.assertEqual(self.shown, expected)

    def test_chain_is_evaluated_left_to_right(self):
        press(self.g, "2+3*4=")
        self.assertEqual(self.shown, "20")

    def test_float_result_is_rounded(self):
        press(self.g, "0.1+0.2=")
        self.assertEqual(self.shown, "0.3")

    def test_operator_can_be_replaced(self):
        press(self.g, "5+-3=")
        self.assertEqual(self.shown, "2")

    def test_equals_without_operation_does_nothing(self):
        press(self.g, "42=")
        self.assertEqual(self.shown, "42")

    def test_digit_after_result_starts_new_number(self):
        press(self.g, "2+3=7")
        self.assertEqual(self.shown, "7")

    def test_backspace_after_result_resets_display(self):
        press(self.g, "2+3=")
        self.g.backspace()
        self.assertEqual(self.shown, "0")


class TestUnaryOperations(GuiTestCase):
    def test_functions(self):
        cases = [("sin", "0", "0"), ("cos", "0", "1"), ("sqrt", "16", "4"),
                 ("floor", "3.8", "3"), ("ceil", "3.2", "4")]
        for op, keys, expected in cases:
            with self.subTest(op=op):
                self.g.clear_all()
                press(self.g, keys)
                self.g.apply_unary_operation(op)
                self.assertEqual(self.shown, expected)

    def test_floor_of_negative(self):
        press(self.g, "2.5")
        self.g.toggle_sign()
        self.g.apply_unary_operation("floor")
        self.assertEqual(self.shown, "-3")


class TestErrors(GuiTestCase):
    def test_divide_by_zero(self):
        press(self.g, "5/0=")
        self.assertTrue(self.showerror.called)
        self.assertEqual(self.shown, "0")

    def test_modulo_by_zero(self):
        press(self.g, "5%0=")
        self.assertTrue(self.showerror.called)

    def test_zero_to_negative_power(self):
        press(self.g, "0^")
        press(self.g, "1")
        self.g.toggle_sign()
        self.g.calculate_equals()
        self.assertTrue(self.showerror.called)

    def test_sqrt_of_negative(self):
        press(self.g, "9")
        self.g.toggle_sign()
        self.g.apply_unary_operation("sqrt")
        self.assertTrue(self.showerror.called)

    def test_invalid_number_in_display(self):
        self.g.display_var.set("abc")
        self.g.set_binary_operation("+")
        self.assertTrue(self.showerror.called)

    def test_state_is_reset_after_error(self):
        press(self.g, "5/0=")
        press(self.g, "2+2=")
        self.assertEqual(self.shown, "4")


class TestMemoryButtons(GuiTestCase):
    def test_m_plus_and_recall(self):
        press(self.g, "5")
        self.g.memory_action("M+")
        press(self.g, "3")
        self.g.memory_action("M+")
        self.g.memory_action("MR")
        self.assertEqual(self.shown, "8")

    def test_m_minus(self):
        press(self.g, "10")
        self.g.memory_action("M+")
        press(self.g, "4")
        self.g.memory_action("M-")
        self.g.memory_action("MR")
        self.assertEqual(self.shown, "6")

    def test_memory_clear(self):
        press(self.g, "5")
        self.g.memory_action("M+")
        self.g.memory_action("MC")
        self.g.memory_action("MR")
        self.assertEqual(self.shown, "0")

    def test_status_label(self):
        press(self.g, "5")
        self.g.memory_action("M+")
        self.assertEqual(self.g.status_var.get(), "Память (M): 5")
        self.g.memory_action("MC")
        self.assertEqual(self.g.status_var.get(), "Память (M): 0")

    def test_memory_with_invalid_number(self):
        self.g.display_var.set("abc")
        self.g.memory_action("M+")
        self.assertTrue(self.showerror.called)


class TestDisplayFormatting(GuiTestCase):
    def test_set_display_value(self):
        cases = [(5, "5"), (5.0, "5"), (2.5, "2.5"), (0.1 + 0.2, "0.3"),
                 (1e13, "1.000000e+13"), (1e-9, "1.000000e-09"), (0.0, "0")]
        for value, expected in cases:
            with self.subTest(value=value):
                self.g._set_display_value(value)
                self.assertEqual(self.shown, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)