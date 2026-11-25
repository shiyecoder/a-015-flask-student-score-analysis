# -*- coding: utf-8 -*-
"""
角色模型
定义系统角色，用于权限控制和菜单分配
"""

from app import db
from datetime import datetime


class Role(db.Model):
    """角色表模型"""
    __tablename__ = 'sys_role'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='角色ID')
    name = db.Column(db.String(50), unique=True, nullable=False, comment='角色名称')
    code = db.Column(db.String(50), unique=True, nullable=False, comment='角色编码')
    description = db.Column(db.String(200), default='', comment='角色描述')
    status = db.Column(db.SmallInteger, default=1, comment='状态: 0-禁用 1-启用')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    def to_dict(self):
        """将角色对象转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else '',
        }
