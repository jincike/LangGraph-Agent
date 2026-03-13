from tools.registry import register_tool
from observability.logger import get_logger
import ast
import operator

logger = get_logger(__name__)


def safe_eval(expr: str) -> float:
    """安全的表达式计算，避免代码注入"""
    ops = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
    }

    def eval_node(node):
        if isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.BinOp):
            return ops[type(node.op)](eval_node(node.left), eval_node(node.right))
        elif isinstance(node, ast.UnaryOp):
            return ops[type(node.op)](eval_node(node.operand))
        else:
            raise ValueError(f"Unsupported operation: {type(node)}")

    try:
        tree = ast.parse(expr, mode='eval')
        return eval_node(tree.body)
    except Exception as e:
        raise ValueError(f"Invalid expression: {e}")


@register_tool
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
    logger.info(f"calculator tool is called, with expr={expr}")
    try:
        result = safe_eval(expr)
        return str(result)
    except Exception as e:
        return f"计算错误: {str(e)}"
