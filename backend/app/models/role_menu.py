# -*- coding: utf-8 -*-
"""
角色-菜单关联模型
维护角色与菜单的多对多关系，实现基于角色的菜单权限控制
"""

from app import db


class RoleMenu(db.Model):
    """角色菜单关联表"""
    __tablename__ = 'sys_role_menu'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键ID')
    role_id = db.Column(db.Integer, db.ForeignKey('sys_role.id'), nullable=False, comment='角色ID')
    menu_id = db.Column(db.Integer, db.ForeignKey('sys_menu.id'), nullable=False, comment='菜单ID')

    # 联合唯一约束，防止重复分配
    __table_args__ = (
        db.UniqueConstraint('role_id', 'menu_id', name='uk_role_menu'),
    )

    def to_dict(self):
        """将关联对象转换为字典"""
        return {
            'id': self.id,
            'roleId': self.role_id,
            'menuId': self.menu_id,
        }
