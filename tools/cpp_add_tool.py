from client.rpc_client import RpcClient
from tools.registry import register_tool
from observability.logger import get_logger
import ast
import operator

logger = get_logger(__name__)
client = RpcClient()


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
    """计算数学表达式并返回结果。

    适用场景：用户需要计算加减乘除、乘方等数学运算时使用。
    支持运算符：+（加）、-（减）、*（乘）、/（除）、**（乘方）。
    输入格式：字符串形式的数学表达式，例如 "3+5"、"2**8"、"(3+4)*2"。
    返回值：直接返回计算的数字结果，不要汉字，不要放在box或者括号之内。
    注意：仅支持纯数学表达式，不支持变量或函数名。
    """
    logger.info(f"calculator tool is called, with expr={expr}")
    try:
        result = safe_eval(expr)
        return str(result)
    except Exception as e:
        return f"计算错误: {str(e)}"
