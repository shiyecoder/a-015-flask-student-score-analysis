# -*- coding: utf-8 -*-
"""
用户管理路由模块
提供用户的增删改查、个人信息修改、密码修改、头像上传等接口
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models.user import User
from app.models.role import Role
from app.utils.response import success, error, page_response
from app.utils.file_util import save_file, allowed_image

user_bp = Blueprint('user', __name__)


@user_bp.route('/list', methods=['GET'])
@jwt_required()
def get_user_list():
    """
    分页查询用户列表
    支持按用户名、状态筛选
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    username = request.args.get('username', '').strip()
    status = request.args.get('status', '', type=str)

    # 构建查询条件
    query = User.query
    if username:
        query = query.filter(User.username.like(f'%{username}%'))
    if status != '':
        query = query.filter(User.status == int(status))

    # 分页查询
    query = query.order_by(User.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)

    items = [item.to_dict() for item in pagination.items]
    return page_response(items, pagination.total, page, page_size)


@user_bp.route('/add', methods=['POST'])
@jwt_required()
def add_user():
    """新增用户"""
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '123456').strip()

    if not username:
        return error('用户名不能为空')

    if User.query.filter_by(username=username).first():
        return error('用户名已存在')

    user = User(
        username=username,
        password=generate_password_hash(password),
        nickname=data.get('nickname', username),
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        gender=data.get('gender', 0),
        status=data.get('status', 1),
        role_id=data.get('roleId'),
    )
    db.session.add(user)
    db.session.commit()

    return success(message='添加成功')


@user_bp.route('/update', methods=['PUT'])
@jwt_required()
def update_user():
    """修改用户信息"""
    data = request.get_json()
    user_id = data.get('id')
    if not user_id:
        return error('用户ID不能为空')

    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')

    # 更新字段
    user.nickname = data.get('nickname', user.nickname)
    user.email = data.get('email', user.email)
    user.phone = data.get('phone', user.phone)
    user.gender = data.get('gender', user.gender)
    user.status = data.get('status', user.status)
    if data.get('roleId'):
        user.role_id = data.get('roleId')

    db.session.commit()
    return success(message='修改成功')


@user_bp.route('/delete/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """删除用户"""
    user = User.query.get(user_id)
    if not user:
        return error('用户不存在')

    # 不允许删除管理员账户
    if user.username == 'admin':
        return error('不允许删除管理员账户')

    db.session.delete(user)
    db.session.commit()
    return success(message='删除成功')


@user_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """
    修改个人信息
    仅允许修改自己的昵称、邮箱、手机号、性别
    """
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return error('用户不存在')

    data = request.get_json()
    user.nickname = data.get('nickname', user.nickname)
    user.email = data.get('email', user.email)
    user.phone = data.get('phone', user.phone)
    user.gender = data.get('gender', user.gender)

    db.session.commit()
    return success(user.to_dict(), '个人信息修改成功')


@user_bp.route('/password', methods=['PUT'])
@jwt_required()
def change_password():
    """
    修改密码
    需要验证旧密码后才能设置新密码
    """
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return error('用户不存在')

    data = request.get_json()
    old_password = data.get('oldPassword', '')
    new_password = data.get('newPassword', '')

    if not old_password or not new_password:
        return error('旧密码和新密码不能为空')

    if not check_password_hash(user.password, old_password):
        return error('旧密码错误')

    if len(new_password) < 6:
        return error('新密码长度不能少于6个字符')

    user.password = generate_password_hash(new_password)
    db.session.commit()
    return success(message='密码修改成功')


@user_bp.route('/avatar', methods=['POST'])
@jwt_required()
def upload_avatar():
    """
    上传头像
    保存图片到D盘并更新用户头像路径
    """
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return error('用户不存在')

    if 'file' not in request.files:
        return error('请选择要上传的图片')

    file = request.files['file']
    if file.filename == '':
        return error('请选择要上传的图片')

    if not allowed_image(file.filename):
        return error('不支持的图片格式，请上传png/jpg/jpeg/gif/webp格式')

    # 保存图片
    relative_path, _ = save_file(file, 'avatar')
    user.avatar = relative_path
    db.session.commit()

    return success({'avatar': relative_path}, '头像上传成功')
