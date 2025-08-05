# 🎤 语音会议助手 Demo

基于 Streamlit + Whisper + OpenAI 的语音处理演示应用，能够将音频文件转录为文本，生成会议纪要和思维导图。

## ✨ 功能特性

- 🎵 **多格式音频支持**：支持 WAV、MP3、MP4、M4A、WebM 等格式
- 🗣️ **高精度语音转录**：基于 OpenAI Whisper 模型
- 📝 **智能会议摘要**：使用 GPT-3.5 生成结构化摘要
- 🧠 **思维导图生成**：自动提取关键点并可视化
- 🌐 **Web界面**：基于 Streamlit 的友好用户界面
- ⚡ **实时处理**：显示处理进度和状态

## 🚀 快速开始

### 环境要求

- Python 3.8+
- OpenAI API Key

### 安装步骤

1. **克隆项目**
```bash
cd voice-meeting-assistant
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置API密钥**

方式一：使用环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 OpenAI API Key
export OPENAI_API_KEY="your-api-key-here"
```

方式二：使用 Streamlit Secrets
```bash
# 编辑 .streamlit/secrets.toml 文件
OPENAI_API_KEY = "your-api-key-here"
```

4. **运行应用**
```bash
streamlit run src/main.py
```

5. **打开浏览器**
访问 `http://localhost:8501`

## 📖 使用指南

### 基本使用流程

1. **上传音频文件**
   - 点击"选择音频文件"按钮
   - 支持拖拽上传
   - 文件大小建议不超过 25MB

2. **配置选项**（侧边栏）
   - 选择 Whisper 模型大小（tiny/base/small/medium/large）
   - 选择音频语言（中文/英文/自动检测）

3. **开始处理**
   - 点击"开始处理"按钮
   - 等待处理完成（显示进度条）

4. **查看结果**
   - **转录结果**：原始文字转录和时间轴
   - **会议摘要**：结构化的会议纪要
   - **思维导图**：关键点的层次化展示

### 模型选择建议

| 模型大小 | 处理速度 | 准确率 | 内存占用 | 适用场景 |
|---------|---------|--------|----------|----------|
| tiny    | 最快     | 较低   | 最小     | 快速预览 |
| base    | 快       | 良好   | 小       | **推荐** |
| small   | 中等     | 较好   | 中等     | 平衡选择 |
| medium  | 较慢     | 很好   | 较大     | 高质量需求 |
| large   | 最慢     | 最佳   | 最大     | 专业应用 |

## 🛠️ 开发指南

### 项目结构

```
voice-meeting-assistant/
├── src/
│   └── main.py              # 主应用程序
├── docs/
│   └── 语音处理智能体技术方案与成本分析.md  # 技术方案文档
├── tests/                   # 测试文件（待添加）
├── assets/                  # 静态资源
├── .streamlit/
│   ├── config.toml         # Streamlit 配置
│   └── secrets.toml        # API 密钥配置
├── requirements.txt        # Python 依赖
├── .env.example           # 环境变量示例
└── README.md              # 项目说明
```

### 核心组件

#### VoiceMeetingAssistant 类

主要功能类，包含以下方法：

- `transcribe_audio()`: 语音转录
- `generate_summary()`: 生成摘要
- `extract_key_points()`: 提取关键点
- `create_mindmap_text()`: 创建思维导图

#### 主要依赖

- **Streamlit**: Web应用框架
- **OpenAI Whisper**: 语音识别
- **OpenAI API**: 文本生成和分析
- **librosa**: 音频处理

### 本地开发

```bash
# 安装开发依赖
pip install -r requirements.txt

# 运行应用（开发模式）
streamlit run src/main.py --server.runOnSave true

# 代码格式化（可选）
black src/
flake8 src/
```

## 🚀 部署指南

### Streamlit Cloud 部署

1. 将代码推送到 GitHub
2. 连接 [Streamlit Cloud](https://streamlit.io/cloud)
3. 配置环境变量（OpenAI API Key）
4. 自动部署

### 本地服务器部署

```bash
# 安装依赖
pip install -r requirements.txt

# 设置环境变量
export OPENAI_API_KEY="your-api-key"

# 运行服务
streamlit run src/main.py --server.port 8501 --server.address 0.0.0.0
```

### Docker 部署（待实现）

```dockerfile
# Dockerfile 示例
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ ./src/
COPY .streamlit/ ./.streamlit/

EXPOSE 8501

CMD ["streamlit", "run", "src/main.py"]
```

## 📊 性能优化

### Whisper 模型缓存

应用使用 `@st.cache_resource` 装饰器缓存 Whisper 模型，避免重复加载。

### 处理时间估算

| 音频时长 | 模型大小 | 预估处理时间 |
|---------|---------|-------------|
| 1分钟   | base    | 10-20秒     |
| 5分钟   | base    | 30-60秒     |
| 10分钟  | base    | 1-2分钟     |
| 30分钟  | base    | 3-5分钟     |

### 优化建议

1. **选择合适的模型大小**：base 模型对大多数场景已经足够
2. **控制文件大小**：建议单个文件不超过 25MB
3. **音频预处理**：使用清晰的录音，减少背景噪音
4. **批量处理**：大量文件建议分批处理

## 🔧 故障排除

### 常见问题

#### 1. OpenAI API 错误
```
错误：OpenAI API key not found
解决：检查 .env 文件或 secrets.toml 中的 API 密钥配置
```

#### 2. Whisper 模型加载失败
```
错误：Model loading failed
解决：检查网络连接，模型会在首次使用时自动下载
```

#### 3. 音频文件不支持
```
错误：Unsupported audio format
解决：确保文件格式为 wav, mp3, mp4, m4a, webm 之一
```

#### 4. 内存不足
```
错误：Out of memory
解决：使用更小的 Whisper 模型或减少文件大小
```

### 调试模式

在 `.env` 文件中设置：
```bash
DEBUG=True
LOG_LEVEL=DEBUG
```

## 📈 扩展计划

### 短期功能（1-2周）
- [ ] 音频预处理和降噪
- [ ] 批量文件处理
- [ ] 更多导出格式（PDF、Word）
- [ ] 说话人识别

### 中期功能（1-2个月）
- [ ] 用户账户系统
- [ ] 历史记录管理
- [ ] 更丰富的思维导图样式
- [ ] 实时语音转录

### 长期规划（3-6个月）
- [ ] 多语言支持扩展
- [ ] 企业级部署方案
- [ ] API 服务提供
- [ ] 移动端应用

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 项目
2. 创建功能分支
3. 提交变更
4. 推送到分支
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [OpenAI Whisper](https://github.com/openai/whisper) - 强大的语音识别模型
- [Streamlit](https://streamlit.io/) - 优秀的 Web 应用框架
- [OpenAI API](https://openai.com/api/) - 智能文本生成服务

## 📞 联系方式

- 项目维护者：开发者
- 技术支持：通过 GitHub Issues
- 技术方案：查看 `docs/` 目录下的详细文档

---

**注意**：这是一个演示版本，完整的生产级方案请参考 `docs/语音处理智能体技术方案与成本分析.md` 文档。