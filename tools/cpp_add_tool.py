from client.rpc_client import CppClient
from tools.registry import register_tool
import ast
import operator

client = CppClient()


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
    """安全计算数学表达式，支持 +, -, *, /, ** 运算"""
    print("calculator tool is called")
    try:
        result = safe_eval(expr)
        return str(result)
    except Exception as e:
        return f"计算错误: {str(e)}"