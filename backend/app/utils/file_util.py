# -*- coding: utf-8 -*-
"""
文件上传工具模块
处理图片和文件的上传、保存、路径管理等功能
所有上传文件保存到D盘项目同名目录下
"""

import os
import uuid
from datetime import datetime
from flask import current_app
from werkzeug.utils import secure_filename


def get_upload_path(sub_dir=''):
    """
    获取上传文件的保存路径
    Args:
        sub_dir: 子目录名称（如 'avatar', 'import' 等）
    Returns:
        完整的保存路径
    """
    base_path = current_app.config['UPLOAD_FOLDER']
    if sub_dir:
        path = os.path.join(base_path, sub_dir)
    else:
        path = base_path
    # 确保目录存在
    os.makedirs(path, exist_ok=True)
    return path


def allowed_image(filename):
    """
    检查文件是否为允许的图片格式
    Args:
        filename: 文件名
    Returns:
        bool: 是否允许上传
    """
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config['ALLOWED_IMAGE_EXTENSIONS']


def allowed_file(filename):
    """
    检查文件是否为允许的文件格式（Excel/CSV）
    Args:
        filename: 文件名
    Returns:
        bool: 是否允许上传
    """
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config['ALLOWED_FILE_EXTENSIONS']


def save_file(file, sub_dir=''):
    """
    保存上传的文件
    使用UUID重命名文件以避免冲突，按日期归类存放
    Args:
        file: 上传的文件对象
        sub_dir: 子目录名称
    Returns:
        tuple: (保存的相对路径, 原始文件名)
    """
    # 获取原始文件名和扩展名
    original_name = file.filename
    ext = original_name.rsplit('.', 1)[1].lower() if '.' in original_name else ''

    # 生成唯一文件名：日期_UUID.扩展名
    date_str = datetime.now().strftime('%Y%m%d')
    unique_name = f"{date_str}_{uuid.uuid4().hex[:8]}.{ext}"

    # 构建完整保存路径
    save_dir = get_upload_path(sub_dir)
    file_path = os.path.join(save_dir, unique_name)

    # 保存文件
    file.save(file_path)

    # 返回相对路径（供前端访问）
    relative_path = f"/uploads/{sub_dir}/{unique_name}" if sub_dir else f"/uploads/{unique_name}"
    return relative_path, original_name
