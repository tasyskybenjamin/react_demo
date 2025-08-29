#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具集合使用示例
演示搜索、计算和ReAct代理功能
"""

from search import search
from calculator import calculate, safe_calculate
from react_agent import ReActAgent
from openai_react_agent import OpenAIReActAgent
from agent_executor import AgentExecutor, create_agent_executor


def demo_search():
    """演示搜索功能"""
    print("=== 搜索功能演示 ===")

    queries = [
        "Python编程语言",
        "人工智能发展历史",
        "机器学习算法"
    ]

    for query in queries:
        print(f"\n搜索: {query}")
        result = search(query)
        print(f"结果: {result}")
        print("-" * 50)


def demo_calculator():
    """演示计算器功能"""
    print("\n=== 计算器功能演示 ===")

    # 基本计算示例
    expressions = [
        "2 + 3 * 4",
        "(10 + 5) / 3",
        "2 ** 8",
        "sin(0) + cos(0)",
        "sqrt(16) * 2",
        "log(2.718281828)"
    ]

    print("\n--- calculate 函数（支持数学函数）---")
    for expr in expressions:
        result = calculate(expr)
        print(f"{expr} = {result}")

    print("\n--- safe_calculate 函数（更安全）---")
    safe_expressions = [
        "2 + 3 * 4",
        "(10 + 5) / 3",
        "2 ** 8",
        "-5 + 10"
    ]

    for expr in safe_expressions:
        result = safe_calculate(expr)
        print(f"{expr} = {result}")


def demo_react_agent():
    """演示ReAct代理功能"""
    print("\n=== ReAct 代理演示 ===")

    agent = ReActAgent()

    # 演示问题
    questions = [
        "计算 25 * 4 + 18",
        "什么是深度学习？"
    ]

    for question in questions:
        print(f"\n问题: {question}")
        print("=" * 40)
        answer = agent.process_question(question, interactive=False)
        print(f"\n最终答案: {answer}")
        print("-" * 50)


def demo_openai_react_agent():
    """演示OpenAI ReAct代理功能"""
    print("\n=== OpenAI ReAct 代理演示 ===")

    try:
        agent = OpenAIReActAgent()

        # 演示问题
        questions = [
            "中国的首都是什么？",
            "计算 15 * 8 + 32 的结果"
        ]

        for question in questions:
            print(f"\n问题: {question}")
            print("=" * 40)
            answer = agent.process_question(question, verbose=True)
            print(f"\n✅ 最终答案: {answer}")
            print("-" * 50)

            # 重置代理状态
            agent.reset()

    except ValueError as e:
        print(f"配置错误: {e}")
        print("请确保已设置 OPENAI_API_KEY 环境变量")
    except Exception as e:
        print(f"运行错误: {e}")


def demo_agent_executor():
    """演示Agent执行器功能"""
    print("\n=== Agent执行器演示 ===")

    # 测试案例
    test_cases = [
        {
            "goal": "搜索人工智能的定义",
            "agent_type": "basic",
            "description": "基础代理 - 搜索任务"
        },
        {
            "goal": "计算 (25 + 15) * 2 的结果",
            "agent_type": "basic",
            "description": "基础代理 - 计算任务"
        }
    ]

    # 如果有OpenAI API密钥，添加更复杂的测试案例
    try:
        import os
        if os.getenv("OPENAI_API_KEY"):
            test_cases.append({
                "goal": "搜索机器学习的相关信息，然后计算 10 * 5 + 20",
                "agent_type": "openai",
                "description": "OpenAI代理 - 复合任务"
            })
    except:
        pass

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"测试案例 {i}: {test_case['description']}")
        print(f"目标: {test_case['goal']}")
        print('='*60)

        try:
            executor = create_agent_executor(test_case['agent_type'], max_epochs=10)
            result = executor.execute(test_case['goal'])
            print(f"\n🎯 执行完成: {result}")
        except Exception as e:
            print(f"❌ 执行失败: {e}")

        if i < len(test_cases):
            input("\n按回车键继续下一个测试...")

        print("-" * 60)


def interactive_demo():
    """交互式演示"""
    print("\n=== 交互式工具选择 ===")

    while True:
        print("\n请选择要使用的工具:")
        print("1. 搜索功能")
        print("2. 计算器功能")
        print("3. ReAct代理")
        print("4. 退出")

        choice = input("请输入选择 (1-4): ").strip()

        if choice == "1":
            query = input("请输入搜索关键词: ")
            result = search(query)
            print(f"搜索结果: {result}")

        elif choice == "2":
            expression = input("请输入数学表达式: ")
            print("选择计算器类型:")
            print("1. 标准计算器 (支持数学函数)")
            print("2. 安全计算器 (仅基本运算)")

            calc_choice = input("请选择 (1/2): ").strip()

            if calc_choice == "1":
                result = calculate(expression)
            else:
                result = safe_calculate(expression)

            print(f"计算结果: {result}")

        elif choice == "3":
            agent = ReActAgent()
            question = input("请输入您的问题: ")

            print("选择模式:")
            print("1. 自动模式")
            print("2. 交互模式")

            mode_choice = input("请选择 (1/2): ").strip()
            interactive_mode = mode_choice == "2"

            answer = agent.process_question(question, interactive=interactive_mode)
            print(f"最终答案: {answer}")

        elif choice == "4":
            print("感谢使用！")
            break

        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    print("工具集合使用示例")
    print("=" * 50)

    # 运行所有演示
    demo_search()
    demo_calculator()
    demo_react_agent()
    demo_openai_react_agent()
    demo_agent_executor()

    # 交互式演示
    interactive_demo()
