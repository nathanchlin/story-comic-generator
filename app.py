"""
Story Comic Generator - 故事漫画生成器
基于 GLM-4 进行对话式故事生成，调用 GLM-Image API 生成漫画
"""

import streamlit as st
import requests
import os
import json
from dotenv import load_dotenv
from utils.glm_client import GLMClient

# 配置文件路径
CONFIG_FILE = ".streamlit/config.json"

# 加载保存的配置
def load_config():
    """加载保存的配置"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {}

# 保存配置
def save_config(config):
    """保存配置到文件"""
    os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

# 加载环境变量
load_dotenv()

# 加载保存的配置
saved_config = load_config()

# 页面配置
st.set_page_config(
    page_title="故事漫画生成器",
    page_icon="🎨",
    layout="wide"
)

# 初始化 Session State
if 'story_history' not in st.session_state:
    st.session_state.story_history = []
if 'generated_images' not in st.session_state:
    st.session_state.generated_images = []
if 'current_story' not in st.session_state:
    st.session_state.current_story = ""

# 标题
st.title("🎨 故事漫画生成器")
st.markdown("基于 GLM-4 的对话式故事创作 + GLM-Image 漫画生成")

# 侧边栏 - 配置
with st.sidebar:
    st.header("⚙️ 配置")

    # API Key - 从保存的配置中加载
    saved_api_key = saved_config.get('api_key', '')
    api_key = st.text_input(
        "GLM API Key",
        type="password",
        placeholder="输入你的 GLM API Key",
        value=saved_api_key
    )

    # 保存 API Key 选项
    if st.button("💾 保存 API Key"):
        if api_key:
            config = load_config()
            config['api_key'] = api_key
            save_config(config)
            st.success("API Key 已保存！")
        else:
            st.warning("请输入 API Key")

    st.divider()

    # 模型选择
    model = st.selectbox(
        "对话模型",
        ["glm-4", "glm-4-plus", "glm-4-flash"],
        index=0
    )

    # 图片生成模型
    image_model = st.selectbox(
        "图片生成模型",
        ["cogview-3", "cogview-4", "cogview-3-plus"],
        index=0,
        help="cogview-4: 最新图像生成模型; cogview-3: 图像生成模型; cogview-3-plus: 增强图像生成模型"
    )

    # API 端点选择
    use_glm_image = st.checkbox(
        "使用 GLM-Image 端点（推荐）",
        value=True,
        help="勾选后使用专门的图像生成端点（更稳定），否则使用对话接口"
    )

    # 漫画风格
    comic_style = st.selectbox(
        "漫画风格",
        ["日漫风格", "美漫风格", "水墨风格", "像素风", "写实风格"],
        index=0
    )

    # 图片数量
    image_count = st.slider("每幕生成图片数量", 1, 4, 2)

    st.divider()

    if st.button("清空历史"):
        st.session_state.story_history = []
        st.session_state.generated_images = []
        st.session_state.current_story = ""
        st.rerun()

# 主区域
col1, col2 = st.columns([3, 2])

# 左侧 - 故事生成区
with col1:
    st.subheader("📖 故事创作")

    # 故事输入
    user_input = st.text_area(
        "输入你的故事开头或继续对话...",
        height=100,
        placeholder="比如：在一个月黑风高的夜晚，小明发现了一个神秘的盒子..."
    )

    # 生成按钮
    if st.button("✨ 生成故事", use_container_width=True):
        if not api_key:
            st.error("请先输入 GLM API Key")
        elif not user_input:
            st.warning("请输入故事内容")
        else:
            with st.spinner("正在生成故事..."):
                try:
                    client = GLMClient(api_key)
                    response = client.chat(
                        messages=[
                            {"role": "system", "content": "你是一个创意故事作家，擅长编写引人入胜的故事情节。"},
                            *st.session_state.story_history[-10:],  # 保留最近10轮对话
                            {"role": "user", "content": user_input}
                        ],
                        model=model
                    )

                    # 更新故事历史
                    st.session_state.story_history.append({"role": "user", "content": user_input})
                    st.session_state.story_history.append({"role": "assistant", "content": response})
                    st.session_state.current_story = response

                    st.success("故事生成成功！")

                except Exception as e:
                    st.error(f"生成失败：{str(e)}")

    # 显示当前故事
    if st.session_state.current_story:
        st.divider()
        st.markdown("### 当前故事")
        st.write(st.session_state.current_story)

        # 已有漫画时显示刷新按钮
        if st.session_state.generated_images:
            st.info(f"已生成 {len(st.session_state.generated_images)} 幕漫画，下方可查看")

        col_btn1, col_btn2 = st.columns([2, 1])
        with col_btn1:
            # 生成漫画按钮
            if st.button("🎨 为当前故事生成漫画", use_container_width=True):
                if not api_key:
                    st.error("请先输入 GLM API Key")
                else:
                    with st.spinner("正在生成漫画..."):
                        try:
                            client = GLMClient(api_key)
                            # 将故事分成几幕（简单按句号分割）
                            scenes = [s.strip() for s in st.session_state.current_story.split("。") if s.strip()]

                            if not scenes:
                                scenes = [st.session_state.current_story]

                            for i, scene in enumerate(scenes[:4]):  # 最多4幕
                                # 使用优化后的方法生成图片
                                st.info(f"正在生成第 {i+1} 幕...")
                                try:
                                    images = client.generate_image_with_prompt_optimization(
                                        scene_description=scene,
                                        comic_style=comic_style,
                                        count=image_count,
                                        model=image_model,
                                        use_glm_image=use_glm_image
                                    )

                                    if images:
                                        st.success(f"第 {i+1} 幕生成成功，获得 {len(images)} 张图片")
                                        st.session_state.generated_images.append({
                                            "scene": scene,
                                            "images": images
                                        })
                                        # 显示第一张图片的 URL（调试用）
                                        with st.expander(f"第 {i+1} 幕图片链接"):
                                            for img in images:
                                                st.text(img)
                                    else:
                                        st.warning(f"第 {i+1} 幕图片生成失败，未返回图片数据")
                                except requests.exceptions.Timeout:
                                    st.error(f"第 {i+1} 幕生成超时，已跳过")
                                except requests.exceptions.HTTPError as e:
                                    st.error(f"第 {i+1} 幕 HTTP 错误 ({e.response.status_code})，已跳过")
                                    if "429" in str(e):
                                        st.warning("⚠️ API 请求过于频繁，请稍后再试")
                                except Exception as img_err:
                                    st.error(f"第 {i+1} 幕生成出错: {str(img_err)}")
                                    import traceback
                                    with st.expander("查看详细错误"):
                                        st.text(traceback.format_exc())

                            # 循环结束，显示总结
                            st.success(f"漫画生成完成！共 {len(scenes)} 幕")

                        except requests.exceptions.HTTPError as e:
                            error_detail = ""
                            try:
                                error_json = e.response.json()
                                error_detail = error_json.get('error', {}).get('message', str(e))
                            except:
                                error_detail = str(e)

                            st.error(f"❌ API 请求失败")
                            st.error(f"状态码: {e.response.status_code}")
                            st.error(f"详情: {error_detail}")

                            # 显示调试信息
                            with st.expander("查看完整错误信息"):
                                st.text(f"响应内容:\n{e.response.text}")

                        except Exception as e:
                            st.error(f"❌ 生成失败")
                            st.error(f"错误类型: {type(e).__name__}")
                            st.error(f"错误信息: {str(e)}")

                            # 显示调试信息
                            import traceback
                            with st.expander("查看详细错误堆栈"):
                                st.text(traceback.format_exc())

        with col_btn2:
            # 刷新查看按钮
            if st.button("🔄 刷新查看", use_container_width=True):
                st.rerun()

            # 清空已生成
            if st.button("🗑️ 清空漫画", use_container_width=True):
                st.session_state.generated_images = []
                st.rerun()

# 右侧 - 漫画展示区
with col2:
    st.subheader("🖼️ 漫画展示")

    if not st.session_state.generated_images:
        st.info("生成故事后，点击「生成漫画」按钮")
    else:
        st.info(f"共 {len(st.session_state.generated_images)} 幕漫画")
        st.divider()

        for idx, item in enumerate(st.session_state.generated_images):
            st.markdown(f"**第 {idx + 1} 幕**")
            st.write(item["scene"])

            if item["images"]:
                for img_idx, img_url in enumerate(item["images"]):
                    try:
                        st.image(img_url, caption=f"漫画插图 {img_idx + 1}", use_column_width=True)
                    except Exception as e:
                        st.error(f"图片加载失败: {str(e)}")
                        # 显示图片链接
                        st.markdown(f"[图片链接]({img_url})")
            else:
                st.warning("该幕没有图片数据")

            st.divider()

# 底部 - 对话历史
with st.expander("💬 查看完整对话历史"):
    for msg in st.session_state.story_history:
        role = "👤 用户" if msg["role"] == "user" else "🤖 助手"
        st.markdown(f"**{role}**")
        st.write(msg["content"])
        st.divider()
