import pytest

from tools.calculator import CalculationError, safe_eval, solve_equation, format_number


@pytest.mark.parametrize("expr,expected", [
    ("2 + 3 * 4", 14),
    ("18% * 25,000", 4500),
    ("18% of 25,000", 4500),
    ("7.5% of 200", 15),
    ("0.18 * 25000", 4500),
    ("2 ^ 10", 1024),
    ("mean(10, 20, 30)", 20),
    ("sqrt(144) + 1", 13),
    ("sum([1, 2, 3])", 6),
    ("100000 * (1 + 0.08) ** 10", pytest.approx(215892.499, rel=1e-6)),
])
def test_valid(expr, expected):
    assert safe_eval(expr) == expected


@pytest.mark.parametrize("expr", [
    "__import__('os').system('echo hi')",
    "open('/etc/passwd')",
    "().__class__.__bases__",
    "9 ** 9 ** 9",
    "10 ** 5000",
    "1 / 0",
    "lambda: 1",
    "'a' * 5",
    "",
])
def test_unsafe_or_invalid(expr):
    with pytest.raises(CalculationError):
        safe_eval(expr)


def test_equation():
    assert solve_equation("2*x + 3 = 11") == "x = 4"
    assert "x = " in solve_equation("x**2 = 9")


def test_equation_rejects_unsafe():
    with pytest.raises(CalculationError):
        solve_equation("__import__('os') = 1")


def test_format_number():
    assert format_number(4500.0) == "4,500"
    assert format_number(1234567) == "1,234,567"
    assert format_number(0.1 + 0.2) == "0.3"
