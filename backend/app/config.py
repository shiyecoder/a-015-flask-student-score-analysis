# -*- coding: utf-8 -*-
"""
应用配置模块
集中管理所有配置项，包括数据库、JWT、文件上传等
"""

import os
from datetime import timedelta


class Config:
    """应用配置类"""

    # 密钥配置
    SECRET_KEY = 'REPLACED_SENSITIVE_PLACEHOLDER'

    # MySQL数据库配置
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:123456@localhost:3306/student_score_analysis?charset=utf8mb4'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False

    # JWT令牌配置
    JWT_SECRET_KEY = 'REPLACED_SENSITIVE_PLACEHOLDER'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # 文件上传配置：保存到D盘项目同名目录
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 最大上传16MB

    # 允许的图片格式
    ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    # 允许的文件格式
    ALLOWED_FILE_EXTENSIONS = {'xlsx', 'xls', 'csv'}
