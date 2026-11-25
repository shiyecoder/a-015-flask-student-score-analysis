# -*- coding: utf-8 -*-
"""
学生模型
存储学生基本信息，包括学号、姓名、班级、专业等
"""

from app import db
from datetime import datetime


class Student(db.Model):
    """学生信息表模型"""
    __tablename__ = 'student'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键ID')
    student_no = db.Column(db.String(20), unique=True, nullable=False, comment='学号')
    name = db.Column(db.String(50), nullable=False, comment='姓名')
    class_name = db.Column(db.String(50), nullable=False, comment='班级')
    major = db.Column(db.String(100), nullable=False, comment='专业')
    avatar = db.Column(db.String(255), default='', comment='学生照片')
    gender = db.Column(db.SmallInteger, default=0, comment='性别: 0-未知 1-男 2-女')
    phone = db.Column(db.String(20), default='', comment='联系电话')
    email = db.Column(db.String(100), default='', comment='邮箱')
    status = db.Column(db.SmallInteger, default=1, comment='状态: 0-休学 1-在读 2-毕业')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关联成绩
    scores = db.relationship('Score', backref='student', lazy='dynamic')

    def to_dict(self):
        """将学生对象转换为字典"""
        return {
            'id': self.id,
            'studentNo': self.student_no,
            'name': self.name,
            'className': self.class_name,
            'major': self.major,
            'avatar': self.avatar,
            'gender': self.gender,
            'phone': self.phone,
            'email': self.email,
            'status': self.status,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
            'updateTime': self.update_time.strftime('%Y-%m-%d %H:%M:%S') if self.update_time else '',
        }
