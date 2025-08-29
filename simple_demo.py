#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的工具集合演示
"""

import os
import dotenv

# 加载环境变量
dotenv.load_dotenv()

def test_search():
    """测试搜索功能"""
    print("=== 测试搜索功能 ===")
    try:
        from search import search
        result = search("Python编程语言")
        print("搜索成功!")
        print("结果:", result[:100] + "..." if len(result) > 100 else result)
        return True
    except Exception as e:
        print("搜索失败:", str(e))
        return False

def test_calculator():
    """测试计算器功能"""
    print("\n=== 测试计算器功能 ===")
    try:
        from calculator import calculate, safe_calculate

        # 测试基本计算
        result1 = calculate("2 + 3 * 4")
        result2 = safe_calculate("(10 + 5) / 3")

        print("calculate(2 + 3 * 4) =", result1)
        print("safe_calculate((10 + 5) / 3) =", result2)
        print("计算器测试成功!")
        return True
    except Exception as e:
        print("计算器测试失败:", str(e))
        return False

def test_basic_react_agent():
    """测试基础ReAct代理"""
    print("\n=== 测试基础ReAct代理 ===")
    try:
        from react_agent import ReActAgent
        agent = ReActAgent()

        # 简单的计算问题
        answer = agent.process_question("计算 5 + 3", interactive=False)
        print("ReAct代理回答:", answer)
        print("基础ReAct代理测试成功!")
        return True
    except Exception as e:
        print("基础ReAct代理测试失败:", str(e))
        return False

def test_openai_react_agent():
    """测试OpenAI ReAct代理"""
    print("\n=== 测试OpenAI ReAct代理 ===")
    try:
        from openai_react_agent import OpenAIReActAgent
        agent = OpenAIReActAgent()

        # 简单问题
        answer = agent.process_question("计算 2 + 2", verbose=False)
        print("OpenAI ReAct代理回答:", answer)
        print("OpenAI ReAct代理测试成功!")
        return True
    except ValueError as e:
        print("OpenAI配置错误:", str(e))
        return False
    except Exception as e:
        print("OpenAI ReAct代理测试失败:", str(e))
        return False

def test_agent_executor():
    """测试Agent执行器"""
    print("\n=== 测试Agent执行器 ===")
    try:
        from agent_executor import create_agent_executor

        # 创建基础代理执行器
        executor = create_agent_executor("basic", max_epochs=5)
        result = executor.execute("计算 3 * 4")
        print("Agent执行器结果:", result)
        print("Agent执行器测试成功!")
        return True
    except Exception as e:
        print("Agent执行器测试失败:", str(e))
        return False

def main():
    """主函数"""
    print("🚀 启动工具集合测试")
    print("=" * 50)

    # 检查环境变量
    print("检查环境变量:")
    serper_key = os.getenv("SERPER_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    print(f"SERPER_API_KEY: {'✅ 已设置' if serper_key else '❌ 未设置'}")
    print(f"OPENAI_API_KEY: {'✅ 已设置' if openai_key else '❌ 未设置'}")
    print()

    # 逐步测试各个功能
    tests = [
        ("计算器功能", test_calculator),
        ("搜索功能", test_search),
        ("基础ReAct代理", test_basic_react_agent),
        ("OpenAI ReAct代理", test_openai_react_agent),
        ("Agent执行器", test_agent_executor)
    ]

    results = {}
    for test_name, test_func in tests:
        print(f"\n🔍 正在测试: {test_name}")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} 测试出现异常: {e}")
            results[test_name] = False

        input("按回车键继续下一个测试...")

    # 显示测试结果总结
    print("\n" + "=" * 50)
    print("📊 测试结果总结:")
    for test_name, success in results.items():
        status = "✅ 通过" if success else "❌ 失败"
        print(f"  {test_name}: {status}")

    # 启动交互模式
    if any(results.values()):
        print("\n🎉 部分功能可用，启动交互模式...")
        interactive_mode()
    else:
        print("\n😞 所有测试都失败了，请检查配置")

def interactive_mode():
    """交互模式"""
    print("\n=== 交互模式 ===")

    while True:
        print("\n请选择要测试的功能:")
        print("1. 搜索功能")
        print("2. 计算器功能")
        print("3. 基础ReAct代理")
        print("4. 退出")

        choice = input("请输入选择 (1-4): ").strip()

        if choice == "1":
            query = input("请输入搜索关键词: ")
            try:
                from search import search
                result = search(query)
                print("搜索结果:", result)
            except Exception as e:
                print("搜索失败:", e)

        elif choice == "2":
            expression = input("请输入数学表达式: ")
            try:
                from calculator import calculate
                result = calculate(expression)
                print("计算结果:", result)
            except Exception as e:
                print("计算失败:", e)

        elif choice == "3":
            question = input("请输入问题: ")
            try:
                from react_agent import ReActAgent
                agent = ReActAgent()
                answer = agent.process_question(question, interactive=False)
                print("代理回答:", answer)
            except Exception as e:
                print("代理失败:", e)

        elif choice == "4":
            print("感谢使用！")
            break

        else:
            print("无效选择")

if __name__ == "__main__":
    main()
