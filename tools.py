import ast
import json
import math
import operator

import json5
from qwen_agent.tools.base import BaseTool, register_tool


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def calculate(expression):
    """只允许数字、括号和加减乘除，不执行任意 Python 代码。"""
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("表达式不能为空")
    if len(expression) > 200:
        raise ValueError("表达式过长")

    tree = ast.parse(expression, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 100:
        raise ValueError("表达式过于复杂")

    def check_number(value):
        if type(value) not in (int, float):
            raise ValueError("只允许数字")
        if abs(value) > 1e15 or not math.isfinite(value):
            raise ValueError("数字或结果超出范围")
        return value

    def evaluate(node):
        if isinstance(node, ast.Constant):
            return check_number(node.value)

        if isinstance(node, ast.UnaryOp):
            value = evaluate(node.operand)
            if isinstance(node.op, ast.UAdd):
                return value
            if isinstance(node.op, ast.USub):
                return -value

        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            left = evaluate(node.left)
            right = evaluate(node.right)
            return check_number(OPERATORS[type(node.op)](left, right))

        raise ValueError("只支持数字、括号和加减乘除")

    return evaluate(tree.body)


@register_tool("calculator")
class Calculator(BaseTool):
    description = (
        "用于精确计算数学表达式，支持数字、括号和加减乘除。"
        "用户提出数学计算任务时应调用此工具。"
    )

    parameters = [{
        "name": "expression",
        "type": "string",
        "description": "数学表达式，例如 12345*6789+24680",
        "required": True,
    }]

    def call(self, params: str, **kwargs) -> str:
        try:
            args = json5.loads(params) if isinstance(params, str) else params
            expression = args["expression"]
            result = calculate(expression)

            print(
                f"\n[工具实际执行] calculator({expression}) = {result}",
                flush=True,
            )
            return json.dumps(
                {"expression": expression, "result": result},
                ensure_ascii=False,
            )
        except Exception as exc:
            return json.dumps({"error": str(exc)}, ensure_ascii=False)


if __name__ == "__main__":
    tool = Calculator()
    print(tool.call('{"expression": "12345*6789+24680"}'))
