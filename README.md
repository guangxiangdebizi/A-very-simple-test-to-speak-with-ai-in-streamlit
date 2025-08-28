# AI Chat Assistant

一个基于Streamlit的美观AI聊天应用，支持多种大语言模型API配置。

## 功能特点

- 🎨 **美观界面**: 现代化的UI设计，响应式布局
- 🔧 **灵活配置**: 支持OpenAI、Azure OpenAI和自定义API
- 🤖 **多模型支持**: GPT-4、GPT-3.5、Claude等多种模型
- ⚙️ **参数调节**: 可调节Temperature、Max Tokens等参数
- 💬 **流式对话**: 实时流式响应，体验更流畅
- 📱 **响应式设计**: 适配不同屏幕尺寸

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

```bash
streamlit run app.py
```

### 3. 配置API

1. 在侧边栏选择API提供商
2. 输入您的API Key
3. 配置API URL（如需要）
4. 选择模型和参数
5. 点击"保存配置"

## 支持的API提供商

### OpenAI
- 官方OpenAI API
- 支持GPT-4、GPT-3.5-turbo等模型
- 默认API URL: `https://api.openai.com/v1`

### Azure OpenAI
- Microsoft Azure OpenAI服务
- 需要配置Azure端点URL
- 支持企业级部署

### 自定义API
- 支持兼容OpenAI格式的第三方API
- 可配置自定义API URL
- 灵活适配各种AI服务

## 配置说明

### 模型参数

- **Temperature**: 控制回答的创造性和随机性（0.0-2.0）
- **Max Tokens**: 控制回答的最大长度（100-4000）
- **Model**: 选择要使用的AI模型

### API配置

- **API Key**: 您的API密钥（安全存储在session中）
- **API URL**: API服务端点URL
- **Provider**: API服务提供商

## 使用技巧

1. **调节Temperature**: 
   - 0.0-0.3: 更准确、一致的回答
   - 0.4-0.7: 平衡创造性和准确性
   - 0.8-2.0: 更有创造性和多样性

2. **选择合适的模型**:
   - GPT-4: 最强性能，适合复杂任务
   - GPT-3.5-turbo: 性价比高，适合日常对话

3. **管理对话长度**:
   - 使用"清空对话"重置上下文
   - 调节Max Tokens控制回答长度

## 技术栈

- **前端框架**: Streamlit
- **HTTP客户端**: Requests
- **AI API**: OpenAI Compatible APIs
- **样式**: 自定义CSS

## 安全说明

- API Key仅存储在浏览器session中
- 不会持久化保存敏感信息
- 建议使用环境变量管理API密钥

## 故障排除

### 常见问题

1. **API请求失败**
   - 检查API Key是否正确
   - 确认API URL格式正确
   - 检查网络连接

2. **模型不可用**
   - 确认选择的模型在您的API账户中可用
   - 检查API配额和余额

3. **响应缓慢**
   - 降低Max Tokens设置
   - 检查网络延迟
   - 尝试其他模型

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request来改进这个项目！