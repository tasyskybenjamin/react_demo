# 建议：将所有 import 放在文件顶部
import os
import re
import uuid
import datetime
from typing import Dict, Any, Optional, List

from openai import OpenAI
from prompt import REACT_PROMPT  # 假设 REACT_PROMPT 是一个字符串常量
from search import search
from calculator import calculate
from memory import get_memory_instance, search_memory


class OpenAIReActAgent:
    """基于OpenAI API的ReAct智能代理"""

    def __init__(self,
                 model: str = "gpt-4.1-nano",
                 max_iterations: int = 10,
                 system_prompt: str = REACT_PROMPT):
        """
        构造函数
        :param model: 使用的OpenAI模型名称
        :param max_iterations: ReAct循环的最大迭代次数
        :param system_prompt: 用于初始化ReAct逻辑的系统提示
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("未找到OPENAI_API_KEY环境变量，请先设置OpenAI API密钥")

        self.client = OpenAI(
            api_key=api_key,
            base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        )

        self.model = model
        self.max_iterations = max_iterations
        self.system_prompt = system_prompt
        self.messages: List[Dict[str, str]] = [{"role": "system", "content": self.system_prompt}]

        self.session_active = False
        self.conversation_history: List[Dict[str, Any]] = []
        self.session_id: Optional[str] = None

    # ... parse_action, execute_action, _execute_memory_action 方法保持不变 ...
    def parse_action(self, text: str) -> Optional[Dict[str, str]]:
        """
        解析动作文本，提取动作类型和参数
        """
        # 匹配 "Action: action_type: parameters" 格式
        action_pattern = r"Action:\s*(search|calculate|memory|mcpserver):\s*(.+)"
        match = re.search(action_pattern, text, re.IGNORECASE | re.MULTILINE)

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
            elif action_type == "memory":
                result = self._execute_memory_action(parameters)
                return f"记忆检索结果: {result}"
            elif action_type == "mcpserver":
                result = self._execute_mcp_action(parameters)
                return f"MCP服务器结果: {result}"
            else:
                return f"未知动作类型: {action_type}"
        except Exception as e:
            return f"执行动作时出错: {str(e)}"

    def _execute_memory_action(self, query: str) -> str:
        """
        执行记忆动作，从数据库中检索相关信息
        :param query: 记忆查询内容
        :return: 检索到的相关信息
        """
        try:
            # 优先从数据库搜索历史对话
            db_result = search_memory(query, self.session_id if self.session_active else None, limit=5)

            # 如果数据库中没有找到，再从当前会话历史中搜索
            if "未找到" in db_result and self.session_active and self.conversation_history:
                query_lower = query.lower()
                relevant_memories = []

                for entry in self.conversation_history:
                    content_lower = entry["content"].lower()
                    # 检查是否包含查询关键词
                    if any(keyword.strip() in content_lower for keyword in query_lower.split() if len(keyword.strip()) > 1):
                        role = "用户" if entry["role"] == "user" else "助手"
                        timestamp = entry.get("timestamp", "未知时间")[:19]
                        relevant_memories.append(f"[当前会话][{timestamp}] {role}: {entry['content']}")

                if relevant_memories:
                    current_session_result = f"当前会话中找到 {len(relevant_memories)} 条相关记忆:\n" + "\n".join(relevant_memories[-3:])
                    return f"{db_result}\n\n{current_session_result}"

            return db_result

        except Exception as e:
            return f"记忆检索出错: {str(e)}"

    def _execute_mcp_action(self, parameters: str) -> str:
        """
        执行MCP服务器动作
        :param parameters: MCP操作参数
        :return: MCP服务器执行结果
        """
        try:
            # MCP服务器配置
            mcp_server_url = "http://mcphub-server.sankuai.com/mcphub-api/a8c4a10aed734a"

            # 这里是MCP服务器的实现
            # 实际实现需要根据具体的MCP服务器协议来完成

            # 解析参数，提取操作类型和具体参数
            if "read file" in parameters.lower():
                # 文件读取操作
                return f"[MCP服务器: {mcp_server_url}] 文件读取操作: {parameters}"
            elif "database" in parameters.lower():
                # 数据库操作
                return f"[MCP服务器: {mcp_server_url}] 数据库操作: {parameters}"
            elif "api call" in parameters.lower():
                # API调用操作
                return f"[MCP服务器: {mcp_server_url}] API调用操作: {parameters}"
            else:
                # 通用MCP操作
                return f"[MCP服务器: {mcp_server_url}] 执行操作: {parameters}"

        except Exception as e:
            return f"MCP服务器操作出错: {str(e)}"

    def __call__(self, prompt: str) -> str:
        """
        执行单次对话
        (__call__是Python的魔法函数,可以使得类的实例向函数一样被调用)
        :param prompt: 最新的Prompt
        :return: 执行结果
        """
        self.messages.append({"role": "user", "content": prompt})

        try:
            resp = self.client.chat.completions.create(
                model=self.model,
                messages=self.messages,
                temperature=0.1,
            )
            content = resp.choices[0].message.content
            self.messages.append({"role": "assistant", "content": content})
            return content
        except Exception as e:
            error_msg = f"调用OpenAI API时出错: {str(e)}"
            self.messages.append({"role": "assistant", "content": error_msg})
            return error_msg

    def _react_loop(self, initial_prompt: str, verbose: bool = True) -> (str, str):
        """
        核心ReAct循环的私有辅助方法
        :param initial_prompt: 初始提示 (包含问题和可能的上下文)
        :param verbose: 是否打印详细过程
        :return: (最终答案, 完整的推理过程)
        """
        self.reset_react_messages()  # 为每个新问题重置ReAct消息历史

        current_prompt = initial_prompt
        full_reasoning = []
        final_answer = ""

        for i in range(self.max_iterations):
            if verbose:
                print(f"\n--- 第 {i + 1} 轮推理 ---")

            response = self(current_prompt)
            full_reasoning.append(response)

            if verbose:
                print(f"模型响应:\n{response}")

            answer_match = re.search(r"Answer:\s*(.*)", response, re.IGNORECASE | re.DOTALL)
            if answer_match:
                final_answer = answer_match.group(1).strip()
                if verbose:
                    print(f"\n🎯 找到最终答案: {final_answer}")
                # 在找到答案后跳出循环
                break

            action = self.parse_action(response)
            if action:
                if verbose:
                    print(f"\n🔧 执行动作: {action['type']} - {action['parameters']}")

                observation = self.execute_action(action)

                if verbose:
                    print(f"👁️ 观察结果: {observation}")

                observation_text = f"Observation: {observation}"
                full_reasoning.append(observation_text)
                current_prompt = observation_text
            else:
                if verbose:
                    print("⚠️ 未识别到有效动作，继续下一轮...")
                current_prompt = "Please continue with your reasoning and provide an action or final answer."
        else: # for...else 循环正常结束时（未被break）执行
            final_answer = "达到最大迭代次数，未能得到完整答案。"
            full_reasoning.append(f"Answer: {final_answer}")

        return final_answer, "\n\n".join(full_reasoning)

    def process_question(self, question: str, verbose: bool = True, return_full_reasoning: bool = True) -> str:
        """
        处理单个问题，不带会话上下文
        :param question: 要处理的问题
        :param verbose: 是否显示详细过程
        :param return_full_reasoning: True返回完整推理，False仅返回最终答案
        :return: 最终答案或完整的推理过程
        """
        if verbose:
            print(f"\n问题: {question}")
            print("=" * 50)

        initial_prompt = f"Question: {question}"
        final_answer, full_reasoning = self._react_loop(initial_prompt, verbose)

        # 将回答存入助理的对话历史（即使没有会话）
        # 这对于单次交互后立即启动会话可能有用
        if self.session_active:
             self._add_to_history("assistant", final_answer)

        return full_reasoning if return_full_reasoning else final_answer

    def process_with_context(self, question: str, verbose: bool = True, return_full_reasoning: bool = True) -> str:
        """
        带上下文的问题处理
        :param question: 用户问题
        :param verbose: 是否显示详细过程
        :param return_full_reasoning: True返回完整推理，False仅返回最终答案
        :return: 最终答案或完整的推理过程
        """
        if not self.session_active:
            return "请先开启会话才能使用上下文功能。使用 '/start_session' 开启会话。"

        self._add_to_history("user", question, save_to_db=True)

        if verbose:
            print(f"\n🔄 会话 {self.session_id} - 问题: {question}")
            print("=" * 50)

        context_prompt = self._build_context_prompt(question)
        initial_prompt = f"Question: {context_prompt}"

        final_answer, full_reasoning = self._react_loop(initial_prompt, verbose)
        self._add_to_history("assistant", final_answer)

        return full_reasoning if return_full_reasoning else final_answer

    def _add_to_history(self, role: str, content: str, save_to_db: bool = False):
        """辅助方法：将会话添加到历史记录和数据库"""
        self.conversation_history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.datetime.now().isoformat()
        })
        if save_to_db and self.session_id:
            try:
                memory = get_memory_instance()
                memory.add_conversation(self.session_id, role, content)
            except Exception as e:
                print(f"存储 '{role}' 消息到数据库失败: {e}")

    def _build_context_prompt(self, current_question: str) -> str:
        """
        构建带上下文的提示
        :param current_question: 当前问题
        :return: 带上下文的提示
        """
        # 只使用最近5轮对话（用户+助手=10条消息）来构建上下文，避免过长
        recent_history = self.conversation_history[-11:-1] # 排除当前问题

        if not recent_history:
            return current_question

        context_parts = ["基于以下最近的对话上下文回答问题："]
        for entry in recent_history:
            role = "用户" if entry["role"] == "user" else "助手"
            context_parts.append(f"{role}: {entry['content']}")

        context_str = "\n".join(context_parts)
        return f"{context_str}\n\n当前问题: {current_question}"

    def reset_react_messages(self):
        """仅重置用于单次ReAct推理的API消息历史"""
        self.messages = [{"role": "system", "content": self.system_prompt}]

    def reset(self):
        """重置代理状态（用于Web服务器）"""
        self.reset_react_messages()

    # ... start_session, end_session, get_session_status, get_conversation_history 保持不变 ...
    def start_session(self, session_id: str = None) -> Dict[str, Any]:
        """
        开启会话
        :param session_id: 会话ID，如果不提供则自动生成
        :return: 会话信息
        """
        if session_id is None:
            session_id = str(uuid.uuid4())[:8]

        self.session_id = session_id
        self.session_active = True
        self.conversation_history = []
        self.reset_react_messages()

        try:
            memory = get_memory_instance()
            memory.create_session(self.session_id, {"agent_type": "openai_react"})
        except Exception as e:
            print(f"创建数据库会话记录失败: {e}")

        session_info = {
            "session_id": self.session_id,
            "status": "active",
            "started_at": datetime.datetime.now().isoformat(),
            "message": f"会话 {self.session_id} 已开启，现在可以进行上下文对话了！"
        }
        print(f"✅ 会话已开启: {session_info['message']}")
        return session_info

    def end_session(self) -> Dict[str, Any]:
        """
        结束会话
        :return: 会话结束信息
        """
        if not self.session_active:
            return {
                "status": "error",
                "message": "当前没有活跃的会话"
            }

        session_id = self.session_id
        conversation_count = len(self.conversation_history)

        # 结束数据库会话
        try:
            memory = get_memory_instance()
            memory.end_session(self.session_id)
        except Exception as e:
            print(f"结束数据库会话失败: {e}")

        # 清理会话状态
        self.session_active = False
        self.session_id = None
        self.conversation_history = []

        # 重置消息历史
        self.reset_react_messages()

        session_info = {
            "session_id": session_id,
            "status": "ended",
            "conversation_count": conversation_count,
            "message": f"会话 {session_id} 已结束，共进行了 {conversation_count} 轮对话"
        }

        print(f"🔚 会话已结束: {session_info['message']}")
        return session_info

    def get_session_status(self) -> Dict[str, Any]:
        """
        获取会话状态
        :return: 会话状态信息
        """
        return {
            "session_active": self.session_active,
            "session_id": self.session_id,
            "conversation_count": len(self.conversation_history),
            "context_enabled": self.session_active
        }

    def get_conversation_history(self) -> list:
        """获取对话历史"""
        return self.conversation_history.copy() if self.session_active else []
