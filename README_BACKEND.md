# AI Guide 智能地图导航系统 - 后端架构

## 项目概述

本项目是一个基于腾讯地图和OpenAI的智能地图导航系统，采用前后端分离架构，支持自然语言AI对话，能够解析用户意图并自动调用地图搜索和路径规划API。

## 架构设计

### 目录结构

```
AI guide-2/
├── backend/                    # 后端代码目录
│   ├── __init__.py
│   ├── app.py                  # 主应用文件
│   ├── config.py               # 配置文件
│   ├── controllers/            # 控制器层
│   │   ├── __init__.py
│   │   ├── map_controller.py   # 地图相关API控制器
│   │   └── ai_controller.py    # AI相关API控制器
│   ├── services/               # 服务层
│   │   ├── __init__.py
│   │   ├── map_service.py      # 地图服务
│   │   └── llm_service.py      # LLM服务
│   └── utils/                  # 工具模块
│       ├── __init__.py
│       ├── logger.py           # 日志工具
│       └── exceptions.py       # 自定义异常
├── templates/                  # 前端模板
│   └── index.html              # 主页面
├── logs/                       # 日志目录
├── run_backend.py              # 后端启动脚本
├── start_backend.bat           # Windows启动脚本
├── requirements.txt            # Python依赖
└── README_BACKEND.md           # 本文档
```

### 架构层次

1. **控制器层 (Controllers)**
   - 处理HTTP请求和响应
   - 参数验证和错误处理
   - 调用服务层处理业务逻辑

2. **服务层 (Services)**
   - 封装业务逻辑
   - 调用外部API（腾讯地图、OpenAI）
   - 数据处理和转换

3. **工具层 (Utils)**
   - 日志记录
   - 异常处理
   - 通用工具函数

## API接口

### 地图相关接口

#### 1. 获取地图密钥
```
GET /api/map/key
```

#### 2. 地址解析
```
POST /api/map/geocoder
Content-Type: application/json

{
    "address": "北京市海淀区中关村"
}
```

#### 3. 地点搜索
```
POST /api/map/search
Content-Type: application/json

{
    "keyword": "餐厅",
    "location": "北京",
    "current_location": "39.908802,116.397502"
}
```

#### 4. 路径规划
```
POST /api/map/route
Content-Type: application/json

{
    "from": "39.908802,116.397502",
    "to": "39.904202,116.407394",
    "mode": "driving",
    "fromName": "起点",
    "toName": "终点"
}
```

#### 5. 路况查询
```
POST /api/map/traffic
Content-Type: application/json

{
    "bounds": "39.8,116.3,40.0,116.5"
}
```

### AI相关接口

#### 1. AI对话
```
POST /api/ai/chat
Content-Type: application/json

{
    "message": "搜索附近的餐厅",
    "current_location": "39.908802,116.397502"
}
```

#### 2. 意图分析
```
POST /api/ai/intent
Content-Type: application/json

{
    "message": "从北京站到天安门怎么走"
}
```

## 配置说明

### 环境变量

创建 `.env` 文件并配置以下变量：

```env
# 腾讯地图API配置
TENCENT_MAP_KEY=your_tencent_map_key

# OpenAI API配置
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo

# Flask配置
SECRET_KEY=your_secret_key
DEBUG=True

# 日志配置
LOG_LEVEL=INFO
LOG_FILE=app.log
```

## 启动方式

### 方式一：使用批处理文件（Windows）
```bash
start_backend.bat
```

### 方式二：直接运行Python脚本
```bash
python run_backend.py
```

### 方式三：使用Flask开发服务器
```bash
cd backend
python app.py
```

## 依赖安装

```bash
pip install -r requirements.txt
```

## 主要特性

1. **前后端分离**
   - 前端只负责用户交互和界面展示
   - 后端统一处理所有API调用和业务逻辑

2. **模块化设计**
   - 控制器、服务、工具层职责明确
   - 易于维护和扩展

3. **错误处理**
   - 统一的异常处理机制
   - 详细的日志记录

4. **配置管理**
   - 环境变量配置
   - 配置验证机制

5. **API标准化**
   - RESTful API设计
   - 统一的响应格式

## 开发说明

### 添加新的API接口

1. 在 `controllers/` 目录下创建或修改控制器
2. 在 `services/` 目录下实现业务逻辑
3. 在 `app.py` 中注册路由

### 添加新的服务

1. 在 `services/` 目录下创建服务类
2. 实现相应的业务方法
3. 在控制器中调用服务

### 日志记录

```python
from backend.utils.logger import logger

logger.info("信息日志")
logger.error("错误日志")
logger.debug("调试日志")
```

## 部署说明

### 生产环境部署

1. 设置 `DEBUG=False`
2. 配置生产环境的数据库和缓存
3. 使用WSGI服务器（如Gunicorn）
4. 配置反向代理（如Nginx）

### Docker部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 5000

CMD ["python", "run_backend.py"]
```

## 故障排除

### 常见问题

1. **API密钥错误**
   - 检查 `.env` 文件中的API密钥配置
   - 确认密钥有效且有足够权限

2. **依赖包安装失败**
   - 升级pip: `pip install --upgrade pip`
   - 使用国内镜像: `pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt`

3. **端口被占用**
   - 修改 `app.py` 中的端口号
   - 或停止占用端口的进程

### 日志查看

日志文件位于 `logs/app.log`，可以通过以下命令查看：

```bash
tail -f logs/app.log
```

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

## 许可证

本项目采用 MIT 许可证。 