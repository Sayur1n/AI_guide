#!/usr/bin/env python3
"""
后端启动脚本
启动重构后的后端服务
"""
import os
import sys
import logging
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/app.log', encoding='utf-8')
    ]
)

logger = logging.getLogger(__name__)

def main():
    """主函数"""
    try:
        # 检查必要的目录
        os.makedirs('logs', exist_ok=True)
        
        # 导入并启动应用
        from backend.app import app
        
        from backend.config import Config
        
        logger.info("启动AI Guide后端服务...")
        logger.info(f"服务地址: http://localhost:{Config.PORT}")
        logger.info(f"API文档: http://localhost:{Config.PORT}/health")
        
        app.run(
            host='0.0.0.0',
            port=Config.PORT,
            debug=Config.DEBUG
        )
        
    except ImportError as e:
        logger.error(f"导入模块失败: {e}")
        logger.error("请确保已安装所有依赖: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        logger.error(f"启动服务失败: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main() 