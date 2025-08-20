# 智能地图导航系统

一个集成了腾讯地图API和AI助手的智能导航Web应用。

## 功能特性

- 🗺️ **腾讯地图集成**: 支持地图显示、缩放、平移等基本操作
- 🔍 **地点搜索**: 支持关键词搜索和区域限定搜索
- 🛣️ **路径规划**: 支持驾车、步行、骑行、公交等多种出行方式
- 🚦 **路况查看**: 实时查看道路拥堵情况
- 🤖 **AI助手**: 集成OpenAI API，提供智能问答服务
- 📍 **定位功能**: 获取用户当前位置并在地图上显示

## 技术栈

- **后端**: Python Flask
- **前端**: HTML5, CSS3, JavaScript
- **地图API**: 腾讯地图JavaScript API
- **AI服务**: OpenAI GPT API

## 安装和配置

### 1. 克隆项目

```bash
git clone <项目地址>
cd AI-guide-2
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件并添加以下配置：

```env
TENCENT_MAP_KEY=your_tencent_map_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

**获取API密钥：**
- 腾讯地图API密钥: 访问 [腾讯地图开放平台](https://lbs.qq.com/) 申请
- OpenAI API密钥: 访问 [OpenAI平台](https://platform.openai.com/) 申请

### 4. 运行应用

```bash
python app.py
```

应用将在 `http://localhost:5000` 启动。

## 使用说明

### 地图操作
- **缩放**: 使用鼠标滚轮或地图控件
- **平移**: 拖拽地图
- **定位**: 点击右上角"定位"按钮获取当前位置

### 地点搜索
1. 在左侧面板输入搜索关键词
2. 可选择搜索区域（如：北京、上海等）
3. 点击"搜索地点"按钮
4. 点击搜索结果可在地图上添加标记

### 路径规划
1. 输入起点和终点
2. 选择出行方式（驾车/步行/骑行/公交）
3. 点击"规划路径"查看路线
4. 点击"查看路况"获取实时交通信息

### AI助手
1. 在聊天框中输入问题
2. 按回车键或点击"发送"按钮
3. 等待AI回复

## API接口

### 地图相关接口

- `POST /api/map/search` - 搜索地点
- `POST /api/map/route` - 路径规划
- `POST /api/map/traffic` - 获取路况
- `POST /api/map/geocoder` - 地址解析
- `GET /api/map/key` - 获取地图API密钥

### AI相关接口

- `POST /api/llm/chat` - 与AI助手对话

## 项目结构

```
AI-guide-2/
├── app.py              # Flask后端应用
├── requirements.txt    # Python依赖
├── templates/          # HTML模板
│   └── index.html     # 主页面
├── .env               # 环境变量配置
└── README.md          # 项目说明
```

## 注意事项

1. **API密钥安全**: 请妥善保管您的API密钥，不要将其提交到版本控制系统
2. **网络要求**: 应用需要网络连接以访问腾讯地图和OpenAI服务
3. **浏览器兼容性**: 建议使用现代浏览器（Chrome、Firefox、Safari、Edge）
4. **地理定位**: 首次使用定位功能时，浏览器会请求位置权限

## 故障排除

### 地图无法加载
- 检查腾讯地图API密钥是否正确配置
- 确认网络连接正常
- 查看浏览器控制台是否有错误信息

### AI助手无响应
- 检查OpenAI API密钥是否正确配置
- 确认API密钥有足够的额度
- 检查网络连接

### 路径规划失败
- 确认起点和终点地址格式正确
- 检查腾讯地图API服务状态
- 尝试使用不同的出行方式

## 许可证

本项目仅供学习和研究使用。

## 贡献

欢迎提交Issue和Pull Request来改进这个项目。 