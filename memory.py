#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Memory模块 - 用于管理本地数据库中的对话历史
支持存储、检索和搜索对话记录
"""

import sqlite3
import json
import datetime
from typing import List, Dict, Any, Optional
import os
import re


class ConversationMemory:
    """对话记忆管理类"""

    def __init__(self, db_path: str = "conversation_memory.db"):
        """
        初始化对话记忆管理器
        :param db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """初始化数据库表结构"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # 创建会话表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    ended_at TIMESTAMP,
                    status TEXT DEFAULT 'active',
                    metadata TEXT
                )
            ''')

            # 创建对话表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metadata TEXT,
                    FOREIGN KEY (session_id) REFERENCES sessions (session_id)
                )
            ''')

            # 创建索引以提高查询性能
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_conversations_session
                ON conversations(session_id)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_conversations_timestamp
                ON conversations(timestamp)
            ''')
            cursor.execute('''
                CREATE INDEX IF NOT EXISTS idx_conversations_content
                ON conversations(content)
            ''')

            conn.commit()

    def create_session(self, session_id: str, metadata: Dict[str, Any] = None) -> bool:
        """
        创建新会话
        :param session_id: 会话ID
        :param metadata: 会话元数据
        :return: 是否创建成功
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO sessions (session_id, metadata)
                    VALUES (?, ?)
                ''', (session_id, json.dumps(metadata) if metadata else None))
                conn.commit()
                return True
        except Exception as e:
            print(f"创建会话失败: {e}")
            return False

    def end_session(self, session_id: str) -> bool:
        """
        结束会话
        :param session_id: 会话ID
        :return: 是否结束成功
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE sessions
                    SET ended_at = CURRENT_TIMESTAMP, status = 'ended'
                    WHERE session_id = ?
                ''', (session_id,))
                conn.commit()
                return True
        except Exception as e:
            print(f"结束会话失败: {e}")
            return False

    def add_conversation(self, session_id: str, role: str, content: str,
                        metadata: Dict[str, Any] = None) -> bool:
        """
        添加对话记录
        :param session_id: 会话ID
        :param role: 角色 (user/assistant)
        :param content: 对话内容
        :param metadata: 对话元数据
        :return: 是否添加成功
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO conversations (session_id, role, content, metadata)
                    VALUES (?, ?, ?, ?)
                ''', (session_id, role, content, json.dumps(metadata) if metadata else None))
                conn.commit()
                return True
        except Exception as e:
            print(f"添加对话记录失败: {e}")
            return False

    def get_session_conversations(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取指定会话的对话记录
        :param session_id: 会话ID
        :param limit: 返回记录数限制
        :return: 对话记录列表
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT role, content, timestamp, metadata
                    FROM conversations
                    WHERE session_id = ?
                    ORDER BY timestamp ASC
                    LIMIT ?
                ''', (session_id, limit))

                conversations = []
                for row in cursor.fetchall():
                    conversations.append({
                        'role': row[0],
                        'content': row[1],
                        'timestamp': row[2],
                        'metadata': json.loads(row[3]) if row[3] else None
                    })
                return conversations
        except Exception as e:
            print(f"获取会话对话记录失败: {e}")
            return []

    def search_conversations(self, query: str, session_id: str = None,
                           limit: int = 10) -> List[Dict[str, Any]]:
        """
        搜索对话记录
        :param query: 搜索关键词
        :param session_id: 限制在特定会话中搜索
        :param limit: 返回记录数限制
        :return: 匹配的对话记录列表
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # 构建搜索SQL
                if session_id:
                    sql = '''
                        SELECT session_id, role, content, timestamp, metadata
                        FROM conversations
                        WHERE session_id = ? AND content LIKE ?
                        ORDER BY timestamp DESC
                        LIMIT ?
                    '''
                    params = (session_id, f'%{query}%', limit)
                else:
                    sql = '''
                        SELECT session_id, role, content, timestamp, metadata
                        FROM conversations
                        WHERE content LIKE ?
                        ORDER BY timestamp DESC
                        LIMIT ?
                    '''
                    params = (f'%{query}%', limit)

                cursor.execute(sql, params)

                conversations = []
                for row in cursor.fetchall():
                    conversations.append({
                        'session_id': row[0],
                        'role': row[1],
                        'content': row[2],
                        'timestamp': row[3],
                        'metadata': json.loads(row[4]) if row[4] else None
                    })
                return conversations
        except Exception as e:
            print(f"搜索对话记录失败: {e}")
            return []

    def get_recent_conversations(self, days: int = 7, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取最近几天的对话记录
        :param days: 天数
        :param limit: 返回记录数限制
        :return: 对话记录列表
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT session_id, role, content, timestamp, metadata
                    FROM conversations
                    WHERE timestamp >= datetime('now', '-{} days')
                    ORDER BY timestamp DESC
                    LIMIT ?
                '''.format(days), (limit,))

                conversations = []
                for row in cursor.fetchall():
                    conversations.append({
                        'session_id': row[0],
                        'role': row[1],
                        'content': row[2],
                        'timestamp': row[3],
                        'metadata': json.loads(row[4]) if row[4] else None
                    })
                return conversations
        except Exception as e:
            print(f"获取最近对话记录失败: {e}")
            return []

    def get_session_summary(self, session_id: str) -> Dict[str, Any]:
        """
        获取会话摘要信息
        :param session_id: 会话ID
        :return: 会话摘要
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # 获取会话基本信息
                cursor.execute('''
                    SELECT created_at, ended_at, status, metadata
                    FROM sessions
                    WHERE session_id = ?
                ''', (session_id,))
                session_info = cursor.fetchone()

                if not session_info:
                    return {}

                # 获取对话统计
                cursor.execute('''
                    SELECT COUNT(*) as total_messages,
                           COUNT(CASE WHEN role = 'user' THEN 1 END) as user_messages,
                           COUNT(CASE WHEN role = 'assistant' THEN 1 END) as assistant_messages,
                           MIN(timestamp) as first_message,
                           MAX(timestamp) as last_message
                    FROM conversations
                    WHERE session_id = ?
                ''', (session_id,))
                stats = cursor.fetchone()

                return {
                    'session_id': session_id,
                    'created_at': session_info[0],
                    'ended_at': session_info[1],
                    'status': session_info[2],
                    'metadata': json.loads(session_info[3]) if session_info[3] else None,
                    'total_messages': stats[0] if stats else 0,
                    'user_messages': stats[1] if stats else 0,
                    'assistant_messages': stats[2] if stats else 0,
                    'first_message': stats[3] if stats else None,
                    'last_message': stats[4] if stats else None
                }
        except Exception as e:
            print(f"获取会话摘要失败: {e}")
            return {}

    def delete_session(self, session_id: str) -> bool:
        """
        删除会话及其所有对话记录
        :param session_id: 会话ID
        :return: 是否删除成功
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # 删除对话记录
                cursor.execute('DELETE FROM conversations WHERE session_id = ?', (session_id,))

                # 删除会话记录
                cursor.execute('DELETE FROM sessions WHERE session_id = ?', (session_id,))

                conn.commit()
                return True
        except Exception as e:
            print(f"删除会话失败: {e}")
            return False

    def cleanup_old_conversations(self, days: int = 30) -> int:
        """
        清理旧的对话记录
        :param days: 保留天数
        :return: 删除的记录数
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # 删除旧的对话记录
                cursor.execute('''
                    DELETE FROM conversations
                    WHERE timestamp < datetime('now', '-{} days')
                '''.format(days))

                deleted_conversations = cursor.rowcount

                # 删除没有对话记录的会话
                cursor.execute('''
                    DELETE FROM sessions
                    WHERE session_id NOT IN (
                        SELECT DISTINCT session_id FROM conversations
                    )
                ''')

                conn.commit()
                return deleted_conversations
        except Exception as e:
            print(f"清理旧对话记录失败: {e}")
            return 0


# 全局内存实例
_memory_instance = None

def get_memory_instance(db_path: str = "conversation_memory.db") -> ConversationMemory:
    """获取全局内存实例"""
    global _memory_instance
    if _memory_instance is None:
        _memory_instance = ConversationMemory(db_path)
    return _memory_instance


def search_memory(query: str, session_id: str = None, limit: int = 5) -> str:
    """
    搜索记忆的便捷函数，供ReAct代理使用
    :param query: 搜索关键词
    :param session_id: 会话ID
    :param limit: 返回记录数限制
    :return: 格式化的搜索结果
    """
    memory = get_memory_instance()
    conversations = memory.search_conversations(query, session_id, limit)

    if not conversations:
        return f"未找到与 '{query}' 相关的对话记忆"

    results = []
    for conv in conversations:
        role = "用户" if conv['role'] == 'user' else "助手"
        timestamp = conv['timestamp'][:19]  # 去掉毫秒部分
        session_info = f"[会话:{conv['session_id']}]" if not session_id else ""
        results.append(f"{session_info}[{timestamp}] {role}: {conv['content']}")

    return f"找到 {len(conversations)} 条相关记忆:\n" + "\n".join(results)


def get_recent_memory(days: int = 7, limit: int = 10) -> str:
    """
    获取最近记忆的便捷函数
    :param days: 天数
    :param limit: 返回记录数限制
    :return: 格式化的记忆结果
    """
    memory = get_memory_instance()
    conversations = memory.get_recent_conversations(days, limit)

    if not conversations:
        return f"最近 {days} 天没有对话记忆"

    results = []
    for conv in conversations:
        role = "用户" if conv['role'] == 'user' else "助手"
        timestamp = conv['timestamp'][:19]
        results.append(f"[会话:{conv['session_id']}][{timestamp}] {role}: {conv['content']}")

    return f"最近 {days} 天的 {len(conversations)} 条记忆:\n" + "\n".join(results)


if __name__ == "__main__":
    # 测试代码
    memory = ConversationMemory("test_memory.db")

    # 创建测试会话
    session_id = "test_session_001"
    memory.create_session(session_id, {"test": True})

    # 添加测试对话
    memory.add_conversation(session_id, "user", "你好，我叫小明")
    memory.add_conversation(session_id, "assistant", "你好小明！很高兴认识你。")
    memory.add_conversation(session_id, "user", "我喜欢编程，特别是Python")
    memory.add_conversation(session_id, "assistant", "Python是一门很棒的编程语言！")

    # 测试搜索
    print("=== 搜索测试 ===")
    print(search_memory("小明", session_id))
    print("\n" + "="*50 + "\n")
    print(search_memory("Python"))

    # 测试获取会话对话
    print("\n=== 会话对话测试 ===")
    conversations = memory.get_session_conversations(session_id)
    for conv in conversations:
        print(f"{conv['role']}: {conv['content']}")

    # 测试会话摘要
    print("\n=== 会话摘要测试 ===")
    summary = memory.get_session_summary(session_id)
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    # 清理测试数据
    memory.delete_session(session_id)
    os.remove("test_memory.db")
    print("\n测试完成！")
