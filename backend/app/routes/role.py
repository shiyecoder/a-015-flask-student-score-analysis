# -*- coding: utf-8 -*-
"""
角色管理路由模块
提供角色的增删改查和菜单权限分配接口
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.role import Role
from app.models.role_menu import RoleMenu
from app.utils.response import success, error, page_response

role_bp = Blueprint('role', __name__)


@role_bp.route('/list', methods=['GET'])
@jwt_required()
def get_role_list():
    """
    分页查询角色列表
    支持按角色名称筛选
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    name = request.args.get('name', '').strip()

    query = Role.query
    if name:
        query = query.filter(Role.name.like(f'%{name}%'))

    query = query.order_by(Role.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)

    items = [item.to_dict() for item in pagination.items]
    return page_response(items, pagination.total, page, page_size)


@role_bp.route('/all', methods=['GET'])
@jwt_required()
def get_all_roles():
    """获取全部角色（用于下拉选择）"""
    roles = Role.query.filter_by(status=1).order_by(Role.create_time).all()
    return success([r.to_dict() for r in roles])


@role_bp.route('/add', methods=['POST'])
@jwt_required()
def add_role():
    """新增角色"""
    data = request.get_json()
    name = data.get('name', '').strip()
    code = data.get('code', '').strip()

    if not name or not code:
        return error('角色名称和编码不能为空')

    if Role.query.filter_by(code=code).first():
        return error('角色编码已存在')

    role = Role(
        name=name,
        code=code,
        description=data.get('description', ''),
        status=data.get('status', 1),
    )
    db.session.add(role)
    db.session.commit()

    return success(message='添加成功')


@role_bp.route('/update', methods=['PUT'])
@jwt_required()
def update_role():
    """修改角色"""
    data = request.get_json()
    role_id = data.get('id')
    if not role_id:
        return error('角色ID不能为空')

    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')

    role.name = data.get('name', role.name)
    role.description = data.get('description', role.description)
    role.status = data.get('status', role.status)

    db.session.commit()
    return success(message='修改成功')


@role_bp.route('/delete/<int:role_id>', methods=['DELETE'])
@jwt_required()
def delete_role(role_id):
    """删除角色"""
    role = Role.query.get(role_id)
    if not role:
        return error('角色不存在')

    # 不允许删除内置角色
    if role.code in ('admin', 'teacher', 'student'):
        return error('不允许删除内置角色')

    # 删除角色的菜单关联
    RoleMenu.query.filter_by(role_id=role_id).delete()
    db.session.delete(role)
    db.session.commit()

    return success(message='删除成功')


@role_bp.route('/menus/<int:role_id>', methods=['GET'])
@jwt_required()
def get_role_menus(role_id):
    """查询角色已分配的菜单ID列表"""
    role_menus = RoleMenu.query.filter_by(role_id=role_id).all()
    menu_ids = [rm.menu_id for rm in role_menus]
    return success(menu_ids)


@role_bp.route('/menus/assign', methods=['POST'])
@jwt_required()
def assign_menus():
    """
    为角色分配菜单权限
    先清除旧的菜单分配，再批量插入新的分配关系
    """
    data = request.get_json()
    role_id = data.get('roleId')
    menu_ids = data.get('menuIds', [])

    if not role_id:
        return error('角色ID不能为空')

    # 清除旧分配
    RoleMenu.query.filter_by(role_id=role_id).delete()

    # 批量新增
    for menu_id in menu_ids:
        rm = RoleMenu(role_id=role_id, menu_id=menu_id)
        db.session.add(rm)

    db.session.commit()
    return success(message='菜单分配成功')
