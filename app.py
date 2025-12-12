import streamlit as st
import edge_tts
import asyncio

# --- 页面配置 ---
st.set_page_config(
    page_title="Arkham Horror TTS",
    page_icon="🕯️",
    layout="centered"
)

# --- CSS: 极简暗黑风 ---
st.markdown("""
<style>
    .stApp { background-color: #0c0c0c; color: #a8a29e; }
    /* 输入框：深灰背景，打字机字体 */
    .stTextArea textarea { 
        background-color: #1c1917; 
        color: #d6d3d1; 
        border: 1px solid #44403c;
        font-family: 'Courier New', Courier, monospace; 
        font-size: 18px;
    }
    /* 按钮：血红色 */
    .stButton button { 
        background-color: #7f1d1d; 
        color: #fca5a5; 
        border: 1px solid #450a0a; 
        width: 100%;
        font-weight: bold;
        letter-spacing: 2px;
    }
    .stButton button:hover { background-color: #991b1b; color: white; }
    /* 隐藏多余元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# --- 侧边栏：调查员调音台 ---
with st.sidebar:
    st.header("📻 频率调试")
    
    # 声音选择逻辑
    voice_type = st.radio(
        "选择调查员类型",
        (
            "zh-CN-YunxiNeural", 
            "zh-CN-XiaoxiaoNeural", 
            "zh-CN-YunyangNeural", 
            "zh-TW-YunJheNeural", 
            "en-US-AndrewMultilingualNeural"
        ),
        format_func=lambda x: {
            "zh-CN-YunxiNeural": "🕵️ 云希 (魔改潜行者)",
            "zh-CN-XiaoxiaoNeural": "👩 晓晓 (被附身的少女)",
            "zh-CN-YunyangNeural": "📻 云阳 (理智丧失播音员)",
            "zh-TW-YunJheNeural": "📜 云哲 (台湾考古学家)",
            "en-US-AndrewMultilingualNeural": "🧛 Andrew (外籍邪教徒)"
        }.get(x)
    )

    st.markdown("---")
    
    # --- 动态预设参数逻辑 ---
    if voice_type == "zh-CN-YunxiNeural":
        st.caption("建议：低音调，消除少年感。")
        def_rate, def_pitch = -10, -20
    elif voice_type == "zh-CN-XiaoxiaoNeural":
        st.caption("建议：原本声音太甜，需重度降调模拟鬼魂感。")
        def_rate, def_pitch = -20, -15 
    elif voice_type == "zh-CN-YunyangNeural":
        st.caption("建议：原本声音太高亢，需极度降调压制主播腔。")
        def_rate, def_pitch = -15, -25
    elif voice_type == "zh-TW-YunJheNeural":
        st.caption("建议：慢速，模拟阅读古卷。")
        def_rate, def_pitch = -15, -10
    else: # Andrew
        st.caption("建议：保持原速，口音自带恐怖感。")
        def_rate, def_pitch = -5, -10

    # 语速 (百分比)
    rate_val = st.slider("语速 (Rate %)", -100, 100, def_rate, step=5, help="负值越低，语速越慢")
    
    # 音调 (Hz 绝对值模式)
    pitch_val = st.slider("音调 (Pitch Hz)", -60, 60, def_pitch, step=5, help="负值越低，声音越低沉 (单位: Hz)")

    # 转换参数
    rate_str = f"{rate_val:+d}%"
    pitch_str = f"{pitch_val:+d}Hz"

# --- 主界面 ---
st.title("🕯️ Arkham Archives")
st.caption(f"当前频率: {voice_type.split('-')[2]} | 语速 {rate_str} | 音调 {pitch_str}")

# --- 核心修复部分 ---
# label 随便写个名字，但是加上 label_visibility="collapsed" 将其隐藏
text_input = st.text_area(
    label="输入剧本", 
    height=200, 
    placeholder="在此输入你 san 值狂掉的文字...",
    label_visibility="collapsed"
)

# --- 生成逻辑 ---
async def generate_audio(text, voice, rate, pitch, output_file):
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    await communicate.save(output_file)

if st.button("👁️ 召唤录音 (Summon Audio)"):
    if text_input:
        output_filename = "arkham_horror.mp3"
        status = st.empty()
        status.info("正在从虚空中接收信号...")
        
        try:
            asyncio.run(generate_audio(text_input, voice_type, rate_str, pitch_str, output_filename))
            status.success("录音已具象化。")
            
            with open(output_filename, 'rb') as f:
                audio_bytes = f.read()
                st.audio(audio_bytes, format='audio/mp3')
                
                st.download_button(
                    label="💾 收入档案袋 (Download)",
                    data=audio_bytes,
                    file_name="arkham_clue.mp3",
                    mime="audio/mp3"
                )
        except Exception as e:
            status.error(f"仪式失败: {e}")
    else:
        st.warning("书页是空白的...")