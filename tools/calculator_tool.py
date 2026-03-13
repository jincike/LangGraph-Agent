from tools.registry import register_tool
from observability.logger import get_logger
import ast
import math
import operator

logger = get_logger(__name__)

MAX_EXPR_LENGTH = 256
MAX_ABS_RESULT = 10**12


def safe_eval(expr: str) -> float:
    """安全的表达式计算，避免代码注入"""
    bin_ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
    }
    unary_ops = {
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def validate_number(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Unsupported constant type: {type(value).__name__}")
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError("Result is not finite")
        if abs(value) > MAX_ABS_RESULT:
            raise ValueError("Result exceeds allowed numeric range")
        return value

    def eval_node(node):
        if isinstance(node, ast.Constant):
            return validate_number(node.value)
        elif isinstance(node, ast.Num):  # compatibility for older Python AST variants
            return validate_number(node.n)
        elif isinstance(node, ast.BinOp):
            op = bin_ops.get(type(node.op))
            if op is None:
                raise ValueError(f"Unsupported binary operator: {type(node.op).__name__}")
            return validate_number(op(eval_node(node.left), eval_node(node.right)))
        elif isinstance(node, ast.UnaryOp):
            op = unary_ops.get(type(node.op))
            if op is None:
                raise ValueError(f"Unsupported unary operator: {type(node.op).__name__}")
            return validate_number(op(eval_node(node.operand)))
        else:
            raise ValueError(f"Unsupported expression: {type(node).__name__}")

    try:
        if not isinstance(expr, str):
            raise ValueError("Expression must be a string")
        expr = expr.strip()
        if not expr:
            raise ValueError("Expression cannot be empty")
        if len(expr) > MAX_EXPR_LENGTH:
            raise ValueError("Expression too long")

        tree = ast.parse(expr, mode="eval")
        return eval_node(tree.body)
    except ZeroDivisionError as e:
        raise ValueError("Division by zero") from e
    except Exception as e:
        raise ValueError(f"Invalid expression: {e}")


@register_tool(category="math", version="1.0")
def calculator(expr: str) -> str:
    """
    Evaluate a mathematical expression and return the result.
    Supports basic arithmetic: +, -, *, /, ** (power).

    Args:
        expr: Mathematical expression as string (e.g., "3+5", "2**8", "(3+4)*2")

    Returns:
        Calculation result as string

    Example: calculator("3+5") returns "8"
    """
    logger.info("calculator tool called, expr=%s", expr)
    try:
        result = safe_eval(expr)
        return str(result)
    except Exception as e:
        logger.error("calculator tool error: %s", e)
        raise
