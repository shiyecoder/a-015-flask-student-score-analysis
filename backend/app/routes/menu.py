# -*- coding: utf-8 -*-
"""
菜单管理路由模块
提供菜单的增删改查和树形结构查询接口
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.menu import Menu
from app.utils.response import success, error

menu_bp = Blueprint('menu', __name__)


@menu_bp.route('/list', methods=['GET'])
@jwt_required()
def get_menu_list():
    """
    获取所有菜单列表（树形结构）
    用于菜单管理页面展示完整的菜单结构
    """
    menus = Menu.query.order_by(Menu.sort_order).all()
    menu_list = [m.to_dict() for m in menus]
    tree = build_tree(menu_list, 0)
    return success(tree)


@menu_bp.route('/all', methods=['GET'])
@jwt_required()
def get_all_menus():
    """
    获取所有菜单（平铺列表）
    用于角色分配菜单时选择使用
    隐藏菜单管理选项本身
    """
    menus = Menu.query.order_by(Menu.sort_order).all()
    menu_list = [m.to_dict() for m in menus]

    # 过滤掉菜单管理相关选项（visible=0的不过滤，交给前端处理）
    tree = build_tree(menu_list, 0)
    return success(tree)


@menu_bp.route('/add', methods=['POST'])
@jwt_required()
def add_menu():
    """新增菜单"""
    data = request.get_json()
    name = data.get('name', '').strip()

    if not name:
        return error('菜单名称不能为空')

    menu = Menu(
        name=name,
        path=data.get('path', ''),
        component=data.get('component', ''),
        icon=data.get('icon', ''),
        parent_id=data.get('parentId', 0),
        sort_order=data.get('sortOrder', 0),
        menu_type=data.get('menuType', 2),
        visible=data.get('visible', 1),
        status=data.get('status', 1),
    )
    db.session.add(menu)
    db.session.commit()

    return success(message='添加成功')


@menu_bp.route('/update', methods=['PUT'])
@jwt_required()
def update_menu():
    """修改菜单"""
    data = request.get_json()
    menu_id = data.get('id')
    if not menu_id:
        return error('菜单ID不能为空')

    menu = Menu.query.get(menu_id)
    if not menu:
        return error('菜单不存在')

    menu.name = data.get('name', menu.name)
    menu.path = data.get('path', menu.path)
    menu.component = data.get('component', menu.component)
    menu.icon = data.get('icon', menu.icon)
    menu.parent_id = data.get('parentId', menu.parent_id)
    menu.sort_order = data.get('sortOrder', menu.sort_order)
    menu.menu_type = data.get('menuType', menu.menu_type)
    menu.visible = data.get('visible', menu.visible)
    menu.status = data.get('status', menu.status)

    db.session.commit()
    return success(message='修改成功')


@menu_bp.route('/delete/<int:menu_id>', methods=['DELETE'])
@jwt_required()
def delete_menu(menu_id):
    """
    删除菜单
    如果该菜单下有子菜单，则不允许删除
    """
    menu = Menu.query.get(menu_id)
    if not menu:
        return error('菜单不存在')

    # 检查是否有子菜单
    children = Menu.query.filter_by(parent_id=menu_id).first()
    if children:
        return error('该菜单下有子菜单，请先删除子菜单')

    db.session.delete(menu)
    db.session.commit()
    return success(message='删除成功')


def build_tree(menus, parent_id):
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
            children = build_tree(menus, menu['id'])
            if children:
                menu['children'] = children
            tree.append(menu)
    return tree
