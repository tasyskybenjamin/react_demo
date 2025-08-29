import re
from typing import Dict, Any, Optional
from search import search
from calculator import calculate


class ReActAgent:
    """
    ReAct (Reasoning + Acting) 代理实现
    结合推理和行动来解决问题
    """

    def __init__(self):
        self.max_iterations = 10  # 最大迭代次数，防止无限循环

        # ReAct Prompt定义
        self.react_prompt = """
You run in a loop of Thought, Action, Observation, Answer.

At the end of the loop you output an Answer

Use Thought to describe your thoughts about the question you have been asked.

Use Action to run one of the actions available to you.

Observation will be the result of running those actions.

Answer will be the result of analysing the Observation

Your available actions are:

calculate:
e.g. calculate: 4 * 7 / 3
Runs a calculation and returns the number - uses Python so be sure to use floating point syntax if necessary

search:
e.g. search: Django
Returns a real info from searching SerperAPI

Always look things up on search if you have the opportunity to do so.

Example session:

Question: What is the capital of China?

Thought: I should look up on SerperAPI

Action: search: What is the capital of China?

PAUSE

You will be called again with this:

Observation: China is a country. The capital is Beijing.

Thought: I think I have found the answer

Action: Beijing.

You should then call the appropriate action and determine the answer from the result

You then output:

Answer: The capital of China is Beijing

Example session

Question: What is the mass of Earth times 2?

Thought: I need to find the mass of Earth on search

Action: search : mass of earth

PAUSE

You will be called again with this:

Observation: mass of earth is 1,1944×10e25

Thought: I need to multiply this by 2

Action: calculate: 5.972e24 * 2

PAUSE

You will be called again with this:

Observation: 1,1944×10e25

If you have the answer, output it as the Answer.

Answer: The mass of Earth times 2 is 1,1944×10e25.

Now it's your turn:
""".strip()

    def parse_action(self, text: str) -> Optional[Dict[str, str]]:
        """
        解析动作文本，提取动作类型和参数
        """
        # 匹配 "Action: action_type: parameters" 格式
        action_pattern = r"Action:\s*(search|calculate):\s*(.+)"
        match = re.search(action_pattern, text, re.IGNORECASE)

        if match:
            action_type = match.group(1).lower()
            parameters = match.group(2).strip()
            return {"type": action_type, "parameters": parameters}

        return None

    def execute_action(self, action: Dict[str, str]) -> str:
        """
        执行指定的动作
        """
        action_type = action["type"]
        parameters = action["parameters"]

        try:
            if action_type == "search":
                result = search(parameters)
                return f"搜索结果: {result}"
            elif action_type == "calculate":
                result = calculate(parameters)
                if isinstance(result, (int, float)):
                    return f"计算结果: {result}"
                else:
                    return f"计算错误: {result}"
            else:
                return f"未知动作类型: {action_type}"
        except Exception as e:
            return f"执行动作时出错: {str(e)}"

    def process_question(self, question: str, interactive: bool = False) -> str:
        """
        处理问题，使用ReAct框架进行推理和行动

        :param question: 要处理的问题
        :param interactive: 是否使用交互模式（需要用户输入思考和动作）
        :return: 最终答案
        """
        if interactive:
            return self._interactive_process(question)
        else:
            return self._auto_process(question)

    def _interactive_process(self, question: str) -> str:
        """
        交互式处理模式，用户需要输入思考和动作
        """
        print(f"\n问题: {question}\n")
        print("请按照ReAct格式进行推理：")
        print("1. 输入您的思考 (Thought: ...)")
        print("2. 输入您的动作 (Action: search/calculate: ...)")
        print("3. 输入 'Answer: ...' 来给出最终答案")
        print("4. 输入 'quit' 退出\n")

        iteration = 0
        while iteration < self.max_iterations:
            iteration += 1
            print(f"--- 第 {iteration} 轮 ---")

            # 获取用户输入
            user_input = input("请输入: ").strip()

            if user_input.lower() == 'quit':
                return "用户退出了对话"

            # 检查是否是最终答案
            if user_input.lower().startswith('answer:'):
                answer = user_input[7:].strip()
                return f"最终答案: {answer}"

            # 解析并执行动作
            action = self.parse_action(user_input)
            if action:
                observation = self.execute_action(action)
                print(f"观察结果: {observation}\n")
            else:
                print("未识别到有效动作，请使用格式: Action: search/calculate: 参数\n")

        return "达到最大迭代次数，未能得到答案"

    def _auto_process(self, question: str) -> str:
        """
        自动处理模式，展示ReAct框架的工作流程
        """
        print(f"\n问题: {question}")
        print("\n=== ReAct 推理过程 ===")

        # 构建完整的ReAct推理过程输出
        react_steps = []

        # 这里是一个简化的自动推理示例
        # 实际应用中，这里应该集成大语言模型来生成思考和动作

        if "计算" in question or any(op in question for op in ['+', '-', '*', '/', '=', '乘', '除', '加', '减']):
            # 思考步骤
            thought = "这是一个计算问题，我需要使用计算功能来解决它。"
            react_steps.append(f"Thought: {thought}")
            print(f"Thought: {thought}")

            # 尝试提取数学表达式
            import re
            math_pattern = r'[\d+\-*/().\s]+'
            math_expr = re.findall(math_pattern, question)
            if math_expr:
                expr = ''.join(math_expr).strip()

                # 行动步骤
                action = f"calculate: {expr}"
                react_steps.append(f"Action: {action}")
                print(f"Action: {action}")

                # 执行计算
                result = calculate(expr)

                # 观察步骤
                observation = f"计算结果为: {result}"
                react_steps.append(f"Observation: {observation}")
                print(f"Observation: {observation}")

                # 最终答案
                answer = f"根据计算，{expr} = {result}"
                react_steps.append(f"Answer: {answer}")
                print(f"Answer: {answer}")

                # 返回完整的推理过程
                return "\n\n".join(react_steps)

        else:
            # 思考步骤
            thought = "这个问题需要搜索相关信息来获得准确答案。"
            react_steps.append(f"Thought: {thought}")
            print(f"Thought: {thought}")

            # 行动步骤
            action = f"search: {question}"
            react_steps.append(f"Action: {action}")
            print(f"Action: {action}")

            # 执行搜索
            result = search(question)

            # 观察步骤
            observation = f"搜索结果: {result}"
            react_steps.append(f"Observation: {observation}")
            print(f"Observation: {observation}")

            # 思考分析
            analysis_thought = "基于搜索结果，我可以提供一个综合的答案。"
            react_steps.append(f"Thought: {analysis_thought}")
            print(f"Thought: {analysis_thought}")

            # 最终答案
            answer = f"根据搜索结果，{result}"
            react_steps.append(f"Answer: {answer}")
            print(f"Answer: {answer}")

            # 返回完整的推理过程
            return "\n\n".join(react_steps)

    def demo(self):
        """
        演示ReAct代理的功能
        """
        print("=== ReAct 代理演示 ===")
        print(self.react_prompt)
        print("\n" + "="*50)

        # 演示问题
        demo_questions = [
            "中国的首都是什么？",
            "计算 15 * 8 + 32",
            "Python编程语言是什么时候发明的？"
        ]

        for i, question in enumerate(demo_questions, 1):
            print(f"\n--- 演示 {i} ---")
            answer = self.process_question(question, interactive=False)
            print(f"\n{answer}")
            print("-" * 30)


if __name__ == "__main__":
    agent = ReActAgent()

    print("选择模式:")
    print("1. 演示模式 - 查看ReAct代理如何工作")
    print("2. 交互模式 - 手动输入问题和推理步骤")
    print("3. 自动模式 - 输入问题，自动处理")

    choice = input("请选择模式 (1/2/3): ").strip()

    if choice == "1":
        agent.demo()
    elif choice == "2":
        question = input("请输入您的问题: ")
        answer = agent.process_question(question, interactive=True)
        print(f"\n最终结果: {answer}")
    elif choice == "3":
        question = input("请输入您的问题: ")
        answer = agent.process_question(question, interactive=False)
        print(f"\n{answer}")
    else:
        print("无效选择")
