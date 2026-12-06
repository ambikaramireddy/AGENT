"""Tool 3: safe math. Never uses eval()/exec(); expressions are walked via the AST."""
import ast
import math
import operator
import re
import statistics

MAX_EXPONENT = 1000
MAX_FACTORIAL = 500


class CalculationError(Exception):
    pass


def _nums(*args):
    if len(args) == 1 and isinstance(args[0], (list, tuple)):
        return list(args[0])
    return list(args)


def _factorial(n):
    if n != int(n) or n < 0 or n > MAX_FACTORIAL:
        raise CalculationError(f"factorial needs an integer between 0 and {MAX_FACTORIAL}")
    return math.factorial(int(n))


FUNCTIONS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "exp": math.exp,
    "abs": abs, "round": round, "floor": math.floor, "ceil": math.ceil,
    "factorial": _factorial, "pow": pow,
    "min": lambda *a: min(_nums(*a)), "max": lambda *a: max(_nums(*a)),
    "sum": lambda *a: sum(_nums(*a)),
    "mean": lambda *a: statistics.mean(_nums(*a)),
    "median": lambda *a: statistics.median(_nums(*a)),
}
CONSTANTS = {"pi": math.pi, "e": math.e}
BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod, ast.Pow: operator.pow,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.Name) and node.id in CONSTANTS:
        return CONSTANTS[node.id]
    if isinstance(node, (ast.List, ast.Tuple)):
        return [_eval(x) for x in node.elts]
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return UNARY_OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in BIN_OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise CalculationError("Exponent too large.")
        return BIN_OPS[type(node.op)](left, right)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS:
        if node.keywords:
            raise CalculationError("Keyword arguments are not supported.")
        return FUNCTIONS[node.func.id](*[_eval(a) for a in node.args])
    raise CalculationError("Unsupported or unsafe expression.")


def normalize(expr: str) -> str:
    expr = expr.strip().rstrip("=?.").strip()
    expr = expr.replace("^", "**").replace("×", "*").replace("÷", "/").replace("−", "-")
    expr = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", expr)               # 25,000 -> 25000
    expr = re.sub(r"(\d+(?:\.\d+)?)\s*%\s*of\s*", r"(\1/100)*", expr, flags=re.I)  # 18% of -> (18/100)*
    expr = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"(\1/100)", expr)            # 18% -> (18/100)
    return expr


def safe_eval(expr: str):
    """Evaluate a math expression safely. Raises CalculationError on anything unsafe/invalid."""
    expr = normalize(expr)
    if not expr or len(expr) > 500:
        raise CalculationError("Empty or too long expression.")
    try:
        tree = ast.parse(expr, mode="eval")
        return _eval(tree)
    except CalculationError:
        raise
    except ZeroDivisionError:
        raise CalculationError("Division by zero.")
    except (SyntaxError, ValueError, TypeError, OverflowError, statistics.StatisticsError) as exc:
        raise CalculationError(f"Could not evaluate expression ({exc}).")


def format_number(value) -> str:
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        if value == int(value) and abs(value) < 1e15:
            return f"{int(value):,}"
        return f"{value:,.6f}".rstrip("0").rstrip(".")
    return str(value)


# ---------------- algebra (SymPy, with a strict whitelist) ----------------
_ALLOWED_NAMES = {"x", "y", "z", "t", "n", "a", "b", "c", "sqrt", "sin", "cos", "tan",
                  "log", "exp", "pi", "e"}


def solve_equation(equation: str, variable: str = "x") -> str:
    import sympy as sp
    from sympy.parsing.sympy_parser import (implicit_multiplication_application,
                                            parse_expr, standard_transformations)

    equation = equation.replace("^", "**")
    if equation.count("=") != 1 or len(equation) > 200:
        raise CalculationError("Provide a single equation like 2*x + 3 = 11.")
    if not re.fullmatch(r"[A-Za-z0-9_+\-*/().=\s]+", equation):
        raise CalculationError("Equation contains unsupported characters.")
    names = set(re.findall(r"[A-Za-z_]+", equation))
    if not names <= _ALLOWED_NAMES:
        raise CalculationError(f"Unsupported names in equation: {sorted(names - _ALLOWED_NAMES)}")
    if variable not in _ALLOWED_NAMES or len(variable) != 1:
        raise CalculationError("Unsupported variable.")

    local = {n: sp.Symbol(n) for n in "xyztnabc"}
    local.update({"sqrt": sp.sqrt, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
                  "log": sp.log, "exp": sp.exp, "pi": sp.pi, "e": sp.E})
    transforms = standard_transformations + (implicit_multiplication_application,)
    lhs, rhs = equation.split("=")
    try:
        eq = sp.Eq(parse_expr(lhs, local_dict=local, transformations=transforms),
                   parse_expr(rhs, local_dict=local, transformations=transforms))
        solutions = sp.solve(eq, local[variable])
    except Exception as exc:
        raise CalculationError(f"Could not solve the equation ({exc}).")
    if not solutions:
        return f"No solution found for {variable}."
    return f"{variable} = " + ", ".join(str(sp.nsimplify(s)) for s in solutions)


# ---------------- tool entry point ----------------
_PREFIX = re.compile(r"^(what\s+is|what's|calculate|compute|evaluate|solve|find)\s*:?\s*", re.I)


def run(query: str, session_id: str | None = None, history: list[dict] | None = None) -> dict:
    # 1) fast path: the query already is a plain expression -> no LLM needed
    direct = _PREFIX.sub("", query.strip())
    try:
        value = safe_eval(direct)
        return {"answer": f"**Result:** `{format_number(value)}`\n\nExpression: `{normalize(direct)}`",
                "sources": []}
    except CalculationError:
        pass

    # 2) let the LLM translate natural language into a safe expression/equation
    from services.llm_service import ask_json

    try:
        plan = ask_json("You convert math requests to JSON.\n" + _plan_prompt(), query)
    except Exception as exc:
        return {"answer": f"I couldn't interpret that as a calculation ({exc}).", "sources": []}

    mode = plan.get("mode")
    try:
        if mode == "expression":
            expr = str(plan.get("expression", ""))
            value = safe_eval(expr)
            return {"answer": f"**Result:** `{format_number(value)}`\n\nExpression: `{normalize(expr)}`",
                    "sources": []}
        if mode == "equation":
            eq = str(plan.get("equation", ""))
            result = solve_equation(eq, str(plan.get("variable", "x")))
            return {"answer": f"**Solution:** `{result}`\n\nEquation: `{eq}`", "sources": []}
    except CalculationError as exc:
        return {"answer": f"Sorry, I couldn't compute that: {exc}", "sources": []}

    return {"answer": f"That calculation isn't supported: {plan.get('reason', 'unknown reason')}.",
            "sources": []}


def _plan_prompt() -> str:
    from utils.prompts import CALC_PLAN_SYSTEM
    return CALC_PLAN_SYSTEM
