# -*- coding: utf-8 -*-
"""
应用启动入口
创建Flask应用实例并启动开发服务器
配置静态文件服务，支持上传文件的访问
"""

import os
from flask import send_from_directory
from app import create_app

app = create_app()


@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    """
    静态文件服务
    将/uploads/路径映射到D盘上传目录，使前端可以直接访问上传的文件
    """
    upload_dir = app.config['UPLOAD_FOLDER']
    return send_from_directory(upload_dir, filename)


if __name__ == '__main__':
    # 确保上传目录存在
    upload_folder = app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)

    # 启动开发服务器，端口8083
    app.run(host='0.0.0.0', port=8083, debug=True)
