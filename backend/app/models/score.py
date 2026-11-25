# -*- coding: utf-8 -*-
"""
成绩模型
存储学生各学期各课程的成绩数据
"""

from app import db
from datetime import datetime


class Score(db.Model):
    """成绩表模型"""
    __tablename__ = 'score'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True, comment='主键ID')
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False, comment='学生ID')
    student_no = db.Column(db.String(20), nullable=False, comment='学号')
    name = db.Column(db.String(50), nullable=False, comment='姓名')
    class_name = db.Column(db.String(50), nullable=False, comment='班级')
    major = db.Column(db.String(100), nullable=False, comment='专业')
    semester = db.Column(db.String(20), nullable=False, comment='学期')
    course = db.Column(db.String(100), nullable=False, comment='课程名称')
    score = db.Column(db.Float, nullable=False, comment='成绩分数')
    create_time = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    def to_dict(self):
        """将成绩对象转换为字典"""
        return {
            'id': self.id,
            'studentId': self.student_id,
            'studentNo': self.student_no,
            'name': self.name,
            'className': self.class_name,
            'major': self.major,
            'semester': self.semester,
            'course': self.course,
            'score': self.score,
            'createTime': self.create_time.strftime('%Y-%m-%d %H:%M:%S') if self.create_time else '',
        }
