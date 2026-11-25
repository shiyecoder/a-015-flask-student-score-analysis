# -*- coding: utf-8 -*-
"""
用户模型
存储系统用户信息，包括登录凭证、个人资料、角色关联等
"""

from app import db
from datetime import datetime


class User(db.Model):
    """用户表模型"""
    __tablename__ = 'sys_user'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='用户ID')
    username = db.Column(db.String(50), unique=True, nullable=False, comment='用户名')
    password = db.Column(db.String(255), nullable=False, comment='密码(加密存储)')
    nickname = db.Column(db.String(50), default='', comment='昵称')
    email = db.Column(db.String(100), default='', comment='邮箱')
    phone = db.Column(db.String(20), default='', comment='手机号')
    avatar = db.Column(db.String(255), default='', comment='头像路径')
    gender = db.Column(db.SmallInteger, default=0, comment='性别: 0-未知 1-男 2-女')
    status = db.Column(db.SmallInteger, default=1, comment='状态: 0-禁用 1-启用')
    role_id = db.Column(db.Integer, db.ForeignKey('sys_role.id'), comment='角色ID')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联角色
    role = db.relationship('Role', backref=db.backref('users', lazy='dynamic'))

    def to_dict(self):
        """将用户对象转换为字典（排除密码）"""
        return {
            'id': self.id,
            'username': self.username,
            'nickname': self.nickname,
            'email': self.email,
            'phone': self.phone,
            'avatar': self.avatar,
            'gender': self.gender,
            'status': self.status,
            'roleId': self.role_id,
            'roleName': self.role.name if self.role else '',
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else '',
        }
