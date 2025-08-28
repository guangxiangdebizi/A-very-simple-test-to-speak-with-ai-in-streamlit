import streamlit as st
import json
from datetime import datetime
import time
from config import APIConfig, ModelConfig, SessionManager, StyleManager
from ai_client import ChatManager, MessageFormatter, TokenCounter

# 页面配置
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 初始化配置管理器
api_config = APIConfig()
model_config = ModelConfig()
chat_manager = ChatManager()

# 应用自定义样式
StyleManager.apply_custom_css()

# 初始化session state
SessionManager.init_session_state()

# 侧边栏配置
with st.sidebar:
    st.title("🔧 AI模型配置")
    
    with st.container():
        st.markdown('<div class="config-section">', unsafe_allow_html=True)
        st.subheader("API 设置")
        
        # API提供商选择
        provider_options = list(api_config.providers.keys())
        current_provider_index = 0
        if st.session_state.api_provider in provider_options:
            current_provider_index = provider_options.index(st.session_state.api_provider)
        
        api_provider = st.selectbox(
            "选择API提供商",
            provider_options,
            index=current_provider_index,
            help="选择您要使用的AI服务提供商"
        )
        
        # API Key输入
        api_key = st.text_input(
            "API Key",
            value=st.session_state.api_key,
            type="password",
            help="输入您的API密钥"
        )
        
        # API URL输入
        provider_info = api_config.get_provider_info(api_provider)
        if api_config.requires_custom_url(api_provider):
            api_url = st.text_input(
                "API URL",
                value=st.session_state.api_url,
                help="输入API服务的完整URL"
            )
        else:
            api_url = provider_info.get("base_url", "")
            st.text_input("API URL", value=api_url, disabled=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="config-section">', unsafe_allow_html=True)
        st.subheader("模型参数")
        
        # 模型选择
        if api_provider == "自定义API":
            # 自定义API允许用户输入任意模型名称
            model_name = st.text_input(
                "模型名称",
                value=st.session_state.model_name,
                help="输入要使用的模型名称，例如：gpt-3.5-turbo, claude-3, gemini-pro等"
            )
        else:
            # 预定义的API提供商使用下拉选择
            model_options = api_config.get_models(api_provider)
            current_model_index = 0
            if st.session_state.model_name in model_options:
                current_model_index = model_options.index(st.session_state.model_name)
            
            model_name = st.selectbox(
                "选择模型",
                model_options,
                index=current_model_index,
                help="选择要使用的AI模型"
            )
        
        # 温度设置
        temp_range = model_config.get_param_range("temperature")
        temperature = st.slider(
            "Temperature (创造性)",
            min_value=temp_range["min"],
            max_value=temp_range["max"],
            value=st.session_state.temperature,
            step=temp_range["step"],
            help=model_config.get_param_description("temperature")
        )
        
        # 最大token数
        token_range = model_config.get_param_range("max_tokens")
        max_tokens = st.slider(
            "Max Tokens (最大长度)",
            min_value=token_range["min"],
            max_value=token_range["max"],
            value=st.session_state.max_tokens,
            step=token_range["step"],
            help=model_config.get_param_description("max_tokens")
        )
        
        # 系统提示
        system_prompt = st.text_area(
            "系统提示 (可选)",
            value=st.session_state.system_prompt,
            height=100,
            help="设置AI助手的角色和行为指导"
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # 保存配置按钮
    if st.button("💾 保存配置", use_container_width=True):
        if api_key:
            # 保存配置
            config_data = {
                "api_key": api_key,
                "api_url": api_url,
                "api_provider": api_provider,
                "model_name": model_name,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "system_prompt": system_prompt,
                "api_configured": True
            }
            SessionManager.save_config(config_data)
            
            # 更新聊天管理器
            chat_manager.update_client(api_key, api_url, model_name)
            
            # 测试连接
            with st.spinner("测试API连接..."):
                test_result = chat_manager.test_connection()
                if test_result["success"]:
                    st.success("✅ 配置已保存，API连接正常！")
                else:
                    st.warning(f"⚠️ 配置已保存，但API连接测试失败: {test_result['message']}")
        else:
            st.error("❌ 请输入API Key")
    
    # 测试连接按钮
    if st.button("🔗 测试连接", use_container_width=True):
        if st.session_state.api_configured:
            with st.spinner("测试连接中..."):
                test_result = chat_manager.test_connection()
                if test_result["success"]:
                    st.success("✅ API连接正常")
                else:
                    st.error(f"❌ 连接失败: {test_result['message']}")
        else:
            st.error("❌ 请先配置API")
    
    # 清空对话按钮
    if st.button("🗑️ 清空对话", use_container_width=True):
        SessionManager.clear_messages()
        st.rerun()
    
    # 配置状态显示
    st.markdown("---")
    if st.session_state.api_configured:
        st.markdown('<p class="status-success">🟢 API已配置</p>', unsafe_allow_html=True)
        
        # 显示当前配置信息
        st.markdown(f"**提供商:** {st.session_state.api_provider}")
        st.markdown(f"**模型:** {st.session_state.model_name}")
        st.markdown(f"**Temperature:** {st.session_state.temperature}")
        
        # 显示对话统计
        if st.session_state.messages:
            stats = TokenCounter.get_conversation_stats(st.session_state.messages)
            st.markdown(f"**消息数:** {stats['message_count']}")
            st.markdown(f"**预估Token:** {stats['total_tokens']}")
    else:
        st.markdown('<p class="status-error">🔴 请配置API</p>', unsafe_allow_html=True)

# 主界面
st.title("🤖 AI Chat Assistant")
st.markdown("与AI助手进行智能对话，支持多种模型和自定义配置")

# 模型信息显示
if st.session_state.api_configured:
    # 获取对话统计
    stats = TokenCounter.get_conversation_stats(st.session_state.messages) if st.session_state.messages else {"message_count": 0, "total_tokens": 0}
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("当前模型", st.session_state.model_name)
    with col2:
        st.metric("Temperature", f"{st.session_state.temperature:.1f}")
    with col3:
        st.metric("消息数", stats["message_count"])
    with col4:
        st.metric("预估Token", stats["total_tokens"])
    
    st.markdown(f'''
    <div class="model-info">
        <strong>🎯 当前配置:</strong> {st.session_state.api_provider} - {st.session_state.model_name} | 
        <strong>🌡️ Temperature:</strong> {st.session_state.temperature} | 
        <strong>📏 Max Tokens:</strong> {st.session_state.max_tokens}
    </div>
    ''', unsafe_allow_html=True)
else:
    st.info("👈 请在侧边栏配置API设置以开始使用")

# 聊天界面
chat_container = st.container()

with chat_container:
    # 显示聊天历史
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# 用户输入
if prompt := st.chat_input("请输入您的问题...", disabled=not st.session_state.api_configured):
    if not st.session_state.api_configured:
        st.error("请先在侧边栏配置API设置")
    else:
        # 确保聊天管理器已配置
        if not chat_manager.client:
            chat_manager.update_client(
                st.session_state.api_key,
                st.session_state.api_url,
                st.session_state.model_name
            )
        
        # 添加用户消息
        SessionManager.add_message("user", prompt)
        
        # 显示用户消息
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # 生成AI回复
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            try:
                # 获取用于API的消息格式
                messages = SessionManager.get_messages_for_api()
                
                # 发送消息并获取流式响应
                response_generator = chat_manager.send_message(
                    messages=messages,
                    temperature=st.session_state.temperature,
                    max_tokens=st.session_state.max_tokens
                )
                
                # 处理流式响应
                for chunk in response_generator:
                    if chunk.startswith("错误:"):
                        st.error(chunk)
                        full_response = "抱歉，发生了错误，请检查API配置和网络连接。"
                        break
                    else:
                        full_response += chunk
                        message_placeholder.markdown(full_response + "▌")
                
                # 显示最终响应
                message_placeholder.markdown(full_response)
                    
            except Exception as e:
                error_msg = f"发生错误: {str(e)}"
                st.error(error_msg)
                full_response = "抱歉，发生了错误，请检查API配置。"
                message_placeholder.markdown(full_response)
        
        # 添加AI回复到历史
        if full_response and not full_response.startswith("抱歉"):
            SessionManager.add_message("assistant", full_response)

# 页脚
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; padding: 1rem;'>"
    "🚀 AI Chat Assistant | 支持多种AI模型 | 自定义配置<br>"
    "<small>💡 提示：浏览器控制台中的analytics.js错误不影响应用功能，可以忽略</small>"
    "</div>",
    unsafe_allow_html=True
)