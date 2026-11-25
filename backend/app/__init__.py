# -*- coding: utf-8 -*-
"""
Flask应用工厂模块
负责创建和配置Flask应用实例
"""

from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

# 初始化扩展实例（延迟绑定到app）
db = SQLAlchemy()
jwt = JWTManager()


def create_app():
    """
    应用工厂函数：创建并配置Flask应用
    Returns:
        Flask: 配置完成的Flask应用实例
    """
    app = Flask(__name__)

    # 加载配置
    app.config.from_object('app.config.Config')

    # 初始化扩展
    db.init_app(app)
    jwt.init_app(app)

    # 启用跨域支持，允许前端请求
    CORS(app, supports_credentials=True)

    # 注册所有蓝图路由
    from app.routes.auth import auth_bp
    from app.routes.user import user_bp
    from app.routes.menu import menu_bp
    from app.routes.role import role_bp
    from app.routes.student import student_bp
    from app.routes.score import score_bp
    from app.routes.analysis import analysis_bp
    from app.routes.warning import warning_bp
    from app.routes.export import export_bp
    from app.routes.upload import upload_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.bigscreen import bigscreen_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(menu_bp, url_prefix='/api/menu')
    app.register_blueprint(role_bp, url_prefix='/api/role')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(score_bp, url_prefix='/api/score')
    app.register_blueprint(analysis_bp, url_prefix='/api/analysis')
    app.register_blueprint(warning_bp, url_prefix='/api/warning')
    app.register_blueprint(export_bp, url_prefix='/api/export')
    app.register_blueprint(upload_bp, url_prefix='/api/upload')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(bigscreen_bp, url_prefix='/api/bigscreen')

    return app
