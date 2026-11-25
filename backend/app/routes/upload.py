# -*- coding: utf-8 -*-
"""
文件上传路由模块
处理通用文件上传和静态文件访问
所有文件保存到D盘项目同名目录
"""

import os
from flask import Blueprint, request, send_from_directory, current_app
from flask_jwt_extended import jwt_required
from app.utils.response import success, error
from app.utils.file_util import save_file, allowed_image, allowed_file

upload_bp = Blueprint('upload', __name__)


@upload_bp.route('/image', methods=['POST'])
@jwt_required()
def upload_image():
    """
    通用图片上传接口
    上传图片并返回可访问的路径
    """
    if 'file' not in request.files:
        return error('请选择要上传的图片')

    file = request.files['file']
    if file.filename == '':
        return error('请选择要上传的图片')

    if not allowed_image(file.filename):
        return error('不支持的图片格式，请上传png/jpg/jpeg/gif/webp格式')

    sub_dir = request.form.get('type', 'images')
    relative_path, original_name = save_file(file, sub_dir)

    return success({
        'url': relative_path,
        'name': original_name,
    }, '上传成功')


@upload_bp.route('/file', methods=['POST'])
@jwt_required()
def upload_file():
    """
    通用文件上传接口
    支持Excel/CSV文件上传
    """
    if 'file' not in request.files:
        return error('请选择要上传的文件')

    file = request.files['file']
    if file.filename == '':
        return error('请选择要上传的文件')

    if not allowed_file(file.filename):
        return error('不支持的文件格式，请上传xlsx/xls/csv格式')

    relative_path, original_name = save_file(file, 'files')

    return success({
        'url': relative_path,
        'name': original_name,
    }, '上传成功')
