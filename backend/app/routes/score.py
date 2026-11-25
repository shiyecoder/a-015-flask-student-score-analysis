# -*- coding: utf-8 -*-
"""
成绩管理路由模块
提供成绩的增删改查、Excel导入和成绩数据查询接口
"""

import os
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
import pandas as pd
from app import db
from app.models.student import Student
from app.models.score import Score
from app.utils.response import success, error, page_response
from app.utils.file_util import save_file, allowed_file

score_bp = Blueprint('score', __name__)


@score_bp.route('/list', methods=['GET'])
@jwt_required()
def get_score_list():
    """
    分页查询成绩列表
    支持按学号、姓名、班级、专业、学期、课程筛选
    """
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)
    student_no = request.args.get('studentNo', '').strip()
    name = request.args.get('name', '').strip()
    class_name = request.args.get('className', '').strip()
    major = request.args.get('major', '').strip()
    semester = request.args.get('semester', '').strip()
    course = request.args.get('course', '').strip()

    query = Score.query
    if student_no:
        query = query.filter(Score.student_no.like(f'%{student_no}%'))
    if name:
        query = query.filter(Score.name.like(f'%{name}%'))
    if class_name:
        query = query.filter(Score.class_name == class_name)
    if major:
        query = query.filter(Score.major == major)
    if semester:
        query = query.filter(Score.semester == semester)
    if course:
        query = query.filter(Score.course == course)

    query = query.order_by(Score.create_time.desc())
    pagination = query.paginate(page=page, per_page=page_size, error_out=False)

    items = [item.to_dict() for item in pagination.items]
    return page_response(items, pagination.total, page, page_size)


@score_bp.route('/add', methods=['POST'])
@jwt_required()
def add_score():
    """新增单条成绩记录"""
    data = request.get_json()
    student_no = data.get('studentNo', '').strip()
    semester = data.get('semester', '').strip()
    course = data.get('course', '').strip()

    if not student_no or not semester or not course:
        return error('学号、学期和课程不能为空')

    # 查找学生
    student = Student.query.filter_by(student_no=student_no).first()
    if not student:
        return error('学号不存在，请先添加该学生')

    # 检查是否重复
    existing = Score.query.filter_by(
        student_no=student_no, semester=semester, course=course
    ).first()
    if existing:
        return error('该学生在该学期的该课程成绩已存在')

    score = Score(
        student_id=student.id,
        student_no=student_no,
        name=student.name,
        class_name=student.class_name,
        major=student.major,
        semester=semester,
        course=course,
        score=data.get('score', 0),
    )
    db.session.add(score)
    db.session.commit()

    return success(message='添加成功')


@score_bp.route('/update', methods=['PUT'])
@jwt_required()
def update_score():
    """修改成绩"""
    data = request.get_json()
    score_id = data.get('id')
    if not score_id:
        return error('成绩ID不能为空')

    score = Score.query.get(score_id)
    if not score:
        return error('成绩记录不存在')

    score.score = data.get('score', score.score)
    score.semester = data.get('semester', score.semester)
    score.course = data.get('course', score.course)

    db.session.commit()
    return success(message='修改成功')


@score_bp.route('/delete/<int:score_id>', methods=['DELETE'])
@jwt_required()
def delete_score(score_id):
    """删除成绩记录"""
    score = Score.query.get(score_id)
    if not score:
        return error('成绩记录不存在')

    db.session.delete(score)
    db.session.commit()
    return success(message='删除成功')


@score_bp.route('/template', methods=['GET'])
@jwt_required()
def download_template():
    """下载成绩导入模板Excel文件，包含长格式和宽格式两个Sheet"""
    import io
    from flask import send_file

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        long_data = pd.DataFrame({
            '学号': ['202301101', '202301101', '202301102'],
            '学期': ['2024-2025-1', '2024-2025-1', '2024-2025-1'],
            '课程': ['高等数学', 'Python程序设计', '高等数学'],
            '成绩': [85.5, 92.0, 78.0],
        })
        long_data.to_excel(writer, index=False, sheet_name='长格式模板')

        wide_data = pd.DataFrame({
            '学号': ['202301101', '202301102'],
            '姓名': ['王浩然', '李子轩'],
            '班级': ['计科2301班', '计科2301班'],
            '专业': ['计算机科学与技术', '计算机科学与技术'],
            '学期': ['2024-2025-1', '2024-2025-1'],
            '高等数学': [85.5, 78.0],
            'Python程序设计': [92.0, 88.5],
            '数据结构': [76.0, 81.0],
        })
        wide_data.to_excel(writer, index=False, sheet_name='宽格式模板')

    output.seek(0)
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name='成绩导入模板.xlsx',
    )


@score_bp.route('/import', methods=['POST'])
@jwt_required()
def import_scores():
    """
    从Excel文件批量导入成绩数据
    支持标准格式的成绩表导入
    """
    if 'file' not in request.files:
        return error('请选择要上传的文件')

    file = request.files['file']
    if not allowed_file(file.filename):
        return error('请上传xlsx/xls/csv格式文件')

    # 保存文件
    relative_path, original_name = save_file(file, 'import')
    # 获取实际保存路径
    from flask import current_app
    base_path = current_app.config['UPLOAD_FOLDER']
    file_path = os.path.join(base_path, 'import', os.path.basename(relative_path))

    try:
        # 读取Excel文件
        if file_path.endswith('.csv'):
            df = pd.read_csv(file_path)
        else:
            df = pd.read_excel(file_path)

        imported_count = 0
        error_list = []

        for idx, row in df.iterrows():
            try:
                student_no = str(row.get('学号', '')).strip()
                if not student_no:
                    continue

                # 查找或判断学生是否存在
                student = Student.query.filter_by(student_no=student_no).first()
                if not student:
                    error_list.append(f"第{idx + 2}行: 学号{student_no}不存在")
                    continue

                # 获取学期（优先从数据中获取，否则从请求参数获取）
                semester = str(row.get('学期', request.form.get('semester', ''))).strip()
                if not semester:
                    error_list.append(f"第{idx + 2}行: 缺少学期信息")
                    continue

                # 获取课程名和成绩 - 支持长格式（每行一门课）
                course = str(row.get('课程', '')).strip()
                score_val = row.get('成绩', None)

                if course and score_val is not None:
                    # 长格式：每行包含课程和成绩列
                    existing = Score.query.filter_by(
                        student_no=student_no, semester=semester, course=course
                    ).first()
                    if not existing:
                        score_obj = Score(
                            student_id=student.id,
                            student_no=student_no,
                            name=student.name,
                            class_name=student.class_name,
                            major=student.major,
                            semester=semester,
                            course=course,
                            score=float(score_val),
                        )
                        db.session.add(score_obj)
                        imported_count += 1
                else:
                    # 宽格式：每列对应一门课的成绩
                    skip_cols = {'学号', '姓名', '班级', '专业', '学期'}
                    for col in df.columns:
                        if col not in skip_cols:
                            val = row.get(col)
                            if pd.notna(val):
                                try:
                                    score_val = float(val)
                                except (ValueError, TypeError):
                                    continue

                                existing = Score.query.filter_by(
                                    student_no=student_no, semester=semester, course=col
                                ).first()
                                if not existing:
                                    score_obj = Score(
                                        student_id=student.id,
                                        student_no=student_no,
                                        name=student.name,
                                        class_name=student.class_name,
                                        major=student.major,
                                        semester=semester,
                                        course=col,
                                        score=score_val,
                                    )
                                    db.session.add(score_obj)
                                    imported_count += 1

            except Exception as e:
                error_list.append(f"第{idx + 2}行处理失败: {str(e)}")

        db.session.commit()

        return success({
            'importedCount': imported_count,
            'errorCount': len(error_list),
            'errors': error_list[:10],  # 最多返回前10条错误
        }, f'导入完成，成功{imported_count}条')

    except Exception as e:
        return error(f'文件解析失败: {str(e)}')


@score_bp.route('/semesters', methods=['GET'])
@jwt_required()
def get_semesters():
    """获取所有学期列表（去重）"""
    semesters = db.session.query(Score.semester).distinct().order_by(Score.semester).all()
    return success([s[0] for s in semesters if s[0]])


@score_bp.route('/courses', methods=['GET'])
@jwt_required()
def get_courses():
    """获取所有课程列表（去重），可按专业筛选"""
    major = request.args.get('major', '').strip()
    query = db.session.query(Score.course).distinct()
    if major:
        query = query.filter(Score.major == major)
    courses = query.order_by(Score.course).all()
    return success([c[0] for c in courses if c[0]])
