# -*- coding: utf-8 -*-
"""
菜单模型
定义系统菜单结构，支持多级菜单和权限控制
"""

from app import db
from datetime import datetime


class Menu(db.Model):
    """菜单表模型"""
    __tablename__ = 'sys_menu'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='菜单ID')
    name = db.Column(db.String(50), nullable=False, comment='菜单名称')
    path = db.Column(db.String(200), default='', comment='路由路径')
    component = db.Column(db.String(200), default='', comment='组件路径')
    icon = db.Column(db.String(100), default='', comment='菜单图标')
    parent_id = db.Column(db.Integer, default=0, comment='父菜单ID，0为顶级菜单')
    sort_order = db.Column(db.Integer, default=0, comment='排序序号')
    menu_type = db.Column(db.SmallInteger, default=1, comment='菜单类型: 1-目录 2-菜单 3-按钮')
    visible = db.Column(db.SmallInteger, default=1, comment='是否可见: 0-隐藏 1-显示')
    status = db.Column(db.SmallInteger, default=1, comment='状态: 0-禁用 1-启用')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    def to_dict(self):
        """将菜单对象转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'path': self.path,
            'component': self.component,
            'icon': self.icon,
            'parentId': self.parent_id,
            'sortOrder': self.sort_order,
            'menuType': self.menu_type,
            'visible': self.visible,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
        }
