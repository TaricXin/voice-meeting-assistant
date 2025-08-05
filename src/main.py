"""
语音会议助手 Demo
基于 Streamlit + Whisper + OpenAI 的简单实现
"""

import streamlit as st
import whisper
import openai
import tempfile
import os
from pathlib import Path
import json
from datetime import datetime

class VoiceMeetingAssistant:
    """语音会议助手核心类"""
    
    def __init__(self):
        """初始化语音处理模型"""
        self.whisper_model = None
        self.setup_openai()
    
    def setup_openai(self):
        """设置OpenAI API"""
        # 从环境变量或Streamlit secrets读取API密钥
        api_key = os.getenv("OPENAI_API_KEY") or st.secrets.get("OPENAI_API_KEY")
        if api_key:
            openai.api_key = api_key
        else:
            st.error("请设置OpenAI API密钥")
    
    @st.cache_resource
    def load_whisper_model(_self, model_size="base"):
        """加载Whisper模型（使用缓存）"""
        try:
            return whisper.load_model(model_size)
        except Exception as e:
            st.error(f"加载Whisper模型失败: {e}")
            return None
    
    def transcribe_audio(self, audio_file_path, language="zh"):
        """语音转录"""
        if self.whisper_model is None:
            self.whisper_model = self.load_whisper_model()
        
        if self.whisper_model is None:
            return None
            
        try:
            # 使用Whisper进行转录
            result = self.whisper_model.transcribe(
                audio_file_path, 
                language=language,
                task="transcribe"
            )
            
            return {
                "text": result["text"],
                "segments": result.get("segments", []),
                "language": result.get("language", language)
            }
        except Exception as e:
            st.error(f"语音转录失败: {e}")
            return None
    
    def generate_summary(self, text):
        """生成会议摘要"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system", 
                        "content": """你是一个专业的会议纪要助手。请将用户提供的会议转录内容整理成结构化的会议纪要，包括：
                        1. 会议主题
                        2. 主要讨论点
                        3. 重要决议
                        4. 行动项（如果有）
                        5. 关键信息摘要
                        
                        请用中文回复，格式清晰。"""
                    },
                    {"role": "user", "content": f"请整理以下会议内容：\n\n{text}"}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            return response.choices[0].message.content
        except Exception as e:
            st.error(f"生成摘要失败: {e}")
            return "摘要生成失败，请检查API配置"
    
    def extract_key_points(self, text):
        """提取关键点用于思维导图"""
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo", 
                messages=[
                    {
                        "role": "system",
                        "content": """请从会议内容中提取关键点，以层次化的方式组织，适合制作思维导图。
                        返回格式为JSON，结构如下：
                        {
                            "main_topic": "主要话题",
                            "key_points": [
                                {
                                    "title": "要点标题",
                                    "details": ["详细内容1", "详细内容2"]
                                }
                            ]
                        }"""
                    },
                    {"role": "user", "content": f"请提取以下内容的关键点：\n\n{text}"}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            # 尝试解析JSON响应
            content = response.choices[0].message.content
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # 如果JSON解析失败，返回简单格式
                return {
                    "main_topic": "会议讨论",
                    "key_points": [{"title": "主要内容", "details": [content]}]
                }
        except Exception as e:
            st.error(f"提取关键点失败: {e}")
            return None
    
    def create_mindmap_text(self, key_points_data):
        """创建文本格式的思维导图"""
        if not key_points_data:
            return "思维导图生成失败"
        
        mindmap = f"# 🧠 {key_points_data.get('main_topic', '会议思维导图')}\n\n"
        
        for i, point in enumerate(key_points_data.get('key_points', []), 1):
            mindmap += f"## {i}. {point.get('title', '要点')}\n"
            for detail in point.get('details', []):
                mindmap += f"   - {detail}\n"
            mindmap += "\n"
        
        return mindmap


def main():
    """主应用函数"""
    # 页面配置
    st.set_page_config(
        page_title="语音会议助手",
        page_icon="🎤",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # 主标题
    st.title("🎤 语音会议助手 Demo")
    st.markdown("*将音频转录为文本，生成会议纪要和思维导图*")
    
    # 侧边栏配置
    with st.sidebar:
        st.header("⚙️ 配置选项")
        
        # Whisper模型选择
        model_size = st.selectbox(
            "Whisper模型大小",
            ["tiny", "base", "small", "medium", "large"],
            index=1,
            help="更大的模型准确率更高，但处理速度更慢"
        )
        
        # 语言选择
        language = st.selectbox(
            "音频语言",
            [("中文", "zh"), ("英文", "en"), ("自动检测", None)],
            format_func=lambda x: x[0]
        )
        
        st.markdown("---")
        st.markdown("### 📝 使用说明")
        st.markdown("""
        1. 上传音频文件（支持 wav, mp3, mp4, m4a）
        2. 选择合适的模型和语言
        3. 等待处理完成
        4. 查看转录、摘要和思维导图结果
        """)
    
    # 初始化助手
    assistant = VoiceMeetingAssistant()
    
    # 文件上传
    uploaded_file = st.file_uploader(
        "📁 选择音频文件",
        type=['wav', 'mp3', 'mp4', 'm4a', 'webm'],
        help="支持常见音频格式，建议文件大小不超过25MB"
    )
    
    if uploaded_file is not None:
        # 显示文件信息
        file_details = {
            "文件名": uploaded_file.name,
            "文件大小": f"{uploaded_file.size / 1024 / 1024:.2f} MB",
            "文件类型": uploaded_file.type
        }
        
        with st.expander("📄 文件信息", expanded=False):
            for key, value in file_details.items():
                st.write(f"**{key}**: {value}")
        
        # 处理按钮
        if st.button("🚀 开始处理", type="primary"):
            # 创建临时文件
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                tmp_file.write(uploaded_file.read())
                tmp_file_path = tmp_file.name
            
            try:
                # 显示处理进度
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                # 第一步：语音转录
                status_text.text("🎵 正在进行语音转录...")
                progress_bar.progress(25)
                
                transcript_result = assistant.transcribe_audio(
                    tmp_file_path, 
                    language=language[1] if language[1] else None
                )
                
                if transcript_result is None:
                    st.error("语音转录失败，请检查文件格式或重试")
                    return
                
                transcript_text = transcript_result["text"]
                
                # 第二步：生成摘要
                status_text.text("📝 正在生成会议摘要...")
                progress_bar.progress(60)
                
                summary = assistant.generate_summary(transcript_text)
                
                # 第三步：生成思维导图
                status_text.text("🧠 正在生成思维导图...")
                progress_bar.progress(85)
                
                key_points = assistant.extract_key_points(transcript_text)
                mindmap = assistant.create_mindmap_text(key_points)
                
                # 完成
                status_text.text("✅ 处理完成！")
                progress_bar.progress(100)
                
                # 显示结果
                st.success("🎉 处理完成！以下是结果：")
                
                # 创建标签页显示结果
                tab1, tab2, tab3 = st.tabs(["📝 转录结果", "📊 会议摘要", "🧠 思维导图"])
                
                with tab1:
                    st.subheader("原始转录文本")
                    st.text_area(
                        "转录内容",
                        transcript_text,
                        height=300,
                        help="您可以复制此文本进行进一步编辑"
                    )
                    
                    # 显示转录详细信息
                    if transcript_result.get("segments"):
                        with st.expander("🕐 时间轴详情"):
                            for i, segment in enumerate(transcript_result["segments"][:10]):  # 只显示前10段
                                start_time = segment.get("start", 0)
                                end_time = segment.get("end", 0)
                                text = segment.get("text", "")
                                st.write(f"**{start_time:.1f}s - {end_time:.1f}s**: {text}")
                
                with tab2:
                    st.subheader("智能会议摘要")
                    st.markdown(summary)
                    
                    # 提供下载功能
                    summary_download = f"""# 会议摘要
生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
文件名：{uploaded_file.name}

{summary}

---
原始转录：
{transcript_text}
"""
                    st.download_button(
                        label="📥 下载摘要",
                        data=summary_download,
                        file_name=f"meeting_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                        mime="text/markdown"
                    )
                
                with tab3:
                    st.subheader("思维导图")
                    st.markdown(mindmap)
                    
                    # 显示JSON格式的关键点（调试用）
                    if key_points:
                        with st.expander("🔍 结构化数据"):
                            st.json(key_points)
                
            except Exception as e:
                st.error(f"处理过程中发生错误: {str(e)}")
            finally:
                # 清理临时文件
                if os.path.exists(tmp_file_path):
                    os.unlink(tmp_file_path)
                status_text.empty()
                progress_bar.empty()
    
    # 页面底部信息
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🔧 技术栈：Streamlit + Whisper + OpenAI GPT-3.5</p>
        <p>💡 这是一个Demo版本，完整功能请参考技术方案文档</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()