import requests
import json
import time
from typing import Dict, List, Generator, Optional
import streamlit as st

class AIClient:
    """AI API客户端类"""
    
    def __init__(self, api_key: str, api_url: str, model: str):
        self.api_key = api_key
        self.api_url = api_url.rstrip('/')
        self.model = model
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "AI-Chat-Assistant/1.0"
        })
    
    def test_connection(self) -> Dict[str, any]:
        """测试API连接"""
        try:
            # 尝试获取模型列表或发送测试请求
            response = self.session.get(
                f"{self.api_url}/models",
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": "连接成功",
                    "models": response.json().get("data", [])
                }
            else:
                return {
                    "success": False,
                    "message": f"连接失败: HTTP {response.status_code}",
                    "error": response.text
                }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "message": "连接超时，请检查网络或API URL",
                "error": "Timeout"
            }
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "message": "无法连接到API服务器",
                "error": "Connection Error"
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"连接测试失败: {str(e)}",
                "error": str(e)
            }
    
    def chat_completion(self, 
                       messages: List[Dict], 
                       temperature: float = 0.7,
                       max_tokens: int = 2000,
                       stream: bool = True,
                       **kwargs) -> Generator[str, None, None]:
        """聊天完成API调用"""
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
            **kwargs
        }
        
        try:
            response = self.session.post(
                f"{self.api_url}/chat/completions",
                json=payload,
                stream=stream,
                timeout=60
            )
            
            if response.status_code != 200:
                error_msg = f"API请求失败: HTTP {response.status_code}\n{response.text}"
                yield f"错误: {error_msg}"
                return
            
            if stream:
                yield from self._handle_stream_response(response)
            else:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0]['message']['content']
                    yield content
                else:
                    yield "错误: 无效的API响应格式"
                    
        except requests.exceptions.Timeout:
            yield "错误: 请求超时，请稍后重试"
        except requests.exceptions.ConnectionError:
            yield "错误: 网络连接失败，请检查网络设置"
        except Exception as e:
            yield f"错误: {str(e)}"
    
    def _handle_stream_response(self, response) -> Generator[str, None, None]:
        """处理流式响应"""
        full_content = ""
        
        try:
            for line in response.iter_lines():
                if line:
                    line = line.decode('utf-8')
                    if line.startswith('data: '):
                        line = line[6:]
                        if line.strip() == '[DONE]':
                            break
                        
                        try:
                            chunk = json.loads(line)
                            if 'choices' in chunk and len(chunk['choices']) > 0:
                                delta = chunk['choices'][0].get('delta', {})
                                if 'content' in delta:
                                    content = delta['content']
                                    full_content += content
                                    yield content
                                    
                                # 检查是否完成
                                finish_reason = chunk['choices'][0].get('finish_reason')
                                if finish_reason:
                                    break
                                    
                        except json.JSONDecodeError:
                            continue
                        except KeyError:
                            continue
                            
        except Exception as e:
            yield f"\n\n错误: 处理响应时发生异常: {str(e)}"
    
    def get_available_models(self) -> List[str]:
        """获取可用模型列表"""
        try:
            response = self.session.get(
                f"{self.api_url}/models",
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data:
                    return [model['id'] for model in data['data']]
                else:
                    return []
            else:
                return []
                
        except Exception:
            return []

class ChatManager:
    """聊天管理器"""
    
    def __init__(self):
        self.client = None
        self.current_config = {}
    
    def update_client(self, api_key: str, api_url: str, model: str):
        """更新AI客户端"""
        self.client = AIClient(api_key, api_url, model)
        self.current_config = {
            "api_key": api_key,
            "api_url": api_url,
            "model": model
        }
    
    def test_connection(self) -> Dict[str, any]:
        """测试连接"""
        if not self.client:
            return {
                "success": False,
                "message": "客户端未初始化",
                "error": "No client"
            }
        return self.client.test_connection()
    
    def send_message(self, 
                    messages: List[Dict],
                    temperature: float = 0.7,
                    max_tokens: int = 2000,
                    **kwargs) -> Generator[str, None, None]:
        """发送消息"""
        if not self.client:
            yield "错误: AI客户端未配置"
            return
        
        yield from self.client.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
    
    def get_models(self) -> List[str]:
        """获取可用模型"""
        if not self.client:
            return []
        return self.client.get_available_models()

class MessageFormatter:
    """消息格式化器"""
    
    @staticmethod
    def format_message_for_display(role: str, content: str, timestamp: Optional[str] = None) -> str:
        """格式化消息用于显示"""
        if role == "user":
            icon = "👤"
            style_class = "user-message"
        elif role == "assistant":
            icon = "🤖"
            style_class = "assistant-message"
        elif role == "system":
            icon = "⚙️"
            style_class = "system-message"
        else:
            icon = "💬"
            style_class = "default-message"
        
        return f'<div class="{style_class}">{icon} {content}</div>'
    
    @staticmethod
    def format_error_message(error: str) -> str:
        """格式化错误消息"""
        return f'<div class="error-message">❌ {error}</div>'
    
    @staticmethod
    def format_system_message(message: str) -> str:
        """格式化系统消息"""
        return f'<div class="system-message">ℹ️ {message}</div>'
    
    @staticmethod
    def truncate_message(content: str, max_length: int = 1000) -> str:
        """截断过长的消息"""
        if len(content) <= max_length:
            return content
        return content[:max_length] + "...[消息已截断]"

class TokenCounter:
    """Token计数器（简单估算）"""
    
    @staticmethod
    def estimate_tokens(text: str) -> int:
        """估算文本的token数量"""
        # 简单估算：英文约4个字符=1个token，中文约1.5个字符=1个token
        chinese_chars = len([c for c in text if '\u4e00' <= c <= '\u9fff'])
        other_chars = len(text) - chinese_chars
        
        estimated_tokens = (chinese_chars / 1.5) + (other_chars / 4)
        return int(estimated_tokens)
    
    @staticmethod
    def estimate_cost(tokens: int, model: str) -> float:
        """估算成本（美元）"""
        # 简化的价格表（实际价格可能有变化）
        prices = {
            "gpt-4": 0.03 / 1000,  # $0.03 per 1K tokens
            "gpt-4-turbo": 0.01 / 1000,  # $0.01 per 1K tokens
            "gpt-3.5-turbo": 0.002 / 1000,  # $0.002 per 1K tokens
            "gpt-3.5-turbo-16k": 0.004 / 1000,  # $0.004 per 1K tokens
        }
        
        price_per_token = prices.get(model, 0.002 / 1000)  # 默认价格
        return tokens * price_per_token
    
    @staticmethod
    def get_conversation_stats(messages: List[Dict]) -> Dict:
        """获取对话统计信息"""
        total_tokens = 0
        message_count = len(messages)
        
        for msg in messages:
            total_tokens += TokenCounter.estimate_tokens(msg.get('content', ''))
        
        return {
            "message_count": message_count,
            "total_tokens": total_tokens,
            "avg_tokens_per_message": total_tokens / max(message_count, 1)
        }