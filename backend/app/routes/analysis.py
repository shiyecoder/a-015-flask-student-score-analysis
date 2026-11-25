# -*- coding: utf-8 -*-
"""
统计分析路由模块
提供多维度成绩统计、排名、趋势分析、学科优劣势分析等接口
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func, case
from app import db
from app.models.score import Score
from app.models.student import Student
from app.utils.response import success, error

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/class-stats', methods=['GET'])
@jwt_required()
def class_statistics():
    """
    按班级统计成绩
    计算各班级各课程的平均分、及格率、优秀率
    """
    semester = request.args.get('semester', '').strip()
    class_name = request.args.get('className', '').strip()
    course = request.args.get('course', '').strip()

    query = db.session.query(
        Score.class_name,
        Score.course,
        func.avg(Score.score).label('avg_score'),
        func.count(Score.id).label('total_count'),
        func.sum(case((Score.score >= 60, 1), else_=0)).label('pass_count'),
        func.sum(case((Score.score >= 90, 1), else_=0)).label('excellent_count'),
        func.max(Score.score).label('max_score'),
        func.min(Score.score).label('min_score'),
    ).group_by(Score.class_name, Score.course)

    if semester:
        query = query.filter(Score.semester == semester)
    if class_name:
        query = query.filter(Score.class_name == class_name)
    if course:
        query = query.filter(Score.course == course)

    results = query.all()

    data = []
    for r in results:
        total = r.total_count or 1
        data.append({
            'className': r.class_name,
            'course': r.course,
            'avgScore': round(r.avg_score, 2) if r.avg_score else 0,
            'totalCount': r.total_count,
            'passRate': round((r.pass_count / total) * 100, 2),
            'excellentRate': round((r.excellent_count / total) * 100, 2),
            'maxScore': r.max_score,
            'minScore': r.min_score,
        })

    return success(data)


@analysis_bp.route('/course-stats', methods=['GET'])
@jwt_required()
def course_statistics():
    """
    按课程统计成绩
    计算各课程在各学期的平均分、及格率、优秀率
    """
    semester = request.args.get('semester', '').strip()
    course = request.args.get('course', '').strip()

    query = db.session.query(
        Score.course,
        Score.semester,
        func.avg(Score.score).label('avg_score'),
        func.count(Score.id).label('total_count'),
        func.sum(case((Score.score >= 60, 1), else_=0)).label('pass_count'),
        func.sum(case((Score.score >= 90, 1), else_=0)).label('excellent_count'),
    ).group_by(Score.course, Score.semester)

    if semester:
        query = query.filter(Score.semester == semester)
    if course:
        query = query.filter(Score.course == course)

    results = query.all()

    data = []
    for r in results:
        total = r.total_count or 1
        data.append({
            'course': r.course,
            'semester': r.semester,
            'avgScore': round(r.avg_score, 2) if r.avg_score else 0,
            'totalCount': r.total_count,
            'passRate': round((r.pass_count / total) * 100, 2),
            'excellentRate': round((r.excellent_count / total) * 100, 2),
        })

    return success(data)


@analysis_bp.route('/score-segments', methods=['GET'])
@jwt_required()
def score_segments():
    """
    分数段统计
    按课程统计各分数段（0-59、60-69、70-79、80-89、90-100）的人数分布
    """
    semester = request.args.get('semester', '').strip()
    course = request.args.get('course', '').strip()
    class_name = request.args.get('className', '').strip()

    query = Score.query
    if semester:
        query = query.filter(Score.semester == semester)
    if course:
        query = query.filter(Score.course == course)
    if class_name:
        query = query.filter(Score.class_name == class_name)

    scores = query.all()

    # 按课程分组统计
    course_segments = {}
    for s in scores:
        if s.course not in course_segments:
            course_segments[s.course] = {
                '0-59': 0, '60-69': 0, '70-79': 0, '80-89': 0, '90-100': 0
            }
        sc = s.score
        if sc < 60:
            course_segments[s.course]['0-59'] += 1
        elif sc < 70:
            course_segments[s.course]['60-69'] += 1
        elif sc < 80:
            course_segments[s.course]['70-79'] += 1
        elif sc < 90:
            course_segments[s.course]['80-89'] += 1
        else:
            course_segments[s.course]['90-100'] += 1

    data = []
    for course_name, segments in course_segments.items():
        data.append({
            'course': course_name,
            'segments': segments,
        })

    return success(data)


@analysis_bp.route('/ranking', methods=['GET'])
@jwt_required()
def score_ranking():
    """
    成绩排名
    支持按单科或总分排名，支持分页
    """
    semester = request.args.get('semester', '').strip()
    course = request.args.get('course', '').strip()
    class_name = request.args.get('className', '').strip()
    rank_type = request.args.get('rankType', 'total')  # total-总分, course-单科
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)

    if rank_type == 'course' and course:
        # 单科排名
        query = db.session.query(
            Score.student_no,
            Score.name,
            Score.class_name,
            Score.major,
            Score.score,
        ).filter(Score.course == course)

        if semester:
            query = query.filter(Score.semester == semester)
        if class_name:
            query = query.filter(Score.class_name == class_name)

        query = query.order_by(Score.score.desc())
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()

        data = []
        for idx, item in enumerate(items):
            data.append({
                'rank': (page - 1) * page_size + idx + 1,
                'studentNo': item.student_no,
                'name': item.name,
                'className': item.class_name,
                'major': item.major,
                'score': item.score,
            })
    else:
        # 总分排名
        query = db.session.query(
            Score.student_no,
            Score.name,
            Score.class_name,
            Score.major,
            func.sum(Score.score).label('total_score'),
            func.avg(Score.score).label('avg_score'),
        ).group_by(Score.student_no, Score.name, Score.class_name, Score.major)

        if semester:
            query = query.filter(Score.semester == semester)
        if class_name:
            query = query.filter(Score.class_name == class_name)

        query = query.order_by(func.sum(Score.score).desc())
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()

        data = []
        for idx, item in enumerate(items):
            data.append({
                'rank': (page - 1) * page_size + idx + 1,
                'studentNo': item.student_no,
                'name': item.name,
                'className': item.class_name,
                'major': item.major,
                'totalScore': round(item.total_score, 2),
                'avgScore': round(item.avg_score, 2),
            })

    return success({
        'list': data,
        'total': total,
        'page': page,
        'pageSize': page_size,
    })


@analysis_bp.route('/student-trend/<student_no>', methods=['GET'])
@jwt_required()
def student_trend(student_no):
    """
    个人成绩趋势分析
    查询指定学生各学期各课程的成绩变化趋势
    """
    scores = Score.query.filter_by(student_no=student_no).order_by(Score.semester).all()
    if not scores:
        return error('未找到该学生的成绩数据')

    # 按学期和课程组织数据
    semester_set = sorted(set(s.semester for s in scores))
    course_set = sorted(set(s.course for s in scores))

    trend_data = {}
    for s in scores:
        if s.course not in trend_data:
            trend_data[s.course] = {}
        trend_data[s.course][s.semester] = s.score

    # 组织为前端友好的格式
    series = []
    for course in course_set:
        values = [trend_data.get(course, {}).get(sem, None) for sem in semester_set]
        series.append({
            'name': course,
            'data': values,
        })

    student = Student.query.filter_by(student_no=student_no).first()

    return success({
        'studentInfo': student.to_dict() if student else {},
        'semesters': semester_set,
        'series': series,
    })


@analysis_bp.route('/student-radar/<student_no>', methods=['GET'])
@jwt_required()
def student_radar(student_no):
    """
    学科优劣势分析（雷达图数据）
    计算学生各学科的平均分并与班级平均分对比
    """
    semester = request.args.get('semester', '').strip()

    # 查询学生各科成绩
    query = Score.query.filter_by(student_no=student_no)
    if semester:
        query = query.filter(Score.semester == semester)

    scores = query.all()
    if not scores:
        return error('未找到该学生的成绩数据')

    student = Student.query.filter_by(student_no=student_no).first()
    class_name = student.class_name if student else ''

    # 计算学生各科平均分
    student_avg = {}
    for s in scores:
        if s.course not in student_avg:
            student_avg[s.course] = []
        student_avg[s.course].append(s.score)

    # 计算班级各科平均分
    class_query = db.session.query(
        Score.course,
        func.avg(Score.score).label('avg_score'),
    ).filter(Score.class_name == class_name)

    if semester:
        class_query = class_query.filter(Score.semester == semester)

    class_results = class_query.group_by(Score.course).all()
    class_avg = {r.course: round(r.avg_score, 2) for r in class_results}

    # 构建雷达图数据
    indicators = []
    student_values = []
    class_values = []

    for course, scores_list in student_avg.items():
        indicators.append(course)
        student_values.append(round(sum(scores_list) / len(scores_list), 2))
        class_values.append(class_avg.get(course, 0))

    return success({
        'studentInfo': student.to_dict() if student else {},
        'indicators': indicators,
        'studentValues': student_values,
        'classValues': class_values,
    })
