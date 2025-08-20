"""
后端主应用
整合所有模块，提供统一的API接口
"""
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from backend.config import Config
from backend.utils.logger import logger
from backend.utils.exceptions import ConfigError
from backend.controllers.map_controller import map_bp
from backend.controllers.ai_controller import ai_bp

def create_app():
    """创建Flask应用"""
    # 设置模板文件夹路径为项目根目录下的templates
    import os
    from pathlib import Path
    template_dir = Path(__file__).parent.parent / 'templates'
    app = Flask(__name__, template_folder=str(template_dir))
    
    # 配置应用
    app.config.from_object(Config)
    
    # 启用CORS
    CORS(app)
    
    # 验证配置
    try:
        Config.validate_config()
        logger.info("配置验证通过")
    except ConfigError as e:
        logger.error(f"配置验证失败: {e}")
        raise
    
    # 注册蓝图
    app.register_blueprint(map_bp)
    app.register_blueprint(ai_bp)
    
    # 主页路由
    @app.route('/')
    def index():
        """主页"""
        return render_template('index_new.html')
    
    # 健康检查
    @app.route('/health')
    def health():
        """健康检查"""
        return jsonify({
            'status': 'ok',
            'message': 'AI Guide Backend is running'
        })
    
    # 错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'status': 1,
            'message': '接口不存在'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"服务器内部错误: {error}")
        return jsonify({
            'status': 1,
            'message': '服务器内部错误'
        }), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        logger.error(f"未处理的异常: {error}")
        return jsonify({
            'status': 1,
            'message': '系统错误'
        }), 500
    
    logger.info("Flask应用创建成功")
    return app

# 创建应用实例
app = create_app()

if __name__ == '__main__':
    logger.info("启动AI Guide后端服务")
    app.run(
        host='0.0.0.0',
        port=Config.PORT,
        debug=Config.DEBUG
    ) 