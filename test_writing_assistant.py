import requests
import json

BASE_URL = "http://localhost:8000/api/v1"
TOKEN = "your_jwt_token_here"

headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}


def test_paper_assistant():
    print("\n=== 测试论文助手 ===")
    url = f"{BASE_URL}/writing-assistant/paper-assistant"
    data = {
        "topic": "人工智能在医疗领域的应用",
        "requirements": "需要包含技术背景、应用案例、未来展望",
        "word_count": 1000
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_remove_ai_traces():
    print("\n=== 测试去AI痕迹 ===")
    url = f"{BASE_URL}/writing-assistant/remove-ai-traces"
    data = {
        "content": "这是一段AI生成的示例内容，包含一些典型的AI写作特征。",
        "strength": "medium"
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_article_rewrite():
    print("\n=== 测试文章降重 ===")
    url = f"{BASE_URL}/writing-assistant/article-rewrite"
    data = {
        "content": "人工智能是计算机科学的一个分支，它致力于创建能够执行通常需要人类智能的任务的系统。",
        "similarity_threshold": 0.3
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_find_words():
    print("\n=== 测试找词找句 ===")
    url = f"{BASE_URL}/writing-assistant/find-words"
    data = {
        "keyword": "创新",
        "context_type": "general",
        "limit": 10
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_elaboration():
    print("\n=== 测试扩写 ===")
    url = f"{BASE_URL}/writing-assistant/elaboration"
    data = {
        "content": "技术创新推动社会进步。",
        "target_length": 500,
        "style": "professional"
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_work_summary():
    print("\n=== 测试工作总结 ===")
    url = f"{BASE_URL}/writing-assistant/work-summary"
    data = {
        "work_content": "本月完成了项目A的开发，优化了系统B的性能，参与了团队技术分享。",
        "time_period": "2024年11月",
        "highlights": ["项目A上线", "性能提升30%"]
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_continue_writing():
    print("\n=== 测试续写 ===")
    url = f"{BASE_URL}/writing-assistant/continue-writing"
    data = {
        "existing_content": "在当今这个数字化时代，人工智能技术正在改变我们的生活方式。",
        "direction": "讨论AI在教育领域的应用",
        "target_length": 300
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_custom_summary():
    print("\n=== 测试自定义摘要 ===")
    url = f"{BASE_URL}/writing-assistant/custom-summary"
    data = {
        "content": "人工智能（AI）是计算机科学的一个重要分支，旨在创建能够模拟人类智能的系统。AI技术包括机器学习、深度学习、自然语言处理等多个领域。近年来，AI在医疗、教育、金融等行业得到了广泛应用，极大地提高了工作效率和服务质量。然而，AI的发展也带来了一些挑战，如数据隐私、算法偏见等问题需要我们认真对待。",
        "summary_type": "academic",
        "max_length": 200
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_get_templates():
    print("\n=== 测试获取模板列表 ===")
    url = f"{BASE_URL}/writing-assistant/templates?skip=0&limit=10"
    response = requests.get(url, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_glossary():
    print("\n=== 测试术语库 ===")
    
    print("\n1. 创建术语")
    url = f"{BASE_URL}/writing-assistant/glossary"
    data = {
        "term": "机器学习",
        "definition": "机器学习是人工智能的一个分支，它使计算机系统能够从数据中学习和改进。",
        "category": "技术"
    }
    response = requests.post(url, json=data, headers=headers)
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
    
    if result.get("code") == 0:
        glossary_id = result["data"]["id"]
        
        print("\n2. 获取术语列表")
        url = f"{BASE_URL}/writing-assistant/glossary?skip=0&limit=10"
        response = requests.get(url, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        print("\n3. 更新术语")
        url = f"{BASE_URL}/writing-assistant/glossary/{glossary_id}"
        data = {
            "definition": "机器学习是人工智能的核心技术，通过算法让计算机从经验中学习。"
        }
        response = requests.put(url, json=data, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_statistics():
    print("\n=== 测试使用统计 ===")
    url = f"{BASE_URL}/writing-assistant/statistics?days=30"
    response = requests.get(url, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_rewrite_config():
    print("\n=== 测试降重配置 ===")
    
    print("\n1. 获取配置")
    url = f"{BASE_URL}/writing-assistant/rewrite-config"
    response = requests.get(url, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    
    print("\n2. 更新配置")
    url = f"{BASE_URL}/writing-assistant/rewrite-config"
    params = {
        "similarity_threshold": 0.4,
        "preserve_keywords": True,
        "style_transfer": "academic"
    }
    response = requests.put(url, params=params, headers=headers)
    print(f"状态码: {response.status_code}")
    print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


def test_history_integration():
    print("\n=== 测试历史记录集成 ===")
    
    print("\n1. 使用论文助手（会自动保存历史记录）")
    url = f"{BASE_URL}/writing-assistant/paper-assistant"
    data = {
        "topic": "测试历史记录功能",
        "word_count": 500
    }
    response = requests.post(url, json=data, headers=headers)
    result = response.json()
    print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)}")
    
    if result.get("code") == 0:
        history_id = result["data"]["history_id"]
        
        print(f"\n2. 查询历史记录 (ID: {history_id})")
        url = f"{BASE_URL}/history/{history_id}"
        response = requests.get(url, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
        
        print("\n3. 查询所有写作助手历史记录")
        url = f"{BASE_URL}/history?type=writing&page=1&page_size=10"
        response = requests.get(url, headers=headers)
        print(f"状态码: {response.status_code}")
        print(f"响应: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")


if __name__ == "__main__":
    print("=" * 60)
    print("写作助手模块测试")
    print("=" * 60)
    print(f"\n请先设置正确的 TOKEN 值")
    print(f"当前 BASE_URL: {BASE_URL}")
    print(f"当前 TOKEN: {TOKEN[:20]}..." if len(TOKEN) > 20 else f"当前 TOKEN: {TOKEN}")
    
    choice = input("\n是否继续测试？(y/n): ")
    if choice.lower() != 'y':
        print("测试已取消")
        exit()
    
    try:
        test_paper_assistant()
        test_remove_ai_traces()
        test_article_rewrite()
        test_find_words()
        test_elaboration()
        test_work_summary()
        test_continue_writing()
        test_custom_summary()
        test_get_templates()
        test_glossary()
        test_statistics()
        test_rewrite_config()
        test_history_integration()
        
        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n测试出错: {str(e)}")

