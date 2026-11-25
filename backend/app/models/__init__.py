# -*- coding: utf-8 -*-
"""
数据模型包初始化
导出所有模型类供其他模块使用
"""

from app.models.user import User
from app.models.role import Role
from app.models.menu import Menu
from app.models.role_menu import RoleMenu
from app.models.student import Student
from app.models.score import Score

__all__ = ['User', 'Role', 'Menu', 'RoleMenu', 'Student', 'Score']
