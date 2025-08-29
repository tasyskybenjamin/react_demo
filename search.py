import json
import os
import dotenv
import requests

# 加载环境变量
dotenv.load_dotenv()


def search(query: str) -> str:
    """
    使用Serper API进行搜索
    :param query: 搜索关键词
    :return: 搜索结果
    """

    # 检查API密钥是否存在
    api_key = os.getenv("SERPER_API_KEY")
    if not api_key:
        return "错误：未找到SERPER_API_KEY环境变量，请先设置API密钥"

    # 构造请求参数
    url = "https://google.serper.dev/search"
    payload = json.dumps({
        "q": query,
    })
    headers = {
        "X-API-KEY": api_key,
        'Content-Type': 'application/json'
    }

    try:
        # 发送请求
        response = requests.post(url, headers=headers, data=payload)
        response.raise_for_status()  # 检查HTTP错误
        result = response.json()

        # 解析响应结果
        if 'organic' in result and len(result['organic']) > 0:
            # 获取前3个搜索结果的详细信息
            search_results = []
            for i, item in enumerate(result['organic'][:3]):
                title = item.get('title', '无标题')
                snippet = item.get('snippet', '无描述')
                link = item.get('link', '')

                search_results.append(f"【结果{i+1}】{title}\n{snippet}\n来源: {link}")

            return "\n\n".join(search_results)
        else:
            return "没有搜索到相关结果"

    except requests.exceptions.RequestException as e:
        return f"请求错误: {str(e)}"
    except json.JSONDecodeError as e:
        return f"JSON解析错误: {str(e)}"
    except KeyError as e:
        return f"响应格式错误: {str(e)}"
    except Exception as e:
        return f"未知错误: {str(e)}"


if __name__ == "__main__":
    # 测试函数
    test_query = "Python编程"
    result = search(test_query)
    print(f"搜索关键词: {test_query}")
    print(f"搜索结果: {result}")
