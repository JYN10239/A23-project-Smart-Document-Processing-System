import requests  #用于发送 HTTP 请求，方便前端（Streamlit 应用）通过 HTTP 调用与后端的n8n工作流进行通信
import streamlit as st #构建前端界面的核心框架
import json # 用于处理 API 响应
import time #可能用于简单的延时或计时

# ---- 可选（暂时先留着） ----
import pandas as pd #如果仍希望以表格形式预览数据，可以保留
from datetime import datetime #若生成时间戳功能被 n8n 替代或不再需要
import os
import tempfile #原用于处理临时文件，如果前端任涉及复杂的文件预处理，可保留。
from io import BytesIO #原用于内存文件操作，如果不需要在前端进行二进制流转换，可移除。


# 设置页面配置
st.set_page_config(
    page_title="智能文档处理系统",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
    # 强制只使用浅色主题
    
)

# 自定义CSS - 核心美化部分
st.markdown("""
<style>
    /* 全局字体和背景 */
    .stApp {
        background-color: #FFFFFF;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* 主标题 */
    .main-title {
        color: #1E3A8A;
        font-weight: 700;
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }
    
    .sub-title {
        color: #6B7280;
        font-size: 1.1rem;
        font-weight: 400;
        margin-bottom: 2.5rem;
    }
    
    /* 步骤容器 */
    .step-container {
        background-color: #F9FAFB;
        border-radius: 12px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        border-left: 5px solid #1E3A8A;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    
    .step-header {
        color: #1E3A8A;
        font-size: 1.4rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .step-number {
        background-color: #1E3A8A;
        color: white;
        width: 28px;
        height: 28px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.9rem;
    }
    
    /* 文件上传区域美化 */
    /* 彻底修复上传区域样式，使用更强的选择器 */
    div.upload-section .stFileUploader > div,
    div.upload-section .stFileUploader > div > div,
    div.upload-section .stFileUploader > div > div > div {
        background-color: #1E293B !important;
        border: 2px dashed #D1D5DB !important;
        border-radius: 10px !important;
        padding: 2.5rem 1.5rem !important;
        text-align: center !important;
        transition: all 0.3s ease !important;
        margin: 1rem 0 !important;
        color: #374151 !important; /* 确保文字颜色可见 */
    }

    div.upload-section .stFileUploader > div:hover,
    div.upload-section .stFileUploader > div > div:hover {
        border-color: #3B82F6 !important;
        background-color: #F8FAFC !important;
    }
    
    .upload-section:hover {
        border-color: #3B82F6;
        background-color: #F8FAFC;
    }
    
    /* 按钮美化 */
    .stButton > button {
        background-color: #1E3A8A;
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 500;
        padding: 0.75rem 1.5rem;
        transition: all 0.2s ease;
        width: 100%;
    }
    
    .stButton > button:hover {
        background-color: #1E40AF;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(30, 64, 175, 0.2);
    }
    
    .stButton > button:disabled {
        background-color: #9CA3AF;
    }
    
    /* 状态消息美化 */
    .status-success {
        background-color: #D1FAE5;
        color: #065F46;
        padding: 1rem 1.25rem;
        border-radius: 8px;
        border-left: 4px solid #10B981;
        margin: 1rem 0;
    }
    
    .status-info {
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 1rem 1.25rem;
        border-radius: 8px;
        border-left: 4px solid #3B82F6;
        margin: 1rem 0;
    }
    
    .status-warning {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 1rem 1.25rem;
        border-radius: 8px;
        border-left: 4px solid #F59E0B;
        margin: 1rem 0;
    }
    
    /* 输入框美化 */
    .stTextArea textarea {
        border-radius: 8px;
        border: 1px solid #D1D5DB;
    }
    
    .stTextArea textarea:focus {
        border-color: #3B82F6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    /* 进度条美化 */
    .stProgress > div > div {
        background-color: #1E3A8A;
    }
    
    /* 预览区域美化 */
    .preview-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);
        color: white;
        padding: 1.25rem 2rem;
        border-radius: 10px 10px 0 0;
        margin-top: 2rem;
    }
    
    .preview-content {
        background-color: white;
        border: 1px solid #E5E7EB;
        border-radius: 0 0 10px 10px;
        padding: 1.5rem;
    }
    
    /* 侧边栏美化 */
    section[data-testid="stSidebar"] {
        background-color: #F8FAFC;
    }

    /* 强制侧边栏所有文字为深色 */
    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] *:not(.sidebar-header *):not(.sidebar-header) {
        color: #1F2937 !important; /* 深灰色，确保可读性 */
    }
            
    /* 侧边栏统一容器样式 */
    .sidebar-container {
        background-color: white;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        margin-bottom: 1.5rem;
    }

    /* 侧边栏标题区域 */
    .sidebar-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);
        color: white !important; /* 强制白色文字 */
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
    }

    /* 确保标题区域内的所有文字都是白色 */
    .sidebar-header * {
        color: white !important;
    }
    
    .status-card {
        background-color: white;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
        border-left: 4px solid #3B82F6;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    /* 文件信息卡片 */
    .file-card {
        background-color: white;
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        padding: 1.25rem;
        margin: 0.5rem 0;
    }
    
    /* 下载按钮特殊样式 */
    .download-btn {
        background: linear-gradient(135deg, #10B981 0%, #34D399 100%) !important;
    }
</style>
""", unsafe_allow_html=True)

# 页面主标题
st.markdown("""
<div style="text-align: center; padding: 2rem 0; border-bottom: 1px solid #E5E7EB; margin-bottom: 2rem;">
    <h1 style="color: #1E3A8A; font-size: 2.5rem; font-weight: 700; margin-bottom: 0.5rem;">
        📄 智能文档处理系统
    </h1>
    <p style="color: #6B7280; font-size: 1.1rem; max-width: 800px; margin: 0 auto;">
        自动化解析、智能提取、精准填充，让文档处理更高效
    </p>
</div>
""", unsafe_allow_html=True)

# 初始化 session_state
# 状态A: 存储第一步完成后，n8n返回的知识库ID (用于标记完成和后续调用)
if 'knowledge_base_id' not in st.session_state:
    st.session_state.knowledge_base_id = None

# 状态B: 存储用户上传的模板文件对象 (保留)
if 'template_file' not in st.session_state:
    st.session_state.template_file = None

# 状态C: 存储第二步完成后，n8n返回的填充文件的二进制数据 (用于下载)
if 'filled_file_data' not in st.session_state:
    st.session_state.filled_file_data = None
    st.session_state.filled_file_name = None
    st.session_state.filled_file_mime = None

# 状态D: 旧的 `file_stats` 可以简化，只保留必要信息（如最后处理时间）
if 'last_processed_time' not in st.session_state:
    st.session_state.last_processed_time = None


# 预览数据状态
if 'preview_data' not in st.session_state:
    st.session_state.preview_data = None
if 'has_preview' not in st.session_state:
    st.session_state.has_preview = False

# 创建左右两列布局，比例为5:5
col_left, col_right = st.columns([5, 5])

with col_left:
    # === 第一步：上传并解析测试文档集 ===
    st.markdown("""
    <div class="step-container">
        <div class="step-header">
            <span class="step-number">1</span>
            <span>上传并解析测试文档集</span>
        </div>
        <div style="color: #6B7280; margin-top: 0.5rem;">
            请一次性上传所有测试文档（支持 .docx, .xlsx, .txt, .md）。系统将提取文本内容，后续处理模板时将直接使用。
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 美化的上传区域
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)
    uploaded_test_files = st.file_uploader(
        "拖放或点击选择测试文档",
        type=['docx', 'xlsx', 'txt', 'md'],
        accept_multiple_files=True,
        key="test_files_uploader"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # “解析文档集”按钮
    if uploaded_test_files and st.button("🔍 解析文档集", type="primary", use_container_width=True):
        with st.spinner('正在调用n8n工作流解析并存储文档...'):
            try:
                files = [('files', (file.name, file.getvalue(), file.type)) for file in uploaded_test_files]
                n8n_parse_webhook_url = "http://n8n:5678/webhook/A23_Build_Knowledge"
                response = requests.post(n8n_parse_webhook_url, files=files)
                response.raise_for_status()
                
                result = response.json()
                if result.get('success'):
                    st.session_state.knowledge_base_id = result.get('knowledge_base_id')
                    st.session_state.last_processed_time = time.strftime("%H:%M:%S")
                    st.success(f"✅ {result.get('message')}")
                else:
                    st.error(f"❌ 处理失败: {result.get('message', '未知错误')}")
                    
            except requests.exceptions.RequestException as e:
                st.error(f"❌ 无法连接到处理服务: {e}")
            except json.JSONDecodeError:
                st.error("❌ 服务器返回了无效的响应格式。")
            except Exception as e:
                st.error(f"❌ 解析过程中出现意外错误: {e}")

    # 美化当前文档集状态显示
    if st.session_state.knowledge_base_id:
        st.markdown(f"""
        <div class="status-success">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.2rem;">✅</span>
                <strong>文档集已解析完成</strong>
            </div>
            <div style="margin-top: 0.5rem;">
                知识库ID: <code>{st.session_state.knowledge_base_id}</code>
                {f"<br>最后解析时间: {st.session_state.last_processed_time}" if st.session_state.last_processed_time else ""}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="status-warning">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.2rem;">⚠️</span>
                <span>文档集未就绪。请先上传文件并点击"解析文档集"。</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


if st.session_state.knowledge_base_id:
    st.markdown("---")
    
    # 🌟 修复关键：使用 expander 作为危险操作的隔离区，而不是用 button
    with st.expander("🗑️ 危险操作区：删除文档集", expanded=False):
        st.warning("⚠️ 此操作将调用 n8n 永久删除已解析的文档集，且不可恢复。请谨慎操作！")
        
        # 🌟 直接放置一个确认按钮，点击后直接发起网络请求，避免二次嵌套刷新
        if st.button("🚨 确认彻底删除", type="primary", use_container_width=True):
            with st.spinner('正在调用n8n工作流删除文档集...'):
                try:
                    # 你的 Webhook 路径 (保持用测试版，没问题)
                    delete_webhook_url = "http://n8n:5678/webhook/A23_Clear_data"
                    
                    # 发送请求
                    response = requests.post(
                        delete_webhook_url,
                        json={"knowledge_base_id": st.session_state.knowledge_base_id}
                    )
                    response.raise_for_status()
                    result = response.json()
                    
                    if result.get('success'):
                        st.success(f"✅ 文档集已成功删除")
                        # 清理状态
                        st.session_state.knowledge_base_id = None
                        st.session_state.last_processed_time = None
                        st.session_state.template_file = None
                        st.session_state.user_requirement = "" 
                        st.session_state.filled_file_data = None
                        st.session_state.filled_file_name = None
                        st.session_state.filled_file_mime = None
                        st.session_state.preview_data = None
                        st.session_state.has_preview = False
                        
                        time.sleep(1) # 停顿1秒让用户看到成功提示
                        st.rerun() # 强制刷新页面回到初始状态
                    else:
                        st.error(f"❌ 删除失败: {result.get('message', '未知错误')}")
                        
                except Exception as e:
                    st.error(f"❌ 请求发送失败: {str(e)}")

with col_right:
    # === 第二步：上传模板并执行处理 ===
    st.markdown("""
    <div class="step-container">
        <div class="step-header">
            <span class="step-number">2</span>
            <span>上传模板并执行处理</span>
        </div>
        <div style="color: #6B7280; margin-top: 0.5rem;">
            每次上传一个模板文件（.docx 或 .xlsx），系统将使用<strong>已解析的测试文档集</strong>为其填充数据。
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 美化的模板上传
    st.markdown('<div class="upload-section">', unsafe_allow_html=True)
    st.session_state.template_file = st.file_uploader(
        "选择模板文件",
        type=['docx', 'xlsx'],
        key="template_uploader"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 美化的模板状态显示
    if st.session_state.template_file:
        t_file = st.session_state.template_file
        st.markdown(f"""
        <div class="status-success">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <span style="font-size: 1.2rem;">✅</span>
                <strong>模板已就绪</strong>
            </div>
            <div style="margin-top: 0.5rem;">
                文件名: {t_file.name}
            </div>
        </div>
        """, unsafe_allow_html=True)

# 分隔线
st.markdown("---")

# === 第三步：用户要求输入 ===
# 美化的标题和说明
st.markdown("""
<div class="step-container">
    <div class="step-header">
        <span class="step-number">3</span>
        <span>输入具体要求（可选）</span>
    </div>
    <div style="color: #6B7280; margin-top: 0.5rem;">
        在此输入您对数据的筛选或处理要求（例如："只要GDP超过1万亿的城市"），系统将根据此要求过滤和整理信息。
    </div>
</div>
""", unsafe_allow_html=True)

# 初始化 session_state
if 'user_requirement' not in st.session_state:
    st.session_state.user_requirement = ""

# 创建文本输入区
user_requirement_input = st.text_area(
    "具体要求（示例：筛选出GDP总量超过10000亿元的城市）",
    value=st.session_state.user_requirement,
    height=100,
    placeholder="在此输入您的具体要求，留空则处理所有数据。",
    key="requirement_input"
)

# 将输入保存到 session_state
st.session_state.user_requirement = user_requirement_input

# 显示当前状态
if st.session_state.user_requirement:
    st.info(f"**当前要求**：{st.session_state.user_requirement}")
else:
    st.info("当前未设置特定要求，将处理全部数据。")

st.markdown("---")


# === 第三部分：处理控制 ===
# 处理控制按钮（按钮会自动应用CSS中定义的样式）
process_button = st.button("🚀 开始智能提取与填表", type="primary", use_container_width=True)

if process_button:
    # 前置检查
    if not st.session_state.knowledge_base_id:  # 检查标识是否存在
        st.warning("请先完成第一步：上传并解析测试文档集。")
        st.stop()
    if not st.session_state.template_file:
        st.warning("请先完成第二步：上传模板文件。")
        st.stop()
    
    # 使用 st.status 容器展示处理步骤（Streamlit >= 1.28）
    with st.status("⏳ 正在处理您的请求，这可能需要几分钟...", expanded=True) as status:
        try:
            # 步骤 1/3: 准备数据并启动任务
            status.update(label="1/3 正在调用智能处理引擎...")
            time.sleep(0.2)  # 短暂停顿，让用户感知步骤变化
            
            # 从 session_state 获取所需数据
            kb_id = st.session_state.knowledge_base_id
            user_req = st.session_state.user_requirement
            template_file = st.session_state.template_file
            
            # 构建发送到 n8n 的请求数据
            # 文件部分: 模板文件
            files = {
                'template': (template_file.name, template_file.getvalue(), template_file.type)
            }
            # 表单数据部分: 知识库ID和用户要求
            data = {
                'knowledge_base_id': kb_id,
                'user_requirement': user_req
            }
            
            # 步骤 2/3: 执行处理（这里是耗时的 HTTP 请求）
            status.update(label="2/3 正在提取数据并填充模板... (正在后台运行)")
            # 注意：将 YOUR_N8N_FILL_WEBHOOK_URL 替换为实际的第二个 n8n 工作流 URL
            n8n_fill_webhook_url = "http://n8n:5678/webhook/A23_Fill_Template"
            response = requests.post(n8n_fill_webhook_url, files=files, data=data)
            response.raise_for_status()  # 如果 HTTP 状态码表示错误，抛出异常

            # 步骤 3/3: 处理响应
            status.update(label="3/3 处理完成，准备展示和下载！")
            time.sleep(0.2)  # 短暂停顿，让用户感知步骤变化

            # --- 开始：新的响应处理逻辑（支持JSON格式，包含预览和文件）---
            # 1. 解析响应。根据新方案，n8n应返回JSON。
            try:
                result = response.json()
            except json.JSONDecodeError:
                # 如果响应不是JSON，说明n8n可能仍在使用旧格式或返回了错误
                # 尝试从响应头判断是否为文件流
                content_disp = response.headers.get('Content-Disposition', '')
                if 'attachment' in content_disp or 'filename=' in content_disp:
                    # 看起来是直接的文件流（旧格式），没有预览数据
                    st.session_state.has_preview = False
                    st.session_state.preview_data = None
                    # 处理文件流
                    filename = "filled_document"
                    if 'filename=' in content_disp:
                        filename_part = content_disp.split('filename=')[1]
                        filename = filename_part.strip('"\'')
                    else:
                        # 生成一个包含时间戳和原扩展名的文件名
                        file_ext = template_file.name.split('.')[-1]
                        timestamp = int(time.time())
                        filename = f"filled_{timestamp}.{file_ext}"
                    
                    st.session_state.filled_file_data = response.content
                    st.session_state.filled_file_name = filename
                    st.session_state.filled_file_mime = response.headers.get('Content-Type', 'application/octet-stream')
                    st.warning("收到文件流，但无预览数据。")
                else:
                    # 既不是JSON也不是文件，是错误
                    raise Exception(f"服务返回了非预期的响应格式。状态码: {response.status_code}, 内容: {response.text[:200]}")
            else:
                # 成功解析为JSON
                # 2. 检查请求是否成功
                if not result.get('success'):
                    error_msg = result.get('message', '未知错误')
                    st.error(f"后端处理失败: {error_msg}")
                    st.stop()

                # 3. 提取预览数据
                preview_data = result.get('preview_data')
                if preview_data is not None:
                    st.session_state.preview_data = preview_data
                    st.session_state.has_preview = True
                else:
                    st.session_state.has_preview = False
                    st.warning("未收到预览数据。")

                # 4. 提取并解码文件数据
                import base64
                file_data_base64 = result.get('file_data')
                if not file_data_base64:
                    raise Exception("未收到生成的文件数据。")

                try:
                    # 清理base64字符串：移除空格、换行等空白字符
                    file_data_base64_clean = file_data_base64.strip()
                    file_data_base64_clean = file_data_base64_clean.replace('\n', '').replace('\r', '').replace(' ', '')
                    
                    # 检查base64长度，如果不是4的倍数，进行填充
                    if len(file_data_base64_clean) % 4 != 0:
                        padding = 4 - (len(file_data_base64_clean) % 4)
                        file_data_base64_clean += '=' * padding
                    
                    # 解码base64
                    file_data_binary = base64.b64decode(file_data_base64_clean)
                    
                    # 验证解码后的数据大小
                    if len(file_data_binary) < 100:  # 假设有效文件至少100字节
                        st.warning(f"⚠️ 解码后文件大小异常 ({len(file_data_binary)} 字节)，可能有问题")
                    
                except Exception as e:
                    raise Exception(f"文件数据解码失败: {e}")

                # 5. 获取文件名和类型
                file_name = result.get('file_name', 'filled_document')
                # 优先使用响应中的文件名，其次从Content-Disposition头解析
                content_disp = response.headers.get('Content-Disposition')
                if content_disp and 'filename=' in content_disp:
                    import re
                    match = re.search(r'filename=["\']?([^"\']+)["\']?', content_disp)
                    if match:
                        file_name = match.group(1)

                # 根据文件扩展名确定正确的MIME类型
                file_ext = file_name.split('.')[-1].lower() if '.' in file_name else ''
                
                # 常见的Office文件MIME类型
                mime_types = {
                    'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    'xls': 'application/vnd.ms-excel',
                    'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    'doc': 'application/msword',
                    'pdf': 'application/pdf',
                    'txt': 'text/plain',
                    'csv': 'text/csv'
                }
                
                # 优先使用扩展名对应的MIME类型，其次使用后端返回的类型
                file_type = mime_types.get(file_ext, result.get('file_type', 'application/octet-stream'))

                # 6. 将文件数据存入 session_state
                st.session_state.filled_file_data = file_data_binary
                st.session_state.filled_file_name = file_name
                st.session_state.filled_file_mime = file_type
            # --- 结束：新的响应处理逻辑 ---

            # 更新状态为完成
            status.update(label="✅ 处理成功！", state="complete")
            
        except requests.exceptions.ConnectionError:
            status.update(label="❌ 网络连接失败", state="error")
            st.error("无法连接到处理服务，请检查网络连接或服务状态。")
        except requests.exceptions.Timeout:
            status.update(label="❌ 请求超时", state="error")
            st.error("处理请求超时，可能是服务繁忙或文件较大，请稍后重试。")
        except requests.exceptions.HTTPError as e:
            status.update(label="❌ 服务返回错误", state="error")
            st.error(f"处理服务返回了错误状态码: {e.response.status_code}")
            # 尝试显示更详细的错误信息
            try:
                error_detail = e.response.json()
                st.error(f"错误详情: {error_detail}")
            except:
                st.error(f"错误响应: {e.response.text[:200]}...")
        except Exception as e:
            status.update(label="❌ 处理过程中发生意外错误", state="error")
            st.error(f"错误信息: {str(e)}")
    
    # 如果在 try 块中成功执行且未发生异常，显示成功信息
    if st.session_state.get('filled_file_data') and st.session_state.get('template_file'):
        template_name = st.session_state.template_file.name
        st.success(f"🎉 模板 `{template_name}` 已成功填充！")

st.markdown("---")


# === 第四步：预览与下载 ===
st.markdown("""
<div class="step-container">
    <div class="step-header">
        <span class="step-number">4</span>
        <span>预览与下载生成的文件</span>
    </div>
</div>
""", unsafe_allow_html=True)

# 1. 预览区域
if st.session_state.get('has_preview') and st.session_state.get('preview_data'):
    st.markdown("""
    <div class="preview-header">
        <h3 style="color: white; margin: 0;">📊 数据预览</h3>
        <div style="opacity: 0.9; margin-top: 0.25rem;">以下为即将填充到模板中的数据</div>
    </div>
    <div class="preview-content">
    """, unsafe_allow_html=True)
    
    try:
        import pandas as pd
        df_preview = pd.DataFrame(st.session_state.preview_data)
        st.dataframe(df_preview, use_container_width=True, height=300)
        st.caption(f"共 {len(df_preview)} 行数据")
    except Exception as e:
        st.warning("数据无法以表格形式渲染，以下为原始格式：")
        st.json(st.session_state.preview_data)
    
    with st.expander("查看原始 JSON 数据"):
        st.json(st.session_state.preview_data)
    
    st.markdown("</div>", unsafe_allow_html=True)
elif st.session_state.get('filled_file_data') and not st.session_state.get('has_preview'):
    st.info("ℹ️ 文件已生成，但本次处理未包含数据预览。")

# 2. 下载区域
if st.session_state.filled_file_data is not None:
    # 添加调试选项
    with st.expander("🔧 调试信息（文件验证）", expanded=False):
        file_size = len(st.session_state.filled_file_data)
        st.write(f"文件大小: {file_size} 字节 ({file_size/1024:.1f} KB)")
        
        # 检查常见文件签名
        file_header = st.session_state.filled_file_data[:8]
        st.write(f"文件头部（16进制）: {file_header.hex()}")
        
        # Excel文件签名检查
        excel_signatures = [
            b'PK\x03\x04',  # .xlsx (ZIP格式)
            b'\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1'  # .xls (旧格式)
        ]
        
        is_valid_excel = False
        for sig in excel_signatures:
            if st.session_state.filled_file_data.startswith(sig):
                is_valid_excel = True
                break
        
        if is_valid_excel:
            st.success("✅ 文件签名验证通过（有效的Office文件）")
        else:
            st.warning("⚠️ 文件签名不符合常见的Office文件格式")
    st.markdown("""
    <div style="margin-top: 2rem; padding: 2rem; background: linear-gradient(135deg, #F8FAFC 0%, #FFFFFF 100%); border-radius: 12px; border: 1px solid #E5E7EB;">
        <h3 style="color: #1E3A8A; margin-bottom: 1.5rem;">📥 下载生成的文件</h3>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="file-card">
            <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 0.5rem;">
                <div style="font-size: 2rem;">📄</div>
                <div>
                    <div style="font-weight: 600; font-size: 1.1rem;">{st.session_state.filled_file_name}</div>
                    <div style="color: #6B7280; font-size: 0.9rem;">生成文件</div>
                </div>
            </div>
            <div style="color: #6B7280; font-size: 0.875rem;">
                文件大小: {(len(st.session_state.filled_file_data) / 1024):.1f} KB
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
            st.download_button(
                label="📥 下载已填充的文件",
                data=st.session_state.filled_file_data,
                file_name=st.session_state.filled_file_name,
                mime=st.session_state.get('filled_file_mime', 'application/octet-stream'),
                use_container_width=True,
                type="primary"
            )
else:
    st.info("👆 请先完成前三步以生成文件。")

## 侧边栏 - 人性化系统介绍
with st.sidebar:
    st.markdown("""
    <div class="sidebar-header">
        <h3 style="color: white; margin: 0;">🤖 智能文档助手</h3>
        <div style="opacity: 0.9; font-size: 0.9rem; margin-top: 0.25rem;">您的智能文档处理伙伴</div>
    </div>
    """, unsafe_allow_html=True)
    
    # 欢迎语
    st.markdown("""
    <div style="margin-bottom: 1.5rem;">
        <p>嗨，欢迎使用智能文档处理系统！👋</p>
        <p>我是您的AI助手，可以帮您：</p>
        <ul style="padding-left: 1.2rem; margin-top: 0.5rem;">
            <li>自动解析各种格式的文档</li>
            <li>智能提取关键信息</li>
            <li>一键填充到您的模板中</li>
        </ul>
        <p>只需三步，轻松搞定文档处理！</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 当前处理状态
    st.markdown("### 📈 当前进度")
    
    # 知识库状态
    kb_status = "✅ 已完成" if st.session_state.knowledge_base_id else "⏳ 等待中"
    kb_color = "#10B981" if st.session_state.knowledge_base_id else "#9CA3AF"
    kb_icon = "📚" if st.session_state.knowledge_base_id else "📥"
    
    st.markdown(f"""
    <div class="status-card">
        <div style="display: flex; align-items: center; justify-content: space-between;">
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                <div style="font-size: 1.25rem;">{kb_icon}</div>
                <div>
                    <div style="font-weight: 500; font-size: 0.95rem;">第一步：文档解析</div>
                    <div style="color: #6B7280; font-size: 0.8rem;">构建知识库</div>
                </div>
            </div>
            <div style="color: {kb_color}; font-weight: 500;">{kb_status}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    


