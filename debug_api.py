"""
调试 GLM API - 查看实际返回内容
"""

import requests
import json

def debug_image_generation(api_key: str, model: str = "cogview-3"):
    """调试图片生成 API，显示完整返回"""
    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": "画一只可爱的小猫"
            }
        ]
    }

    print(f"请求模型: {model}")
    print(f"请求 URL: {url}")
    print(f"请求数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
    print("\n" + "="*60 + "\n")

    try:
        print("发送请求...")
        response = requests.post(url, headers=headers, json=data, timeout=180)

        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print("\n" + "="*60 + "\n")

        print("完整响应内容:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))

        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']

            print("\n" + "="*60 + "\n")
            print("消息内容:")
            print(f"类型: {type(content)}")
            print(f"长度: {len(content)}")
            print(f"内容前200字符: {content[:200]}")

            if "data:image" in content:
                print("\n✅ 包含图片数据！")
                import re
                pattern = r'data:image/[a-z]+;base64,([A-Za-z0-9+/=]+)'
                matches = re.findall(pattern, content)
                print(f"找到 {len(matches)} 张图片")
            else:
                print("\n⚠️  不包含图片数据，返回的是纯文本")

        else:
            print(f"\n❌ 请求失败")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    api_key = input("请输入你的 GLM API Key: ").strip()

    if api_key:
        # 测试 cogview-3
        print("\n" + "="*60)
        print("测试 cogview-3 模型")
        print("="*60)
        debug_image_generation(api_key, "cogview-3")

        print("\n\n" + "="*60)
        print("测试 glm-4v 模型")
        print("="*60)
        debug_image_generation(api_key, "glm-4v")
