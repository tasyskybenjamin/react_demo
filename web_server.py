#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ReAct工具集合Web服务器
提供API接口连接前端和Python工具
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import traceback
import dotenv

# 加载环境变量
dotenv.load_dotenv()

# 导入工具模块
try:
    from search import search
    from calculator import calculate, safe_calculate
    from react_agent import ReActAgent
    from openai_react_agent import OpenAIReActAgent
    from agent_executor import create_agent_executor
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保所有Python模块都已正确创建")

app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 全局变量存储代理实例
basic_agent = None
openai_agent = None

def init_agents():
    """初始化代理实例"""
    global basic_agent, openai_agent

    try:
        basic_agent = ReActAgent()
        print("✅ 基础ReAct代理初始化成功")
    except Exception as e:
        print(f"❌ 基础ReAct代理初始化失败: {e}")

    try:
        openai_agent = OpenAIReActAgent()
        print("✅ OpenAI ReAct代理初始化成功")
    except Exception as e:
        print(f"❌ OpenAI ReAct代理初始化失败: {e}")

@app.route('/')
def welcome():
    """提供欢迎页面"""
    return send_from_directory('.', 'welcome.html')

@app.route('/tools')
def tools():
    """提供工具集合页面"""
    return send_from_directory('.', 'index.html')

@app.route('/chat')
def chat():
    """提供对话页面"""
    return send_from_directory('.', 'chat.html')

@app.route('/api/search', methods=['POST'])
def api_search():
    """搜索API接口"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()

        if not query:
            return jsonify({'error': '搜索关键词不能为空'}), 400

        result = search(query)
        return jsonify({
            'success': True,
            'result': result,
            'query': query
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    """计算API接口"""
    try:
        data = request.get_json()
        expression = data.get('expression', '').strip()
        calc_type = data.get('type', 'standard')

        if not expression:
            return jsonify({'error': '数学表达式不能为空'}), 400

        if calc_type == 'safe':
            result = safe_calculate(expression)
        else:
            result = calculate(expression)

        return jsonify({
            'success': True,
            'result': result,
            'expression': expression,
            'type': calc_type
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/agent/basic', methods=['POST'])
def api_basic_agent():
    """基础ReAct代理API接口"""
    try:
        data = request.get_json()
        question = data.get('question', '').strip()

        if not question:
            return jsonify({'error': '问题不能为空'}), 400

        if basic_agent is None:
            return jsonify({'error': '基础ReAct代理未初始化'}), 500

        answer = basic_agent.process_question(question, interactive=False)

        return jsonify({
            'success': True,
            'answer': answer,
            'question': question
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/agent/openai', methods=['POST'])
def api_openai_agent():
    """OpenAI ReAct代理API接口"""
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        verbose = data.get('verbose', False)

        if not question:
            return jsonify({'error': '问题不能为空'}), 400

        if openai_agent is None:
            return jsonify({'error': 'OpenAI ReAct代理未初始化，请检查API密钥配置'}), 500

        # 重置代理状态
        openai_agent.reset()
        answer = openai_agent.process_question(question, verbose=verbose)

        return jsonify({
            'success': True,
            'answer': answer,
            'question': question,
            'verbose': verbose
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/executor', methods=['POST'])
def api_executor():
    """Agent执行器API接口"""
    try:
        data = request.get_json()
        goal = data.get('goal', '').strip()
        agent_type = data.get('agent_type', 'basic')
        max_epochs = int(data.get('max_epochs', 10))

        if not goal:
            return jsonify({'error': '执行目标不能为空'}), 400

        if max_epochs < 1 or max_epochs > 20:
            return jsonify({'error': '最大执行轮数必须在1-20之间'}), 400

        executor = create_agent_executor(agent_type, max_epochs)
        result = executor.execute(goal)

        return jsonify({
            'success': True,
            'result': result,
            'goal': goal,
            'agent_type': agent_type,
            'max_epochs': max_epochs
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/session/start', methods=['POST'])
def api_start_session():
    """开启会话API接口"""
    try:
        if not openai_agent:
            return jsonify({
                'success': False,
                'error': 'OpenAI代理未初始化'
            }), 500

        data = request.get_json() or {}
        session_id = data.get('session_id')

        session_info = openai_agent.start_session(session_id)

        return jsonify({
            'success': True,
            'session': session_info
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/session/end', methods=['POST'])
def api_end_session():
    """结束会话API接口"""
    try:
        if not openai_agent:
            return jsonify({
                'success': False,
                'error': 'OpenAI代理未初始化'
            }), 500

        session_info = openai_agent.end_session()

        return jsonify({
            'success': True,
            'session': session_info
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/session/status', methods=['GET'])
def api_session_status():
    """获取会话状态API接口"""
    try:
        if not openai_agent:
            return jsonify({
                'success': False,
                'error': 'OpenAI代理未初始化'
            }), 500

        status = openai_agent.get_session_status()

        return jsonify({
            'success': True,
            'session': status
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/session/history', methods=['GET'])
def api_session_history():
    """获取会话历史API接口"""
    try:
        if not openai_agent:
            return jsonify({
                'success': False,
                'error': 'OpenAI代理未初始化'
            }), 500

        history = openai_agent.get_conversation_history()

        return jsonify({
            'success': True,
            'history': history
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/agent/context', methods=['POST'])
def api_agent_context():
    """带上下文的OpenAI代理API接口"""
    try:
        if not openai_agent:
            return jsonify({
                'success': False,
                'error': 'OpenAI代理未初始化'
            }), 500

        data = request.get_json()
        if not data or 'question' not in data:
            return jsonify({
                'success': False,
                'error': '缺少question参数'
            }), 400

        question = data['question']
        verbose = data.get('verbose', True)

        # 使用带上下文的处理方法
        answer = openai_agent.process_with_context(question, verbose=verbose)

        return jsonify({
            'success': True,
            'answer': answer,
            'question': question,
            'session_id': openai_agent.session_id,
            'session_active': openai_agent.session_active
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/status', methods=['GET'])
def api_status():
    """系统状态API接口"""
    try:
        # 检查环境变量
        serper_key = bool(os.getenv("SERPER_API_KEY"))
        openai_key = bool(os.getenv("OPENAI_API_KEY"))

        # 检查代理状态
        basic_agent_status = basic_agent is not None
        openai_agent_status = openai_agent is not None

        # 检查会话状态
        session_status = None
        if openai_agent:
            session_status = openai_agent.get_session_status()

        return jsonify({
            'success': True,
            'status': {
                'serper_api_key': serper_key,
                'openai_api_key': openai_key,
                'basic_agent': basic_agent_status,
                'openai_agent': openai_agent_status,
                'session': session_status
            }
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """404错误处理"""
    return jsonify({'error': 'API接口不存在'}), 404

@app.errorhandler(500)
def internal_error(error):
    """500错误处理"""
    return jsonify({'error': '服务器内部错误'}), 500

def main():
    """主函数"""
    print("🚀 启动ReAct工具集合Web服务器")
    print("=" * 50)

    # 检查环境变量
    print("检查环境变量:")
    serper_key = os.getenv("SERPER_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    print(f"SERPER_API_KEY: {'✅ 已设置' if serper_key else '❌ 未设置'}")
    print(f"OPENAI_API_KEY: {'✅ 已设置' if openai_key else '❌ 未设置'}")
    print()

    # 初始化代理
    print("初始化代理:")
    init_agents()
    print()

    # 启动服务器
    print("🌐 Web服务器配置:")
    print("- 工具集合页面: http://localhost:8000")
    print("- 对话页面: http://localhost:8000/chat")
    print("- API接口: http://localhost:8000/api/")
    print("- 状态检查: http://localhost:8000/api/status")
    print()
    print("按 Ctrl+C 停止服务器")
    print("=" * 50)

    try:
        app.run(host='0.0.0.0', port=8000, debug=True)
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")

if __name__ == '__main__':
    main()
