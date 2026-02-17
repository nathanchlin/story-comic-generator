"""
GLM API 客户端
支持 GLM-4 对话和 GLM-Image 图片生成
"""

import requests
import base64
import json
import re
from typing import List, Optional


class GLMClient:
    """GLM API 客户端"""
    
    def __init__(self, api_key: str, base_url: str = "https://open.bigmodel.cn/api/paas/v4"):
        """
        初始化客户端
        
        Args:
            api_key: GLM API Key
            base_url: API 基础 URL
        """
        self.api_key = api_key
        self.base_url = base_url
        
    def chat(
        self,
        messages: List[dict],
        model: str = "glm-4",
        temperature: float = 0.7,
        top_p: float = 0.9,
        max_tokens: int = 2000
    ) -> str:
        """
        调用 GLM-4 对话接口
        
        Args:
            messages: 对话消息列表
            model: 模型名称
            temperature: 温度参数
            top_p: Top-p 采样
            max_tokens: 最大 token 数
            
        Returns:
            模型回复文本
        """
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "top_p": top_p,
            "max_tokens": max_tokens
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        return result["choices"][0]["message"]["content"]
    
    def generate_image(
        self,
        prompt: str,
        count: int = 1,
        model: str = "cogview-3",
        size: Optional[str] = None,
        use_glm_image: bool = False
    ) -> List[str]:
        """
        调用 GLM 图片生成 API（支持 CogView 和 GLM-Image）

        Args:
            prompt: 图片描述提示词
            count: 生成图片数量（1-4，GLM 通常只生成1张）
            model: 图片生成模型（cogview-3, cogview-4, glm-4v）
            size: 图片尺寸
            use_glm_image: 是否使用 GLM-Image 端点

        Returns:
            图片 URL 列表
        """
        import re
        import json

        # GLM-Image 专用端点
        if use_glm_image:
            url = f"{self.base_url}/images/generations"
        else:
            # CogView 使用对话接口
            url = f"{self.base_url}/chat/completions"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        if use_glm_image:
            # GLM-Image 端点请求格式
            data = {
                "model": model,
                "prompt": prompt,
                "n": count
            }
            if size:
                data["size"] = size
        else:
            # CogView 对话接口请求格式
            data = {
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }

        # 图片生成超时时间更长（5分钟）
        response = requests.post(url, headers=headers, json=data, timeout=300)
        response.raise_for_status()

        result = response.json()

        images = []

        if use_glm_image:
            # GLM-Image 返回格式：{"data": [{"url": "..."}, ...]}
            if "data" in result:
                for item in result["data"]:
                    if "url" in item:
                        images.append(item['url'])
        else:
            # CogView 返回格式可能在 choices[0].message.content 中
            if "choices" in result and len(result["choices"]) > 0:
                content = result["choices"][0]["message"]["content"]

                # CogView 返回格式可能是：[{'url': 'https://...'}]
                try:
                    if isinstance(content, str):
                        # 尝试从文本中提取 JSON
                        json_match = re.search(r'\[.*?\]', content, re.DOTALL)
                        if json_match:
                            content = json_match.group(0)

                        # 尝试解析 JSON
                        parsed = json.loads(content)
                        if isinstance(parsed, list):
                            for item in parsed:
                                if isinstance(item, dict) and 'url' in item:
                                    images.append(item['url'])
                except (json.JSONDecodeError, Exception):
                    pass

                # 如果 JSON 解析失败，尝试从文本中提取 URL
                if not images and isinstance(content, str):
                    url_pattern = r'https?://[^\s<>"\']+'
                    urls = re.findall(url_pattern, content)
                    images.extend(urls)

        return images
    
    def generate_image_with_prompt_optimization(
        self,
        scene_description: str,
        comic_style: str,
        count: int = 2,
        model: str = "cogview-3",
        use_glm_image: bool = False
    ) -> List[str]:
        """
        优化提示词后生成图片（结合场景描述和漫画风格）

        Args:
            scene_description: 场景描述
            comic_style: 漫画风格
            count: 生成数量
            model: 图片生成模型
            use_glm_image: 是否使用 GLM-Image 端点

        Returns:
            图片 URL 列表
        """
        # 构建优化的提示词
        style_map = {
            "日漫风格": "Japanese manga style, clean lines, vibrant colors, anime aesthetic",
            "美漫风格": "American comic book style, bold lines, dynamic composition",
            "水墨风格": "Chinese ink painting style, traditional aesthetic, watercolor effect",
            "像素风": "pixel art style, retro gaming aesthetic, blocky graphics",
            "写实风格": "realistic style, high detail, cinematic lighting"
        }

        style_prompt = style_map.get(comic_style, "comic style")

        optimized_prompt = f"{style_prompt}, {scene_description}, high quality, detailed"

        return self.generate_image(
            prompt=optimized_prompt,
            count=count,
            model=model,
            use_glm_image=use_glm_image
        )
