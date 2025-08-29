import re
from typing import Dict, Callable, Any
from react_agent import ReActAgent
from openai_react_agent import OpenAIReActAgent
from search import search
from calculator import calculate

# 匹配Action的正则表达式
ACTION_REGEX = re.compile(r'^Action: (\w+): (.*)$')


class AgentExecutor:
    """Agent执行器"""

    def __init__(self, agent, tools: Dict[str, Callable], max_epochs: int = 10):
        """
        构造函数
        :param agent: Agent实例 (ReActAgent 或 OpenAIReActAgent)
        :param tools: 可用的工具列表
        :param max_epochs: 最大执行轮数,防止死循环
        """

        self.agent = agent
        self.tools = tools
        self.max_epochs = max_epochs

    def execute(self, goal: str) -> str:
        """
        执行Agent
        :param goal: 执行目标
        :return: 返回执行结果
        """

        i = 0
        prompt = goal
        print(f"[执行目标] {goal}")
        print("=" * 60)

        # 循环执行Agent
        # ReAct的本质就是一个 Thought->Action->Observation 的循环
        while i < self.max_epochs:
            # 更新执行轮数
            i += 1
            print(f"\n[第{i}轮]")

            # 执行Agent
            result = self.agent(prompt=prompt)
            print(f"[中间结果]\n{result}")

            # 检查是否包含最终答案
            if "Answer:" in result:
                # 提取最终答案
                answer_match = re.search(r"Answer:\s*(.+)", result, re.IGNORECASE | re.DOTALL)
                if answer_match:
                    final_answer = answer_match.group(1).strip()
                    print(f"\n[最终结果] {final_answer}")
                    return final_answer

            # 匹配需要调用的工具
            actions = [ACTION_REGEX.match(a.strip()) for a in result.split('\n') if ACTION_REGEX.match(a.strip())]

            # 如果无需执行Action,则返回最终结果
            if len(actions) == 0:
                # 检查是否有其他格式的动作
                action_patterns = [
                    r'Action:\s*(\w+):\s*(.+)',  # 标准格式
                    r'(\w+):\s*(.+)',  # 简化格式
                ]

                found_action = False
                for pattern in action_patterns:
                    matches = re.findall(pattern, result, re.IGNORECASE | re.MULTILINE)
                    for match in matches:
                        action_name, action_input = match
                        if action_name.lower() in ['search', 'calculate']:
                            actions = [(action_name.lower(), action_input.strip())]
                            found_action = True
                            break
                    if found_action:
                        break

                if not found_action:
                    result = self.agent.result() if hasattr(self.agent, 'result') else result
                    print(f"\n[最终结果] {result}")
                    return result

            # 解析Action及参数
            if isinstance(actions[0], tuple):
                action, action_input = actions[0]
            else:
                action, action_input = actions[0].groups()

            action = action.lower()  # 转换为小写以匹配工具名称

            if action not in self.tools:
                error_msg = f"Unknown action: {action}: {action_input}"
                print(f"[错误] {error_msg}")
                prompt = f"Observation: 错误 - 未知的动作类型: {action}。可用的动作: {list(self.tools.keys())}"
                continue

            print(f"[Execute Action]: {action} {action_input}")

            try:
                # 执行工具调用
                observation = self.tools[action](action_input)
                print(f"[Observation] {observation}")
                prompt = f"Observation: {observation}"
            except Exception as e:
                error_observation = f"执行动作时出错: {str(e)}"
                print(f"[Observation] {error_observation}")
                prompt = f"Observation: {error_observation}"

        return f"超出最大轮数({self.max_epochs})，终止执行"


def create_default_tools() -> Dict[str, Callable]:
    """
    创建默认工具集合
    :return: 工具字典
    """
    return {
        'search': search,
        'calculate': calculate
    }


def create_agent_executor(agent_type: str = "basic", max_epochs: int = 10) -> AgentExecutor:
    """
    创建Agent执行器的工厂函数
    :param agent_type: Agent类型 ("basic" 或 "openai")
    :param max_epochs: 最大执行轮数
    :return: AgentExecutor实例
    """
    tools = create_default_tools()

    if agent_type == "basic":
        agent = ReActAgent()
    elif agent_type == "openai":
        try:
            agent = OpenAIReActAgent()
        except ValueError as e:
            print(f"创建OpenAI Agent失败: {e}")
            print("回退到基础Agent")
            agent = ReActAgent()
    else:
        raise ValueError(f"未知的Agent类型: {agent_type}")

    return AgentExecutor(agent, tools, max_epochs)


def demo():
    """演示Agent执行器功能"""
    print("=== Agent执行器演示 ===")

    # 测试问题
    test_cases = [
        {
            "goal": "中国的首都是什么？",
            "agent_type": "basic"
        },
        {
            "goal": "计算 25 * 4 + 18 的结果",
            "agent_type": "basic"
        },
        {
            "goal": "搜索Python编程语言的相关信息，然后计算 2 + 3 * 4",
            "agent_type": "openai"
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"测试案例 {i}: {test_case['goal']}")
        print(f"使用Agent类型: {test_case['agent_type']}")
        print('='*80)

        try:
            executor = create_agent_executor(test_case['agent_type'])
            result = executor.execute(test_case['goal'])
            print(f"\n✅ 执行完成: {result}")
        except Exception as e:
            print(f"❌ 执行失败: {e}")

        input("\n按回车键继续下一个测试...")


def interactive_demo():
    """交互式演示"""
    print("\n=== 交互式Agent执行器 ===")

    print("选择Agent类型:")
    print("1. 基础ReAct代理")
    print("2. OpenAI ReAct代理")

    choice = input("请选择 (1/2): ").strip()
    agent_type = "openai" if choice == "2" else "basic"

    try:
        executor = create_agent_executor(agent_type)
        print(f"\n✅ 已创建{agent_type}类型的Agent执行器")
        print(f"最大执行轮数: {executor.max_epochs}")
        print(f"可用工具: {list(executor.tools.keys())}")

        while True:
            goal = input("\n请输入执行目标 (输入 'quit' 退出): ").strip()

            if goal.lower() == 'quit':
                print("感谢使用！")
                break

            if goal:
                try:
                    result = executor.execute(goal)
                    print(f"\n🎯 最终结果: {result}")
                except Exception as e:
                    print(f"❌ 执行出错: {e}")

                # 询问是否继续
                continue_choice = input("\n是否继续？(y/n): ").strip().lower()
                if continue_choice != 'y':
                    print("感谢使用！")
                    break
            else:
                print("请输入有效的执行目标")

    except Exception as e:
        print(f"❌ 创建Agent执行器失败: {e}")


if __name__ == "__main__":
    print("Agent执行器")
    print("=" * 50)

    print("选择模式:")
    print("1. 演示模式 - 运行预设测试案例")
    print("2. 交互模式 - 输入自定义目标")

    choice = input("请选择模式 (1/2): ").strip()

    if choice == "1":
        demo()
    elif choice == "2":
        interactive_demo()
    else:
        print("无效选择")
