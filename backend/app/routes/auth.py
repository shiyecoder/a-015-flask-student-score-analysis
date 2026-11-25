# -*- coding: utf-8 -*-
"""
认证路由模块
处理用户登录、注册、Token验证等认证相关接口
"""

from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models.user import User
from app.models.role import Role
from app.models.menu import Menu
from app.models.role_menu import RoleMenu
from app.utils.response import success, error

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录接口
    接收用户名和密码，验证通过后返回JWT令牌和用户信息
    """
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return error('用户名和密码不能为空')

    # 查询用户
    user = User.query.filter_by(username=username).first()
    if not user:
        return error('用户名或密码错误')

    # 验证密码
    if not check_password_hash(user.password, password):
        return error('用户名或密码错误')

    # 检查用户状态
    if user.status != 1:
        return error('账户已被禁用，请联系管理员')

    # 生成JWT令牌
    token = create_access_token(identity=str(user.id))

    return success({
        'token': token,
        'userInfo': user.to_dict()
    }, '登录成功')


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    用户注册接口
    创建新用户账户，默认分配教师角色
    """
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    nickname = data.get('nickname', '').strip()

    if not username or not password:
        return error('用户名和密码不能为空')

    if len(username) < 3 or len(username) > 20:
        return error('用户名长度必须在3-20个字符之间')

    if len(password) < 6:
        return error('密码长度不能少于6个字符')

    # 检查用户名是否已存在
    if User.query.filter_by(username=username).first():
        return error('用户名已存在')

    # 获取默认角色（教师）
    default_role = Role.query.filter_by(code='teacher').first()

    # 创建新用户
    new_user = User(
        username=username,
        password=generate_password_hash(password),
        nickname=nickname or username,
        role_id=default_role.id if default_role else 2,
    )

    db.session.add(new_user)
    db.session.commit()

    return success(message='注册成功')


@auth_bp.route('/info', methods=['GET'])
@jwt_required()
def get_user_info():
    """
    获取当前登录用户信息
    通过JWT令牌中的用户ID查询完整的用户资料
    """
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user:
        return error('用户不存在', 401)

    return success(user.to_dict())


@auth_bp.route('/menus', methods=['GET'])
@jwt_required()
def get_user_menus():
    """
    获取当前用户的菜单列表
    根据用户角色查询已分配的菜单，构建树形结构返回
    仅返回visible=1的菜单（隐藏菜单管理和分配菜单中的菜单管理选项）
    """
    user_id = get_jwt_identity()
    user = User.query.get(int(user_id))
    if not user or not user.role_id:
        return success([])

    # 查询该角色拥有的菜单ID列表
    role_menus = RoleMenu.query.filter_by(role_id=user.role_id).all()
    menu_ids = [rm.menu_id for rm in role_menus]

    if not menu_ids:
        return success([])

    # 查询菜单详情，只返回可见菜单
    menus = Menu.query.filter(
        Menu.id.in_(menu_ids),
        Menu.status == 1,
        Menu.visible == 1
    ).order_by(Menu.sort_order).all()

    # 构建菜单树
    menu_list = [m.to_dict() for m in menus]
    tree = build_menu_tree(menu_list, 0)

    return success(tree)


def build_menu_tree(menus, parent_id):
    """
    递归构建菜单树形结构
    Args:
        menus: 菜单字典列表
        parent_id: 父菜单ID
    Returns:
        list: 树形结构的菜单列表
    """
    tree = []
    for menu in menus:
        if menu['parentId'] == parent_id:
            children = build_menu_tree(menus, menu['id'])
            if children:
                menu['children'] = children
            tree.append(menu)
    return tree
