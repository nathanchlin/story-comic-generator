# 🎨 故事漫画生成器

基于 GLM-4 的对话式故事创作 + GLM-Image 漫画生成

## ✨ 特性

- 📖 **对话式故事生成** - 使用 GLM-4 进行连续对话创作
- 🎨 **漫画风格选择** - 支持日漫、美漫、水墨、像素风等多种风格
- 🖼️ **多图生成** - 每幕可生成 1-4 张插图
- 💾 **历史记录** - 保存完整的对话历史
- 🌐 **Web 界面** - 使用 Streamlit 构建的友好界面

## 🚀 快速开始

### 1. 安装依赖

```bash
cd story-comic-generator
pip install -r requirements.txt
```

### 2. 配置 API Key

复制 `.env.example` 为 `.env` 并填入你的 GLM API Key：

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 API Key
```

或者在应用启动时直接在界面输入。

### 3. 启动应用

```bash
streamlit run app.py
```

应用将在浏览器中自动打开：http://localhost:8501

## 📝 使用说明

### 创建故事

1. 在左侧输入故事开头或继续对话
2. 选择对话模型（glm-4 / glm-4-plus / glm-4-flash）
3. 点击「生成故事」按钮
4. 系统会基于上下文继续生成故事内容

### 生成漫画

1. 故事生成后，选择漫画风格
2. 设置每幕生成的图片数量（1-4张）
3. 点击「为当前故事生成漫画」
4. 系统会将故事分幕，并为每一幕生成对应插图

### 查看历史

点击底部的「查看完整对话历史」展开，可查看所有对话记录。

## 📁 项目结构

```
story-comic-generator/
├── app.py              # 主应用入口
├── requirements.txt    # Python 依赖
├── .env.example        # 环境变量模板
├── README.md           # 项目文档
├── utils/              # 工具模块
│   ├── __init__.py
│   └── glm_client.py   # GLM API 客户端
└── static/             # 静态资源
```

## ⚙️ 配置选项

### 对话模型

- `glm-4` - 标准模型
- `glm-4-plus` - 增强模型（性能更强）
- `glm-4-flash` - 快速模型（响应更快）

### 漫画风格

- 日漫风格
- 美漫风格
- 水墨风格
- 像素风
- 写实风格

## 🔧 开发

### 添加新功能

- 在 `utils/` 目录添加新工具模块
- 在 `app.py` 中集成新的 Streamlit 组件
- 更新 `requirements.txt` 添加新依赖

### 自定义界面

修改 `app.py` 中的页面配置和布局：

```python
st.set_page_config(
    page_title="你的标题",
    page_icon="🎨",
    layout="wide"
)
```

## 📌 注意事项

1. **API Key 安全**：不要将 `.env` 文件提交到版本控制
2. **生成限制**：GLM API 可能有速率限制，注意控制请求频率
3. **图片数量**：每次最多生成 4 张图片
4. **会话状态**：刷新页面会重置对话历史（可扩展为持久化存储）

## 🐛 问题反馈

如果遇到问题，请检查：

1. API Key 是否正确
2. 网络连接是否正常
3. 依赖是否完整安装
4. GLM API 服务状态

## 📄 License

MIT

---

Made with ❤️ using GLM-4 & Streamlit
