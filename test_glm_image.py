"""
测试 GLM-Image API 端点
"""

import requests
import json

def test_glm_image(api_key: str, model: str = "cogview-4"):
    """测试 GLM-Image 端点"""
    url = "https://open.bigmodel.cn/api/paas/v4/images/generations"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": model,
        "prompt": "生成一个阳光下水杯折射出阳光",
        "n": 1
    }

    print(f"测试 GLM-Image 端点")
    print(f"模型: {model}")
    print(f"URL: {url}")
    print(f"请求数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
    print("\n" + "="*60 + "\n")

    try:
        print("发送请求...")
        response = requests.post(url, headers=headers, json=data, timeout=180)

        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print("\n" + "="*60 + "\n")

        print("完整响应内容:")
        try:
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))

            if response.status_code == 200 and "data" in result:
                print("\n" + "="*60 + "\n")
                print("✅ 请求成功！")
                print(f"返回了 {len(result['data'])} 张图片")

                for idx, item in enumerate(result['data']):
                    if 'url' in item:
                        print(f"\n图片 {idx+1} URL:")
                        print(item['url'])
                    elif 'b64_json' in item:
                        print(f"\n图片 {idx+1}: 包含 base64 数据")
            else:
                print("\n❌ 请求失败")

        except json.JSONDecodeError:
            print("响应内容（非 JSON）:")
            print(response.text)

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    api_key = "12b9740d6ca14f8e912a528ac3d67289.gRoLrEbbnnSdDrFP"

    print("="*60)
    print("测试 GLM-Image 接口")
    print("="*60 + "\n")

    # 测试不同模型
    models_to_test = ["cogview-3", "cogview-4", "cogview-3-plus"]

    for model in models_to_test:
        print("\n" + "="*80)
        print(f"测试模型: {model}")
        print("="*80)
        test_glm_image(api_key, model)
        print("\n\n")
