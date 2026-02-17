"""
测试 GLM API 连接
"""

import requests

def test_chat(api_key: str):
    """测试对话 API"""
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "glm-4",
        "messages": [
            {"role": "user", "content": "你好"}
        ],
        "max_tokens": 50
    }
    
    print("测试对话 API...")
    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 对话 API 正常")
            print(f"回复: {result['choices'][0]['message']['content']}")
        else:
            print(f"❌ 失败: {response.text}")
    except Exception as e:
        print(f"❌ 错误: {e}")

def test_image(api_key: str, model: str = "cogview-3"):
    """测试图片生成 API"""
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "messages": [
            {"role": "user", "content": "画一只可爱的小猫"}
        ]
    }
    
    print(f"\n测试图片生成 API (模型: {model})...")
    try:
        response = requests.post(url, headers=headers, json=data, timeout=180)
        print(f"状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            
            if "data:image" in content:
                print("✅ 图片生成成功！返回了 base64 图片数据")
                print(f"内容长度: {len(content)} 字符")
            else:
                print("⚠️  返回了文本，没有图片")
                print(f"内容: {content[:200]}...")
        else:
            print(f"❌ 失败: {response.text}")
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    api_key = input("请输入你的 GLM API Key: ").strip()
    
    if api_key:
        test_chat(api_key)
        test_image(api_key, "cogview-3")
        print("\n" + "="*50)
        print("如果想测试 glm-4v，可以再次运行脚本并指定模型")
