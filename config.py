import streamlit as st
from typing import Dict, List, Optional
import json

class APIConfig:
    """API配置管理类"""
    
    def __init__(self):
        self.providers = {
            "OpenAI": {
                "name": "OpenAI",
                "base_url": "https://api.openai.com/v1",
                "models": ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo", "gpt-3.5-turbo-16k"],
                "requires_custom_url": False
            },
            "Azure OpenAI": {
                "name": "Azure OpenAI",
                "base_url": "https://your-resource.openai.azure.com",
                "models": ["gpt-4", "gpt-35-turbo"],
                "requires_custom_url": True
            },
            "自定义API": {
                "name": "自定义API",
                "base_url": "https://api.example.com/v1",
                "models": ["gpt-3.5-turbo", "gpt-4", "claude-3", "gemini-pro"],
                "requires_custom_url": True
            }
        }
    
    def get_provider_info(self, provider_name: str) -> Dict:
        """获取提供商信息"""
        return self.providers.get(provider_name, {})
    
    def get_models(self, provider_name: str) -> List[str]:
        """获取提供商支持的模型列表"""
        provider = self.providers.get(provider_name, {})
        return provider.get("models", [])
    
    def get_base_url(self, provider_name: str) -> str:
        """获取提供商的基础URL"""
        provider = self.providers.get(provider_name, {})
        return provider.get("base_url", "")
    
    def requires_custom_url(self, provider_name: str) -> bool:
        """检查是否需要自定义URL"""
        provider = self.providers.get(provider_name, {})
        return provider.get("requires_custom_url", False)

class ModelConfig:
    """模型配置管理类"""
    
    def __init__(self):
        self.default_params = {
            "temperature": 0.7,
            "max_tokens": 2000,
            "top_p": 1.0,
            "frequency_penalty": 0.0,
            "presence_penalty": 0.0
        }
        
        self.param_ranges = {
            "temperature": {"min": 0.0, "max": 2.0, "step": 0.1},
            "max_tokens": {"min": 100, "max": 4000, "step": 100},
            "top_p": {"min": 0.0, "max": 1.0, "step": 0.1},
            "frequency_penalty": {"min": -2.0, "max": 2.0, "step": 0.1},
            "presence_penalty": {"min": -2.0, "max": 2.0, "step": 0.1}
        }
        
        self.param_descriptions = {
            "temperature": "控制回答的随机性和创造性。值越高越有创造性，值越低越准确一致。",
            "max_tokens": "控制回答的最大长度。注意：过长的回答会消耗更多token。",
            "top_p": "核采样参数。控制模型考虑的词汇范围，影响回答的多样性。",
            "frequency_penalty": "频率惩罚。正值会减少重复词汇的使用。",
            "presence_penalty": "存在惩罚。正值会鼓励模型谈论新话题。"
        }
    
    def get_default_params(self) -> Dict:
        """获取默认参数"""
        return self.default_params.copy()
    
    def get_param_range(self, param_name: str) -> Dict:
        """获取参数范围"""
        return self.param_ranges.get(param_name, {})
    
    def get_param_description(self, param_name: str) -> str:
        """获取参数描述"""
        return self.param_descriptions.get(param_name, "")
    
    def validate_params(self, params: Dict) -> Dict:
        """验证和修正参数"""
        validated = {}
        for param, value in params.items():
            if param in self.param_ranges:
                range_info = self.param_ranges[param]
                validated[param] = max(range_info["min"], min(range_info["max"], value))
            else:
                validated[param] = value
        return validated

class SessionManager:
    """Session状态管理类"""
    
    @staticmethod
    def init_session_state():
        """初始化session状态"""
        default_states = {
            "messages": [],
            "api_configured": False,
            "api_key": "",
            "api_url": "https://api.openai.com/v1",
            "api_provider": "OpenAI",
            "model_name": "gpt-3.5-turbo",
            "temperature": 0.7,
            "max_tokens": 2000,
            "top_p": 1.0,
            "frequency_penalty": 0.0,
            "presence_penalty": 0.0,
            "system_prompt": "",
            "chat_history_limit": 20
        }
        
        for key, default_value in default_states.items():
            if key not in st.session_state:
                st.session_state[key] = default_value
    
    @staticmethod
    def save_config(config_data: Dict):
        """保存配置到session"""
        for key, value in config_data.items():
            if key in st.session_state:
                st.session_state[key] = value
    
    @staticmethod
    def get_config() -> Dict:
        """获取当前配置"""
        config_keys = [
            "api_key", "api_url", "api_provider", "model_name",
            "temperature", "max_tokens", "top_p", 
            "frequency_penalty", "presence_penalty", "system_prompt"
        ]
        return {key: st.session_state.get(key, "") for key in config_keys}
    
    @staticmethod
    def clear_messages():
        """清空消息历史"""
        st.session_state.messages = []
    
    @staticmethod
    def add_message(role: str, content: str):
        """添加消息到历史"""
        st.session_state.messages.append({
            "role": role,
            "content": content,
            "timestamp": st.session_state.get("chat_history_limit", 20)
        })
        
        # 限制历史消息数量
        limit = st.session_state.get("chat_history_limit", 20)
        if len(st.session_state.messages) > limit:
            st.session_state.messages = st.session_state.messages[-limit:]
    
    @staticmethod
    def get_messages_for_api() -> List[Dict]:
        """获取用于API调用的消息格式"""
        messages = []
        
        # 添加系统提示（如果有）
        system_prompt = st.session_state.get("system_prompt", "").strip()
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # 添加对话历史
        for msg in st.session_state.messages:
            messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        return messages

class StyleManager:
    """样式管理类"""
    
    @staticmethod
    def get_custom_css() -> str:
        """获取自定义CSS样式"""
        return """
        <style>
            .main {
                padding-top: 2rem;
            }
            
            .stChatMessage {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 1rem;
                margin: 0.5rem 0;
                border-left: 4px solid #007bff;
            }
            
            .user-message {
                background-color: #e3f2fd;
                border-left: 4px solid #2196f3;
            }
            
            .assistant-message {
                background-color: #f3e5f5;
                border-left: 4px solid #9c27b0;
            }
            
            .config-section {
                background-color: #f8f9fa;
                padding: 1.5rem;
                border-radius: 10px;
                margin-bottom: 1rem;
                border: 1px solid #dee2e6;
            }
            
            .status-success {
                color: #28a745;
                font-weight: bold;
            }
            
            .status-error {
                color: #dc3545;
                font-weight: bold;
            }
            
            .model-info {
                background-color: #e8f4fd;
                padding: 1rem;
                border-radius: 8px;
                margin-bottom: 1rem;
                border-left: 4px solid #17a2b8;
            }
            
            .metric-card {
                background-color: #ffffff;
                padding: 1rem;
                border-radius: 8px;
                border: 1px solid #dee2e6;
                margin-bottom: 0.5rem;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            
            .sidebar .stSelectbox {
                margin-bottom: 1rem;
            }
            
            .chat-input {
                position: sticky;
                bottom: 0;
                background-color: white;
                padding: 1rem 0;
                border-top: 1px solid #dee2e6;
            }
        </style>
        """
    
    @staticmethod
    def apply_custom_css():
        """应用自定义CSS样式"""
        st.markdown(StyleManager.get_custom_css(), unsafe_allow_html=True)