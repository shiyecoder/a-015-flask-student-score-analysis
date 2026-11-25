# -*- coding: utf-8 -*-
"""
学生管理路由模块
提供学生信息的增删改查、搜索和数据导入接口
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app import db
from app.models.student import Student
from app.utils.response import success, error, page_response
from app.utils.file_util import save_file, allowed_image

student_bp = Blueprint('student', __name__)


@student_bp.route('/list', methods=['GET'])
@jwt_required()
def get_student_list():
    """
    分页查询学生列表
    支持按学号、姓名、班级、专业筛选
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    student_no = request.args.get('studentNo', '').strip()
    name = request.args.get('name', '').strip()
    class_name = request.args.get('className', '').strip()
    major = request.args.get('major', '').strip()

    query = Student.query
    if student_no:
        query = query.filter(Student.student_no.like(f'%{student_no}%'))
    if name:
        query = query.filter(Student.name.like(f'%{name}%'))
    if class_name:
        query = query.filter(Student.class_name == class_name)
    if major:
        query = query.filter(Student.major == major)

    query = query.order_by(Student.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)

    items = [item.to_dict() for item in pagination.items]
    return page_response(items, pagination.total, page, page_size)


@student_bp.route('/add', methods=['POST'])
@jwt_required()
def add_student():
    """新增学生"""
    data = request.get_json()
    student_no = data.get('studentNo', '').strip()
    name = data.get('name', '').strip()

    if not student_no or not name:
        return error('学号和姓名不能为空')

    if Student.query.filter_by(student_no=student_no).first():
        return error('学号已存在')

    student = Student(
        student_no=student_no,
        name=name,
        class_name=data.get('className', ''),
        major=data.get('major', ''),
        gender=data.get('gender', 0),
        phone=data.get('phone', ''),
        email=data.get('email', ''),
        status=data.get('status', 1),
    )
    db.session.add(student)
    db.session.commit()

    return success(message='添加成功')


@student_bp.route('/update', methods=['PUT'])
@jwt_required()
def update_student():
    """修改学生信息"""
    data = request.get_json()
    sid = data.get('id')
    if not sid:
        return error('学生ID不能为空')

    student = Student.query.get(sid)
    if not student:
        return error('学生不存在')

    student.name = data.get('name', student.name)
    student.class_name = data.get('className', student.class_name)
    student.major = data.get('major', student.major)
    student.gender = data.get('gender', student.gender)
    student.phone = data.get('phone', student.phone)
    student.email = data.get('email', student.email)
    student.status = data.get('status', student.status)

    db.session.commit()
    return success(message='修改成功')


@student_bp.route('/delete/<int:student_id>', methods=['DELETE'])
@jwt_required()
def delete_student(student_id):
    """删除学生及其关联的成绩数据"""
    student = Student.query.get(student_id)
    if not student:
        return error('学生不存在')

    # 级联删除该学生的所有成绩
    from app.models.score import Score
    Score.query.filter_by(student_id=student_id).delete()

    db.session.delete(student)
    db.session.commit()
    return success(message='删除成功')


@student_bp.route('/detail/<int:student_id>', methods=['GET'])
@jwt_required()
def get_student_detail(student_id):
    """获取学生详情"""
    student = Student.query.get(student_id)
    if not student:
        return error('学生不存在')
    return success(student.to_dict())


@student_bp.route('/avatar/<int:student_id>', methods=['POST'])
@jwt_required()
def upload_student_avatar(student_id):
    """上传学生照片"""
    student = Student.query.get(student_id)
    if not student:
        return error('学生不存在')

    if 'file' not in request.files:
        return error('请选择要上传的图片')

    file = request.files['file']
    if not allowed_image(file.filename):
        return error('不支持的图片格式')

    relative_path, _ = save_file(file, 'student')
    student.avatar = relative_path
    db.session.commit()

    return success({'avatar': relative_path}, '上传成功')


@student_bp.route('/classes', methods=['GET'])
@jwt_required()
def get_classes():
    """获取所有班级列表（去重）"""
    classes = db.session.query(Student.class_name).distinct().all()
    return success([c[0] for c in classes if c[0]])


@student_bp.route('/majors', methods=['GET'])
@jwt_required()
def get_majors():
    """获取所有专业列表（去重）"""
    majors = db.session.query(Student.major).distinct().all()
    return success([m[0] for m in majors if m[0]])
