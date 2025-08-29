import re
import math
from typing import Union


def calculate(expression: str) -> Union[float, str]:
    """
    安全地计算数学表达式
    :param expression: 运算表达式（支持基本运算符和数学函数）
    :return: 计算结果或错误信息
    """

    # 移除空格
    expression = expression.replace(" ", "")

    # 检查表达式是否为空
    if not expression:
        return "错误：表达式不能为空"

    # 安全检查：只允许数字、运算符和数学函数
    allowed_chars = r'[0-9+\-*/().sincotanlgexpqrt]'
    if not re.match(f'^{allowed_chars}+$', expression):
        return "错误：表达式包含不允许的字符"

    # 替换数学函数为math模块的函数
    expression = expression.replace('sin', 'math.sin')
    expression = expression.replace('cos', 'math.cos')
    expression = expression.replace('tan', 'math.tan')
    expression = expression.replace('log', 'math.log')
    expression = expression.replace('exp', 'math.exp')
    expression = expression.replace('sqrt', 'math.sqrt')

    try:
        # 使用受限的命名空间进行计算
        allowed_names = {
            "__builtins__": {},
            "math": math,
        }

        result = eval(expression, allowed_names)

        # 检查结果是否为有效数字
        if isinstance(result, (int, float)):
            return float(result)
        else:
            return "错误：计算结果不是有效数字"

    except ZeroDivisionError:
        return "错误：除零错误"
    except ValueError as e:
        return f"错误：数值错误 - {str(e)}"
    except SyntaxError:
        return "错误：表达式语法错误"
    except Exception as e:
        return f"错误：计算失败 - {str(e)}"


def safe_calculate(expression: str) -> Union[float, str]:
    """
    更安全的计算函数，使用ast模块解析表达式
    :param expression: 运算表达式
    :return: 计算结果或错误信息
    """
    import ast
    import operator

    # 支持的运算符
    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def eval_node(node):
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.Num):  # Python < 3.8
            return node.n
        elif isinstance(node, ast.BinOp):
            left = eval_node(node.left)
            right = eval_node(node.right)
            return operators[type(node.op)](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = eval_node(node.operand)
            return operators[type(node.op)](operand)
        else:
            raise ValueError(f"不支持的操作: {type(node)}")

    try:
        # 解析表达式
        tree = ast.parse(expression, mode='eval')
        result = eval_node(tree.body)
        return float(result)
    except ZeroDivisionError:
        return "错误：除零错误"
    except ValueError as e:
        return f"错误：数值错误 - {str(e)}"
    except SyntaxError:
        return "错误：表达式语法错误"
    except Exception as e:
        return f"错误：计算失败 - {str(e)}"


if __name__ == "__main__":
    # 测试函数
    test_expressions = [
        "2 + 3",
        "10 - 4",
        "5 * 6",
        "15 / 3",
        "2 ** 3",
        "(2 + 3) * 4",
        "sin(0)",
        "cos(0)",
        "sqrt(16)",
        "log(2.718281828)",
        "1 / 0",  # 测试除零错误
        "2 + ",   # 测试语法错误
    ]

    print("=== 使用 calculate 函数测试 ===")
    for expr in test_expressions:
        result = calculate(expr)
        print(f"{expr} = {result}")

    print("\n=== 使用 safe_calculate 函数测试 ===")
    basic_expressions = [
        "2 + 3",
        "10 - 4",
        "5 * 6",
        "15 / 3",
        "2 ** 3",
        "(2 + 3) * 4",
        "1 / 0",  # 测试除零错误
        "2 + ",   # 测试语法错误
    ]

    for expr in basic_expressions:
        result = safe_calculate(expr)
        print(f"{expr} = {result}")
