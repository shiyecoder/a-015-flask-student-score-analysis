# -*- coding: utf-8 -*-
"""
预警模块路由
自动识别成绩大幅下滑和持续低迷的学生
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from app import db
from app.models.score import Score
from app.models.student import Student
from app.utils.response import success, error, page_response

warning_bp = Blueprint('warning', __name__)


@warning_bp.route('/decline', methods=['GET'])
@jwt_required()
def decline_warning():
    """
    成绩大幅下滑预警
    比较相邻两个学期的平均分，下降超过阈值的学生触发预警
    阈值默认10分
    """
    threshold = request.args.get('threshold', 10, type=float)
    class_name = request.args.get('className', '').strip()
    major = request.args.get('major', '').strip()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)

    # 查询所有学期
    semesters = db.session.query(Score.semester).distinct().order_by(Score.semester).all()
    semester_list = [s[0] for s in semesters]

    if len(semester_list) < 2:
        return success({'list': [], 'total': 0, 'page': page, 'pageSize': page_size})

    # 计算每个学生每学期的平均分
    query = db.session.query(
        Score.student_no,
        Score.name,
        Score.class_name,
        Score.major,
        Score.semester,
        func.avg(Score.score).label('avg_score'),
    ).group_by(Score.student_no, Score.name, Score.class_name, Score.major, Score.semester)

    if class_name:
        query = query.filter(Score.class_name == class_name)
    if major:
        query = query.filter(Score.major == major)

    results = query.all()

    # 按学生组织数据
    student_data = {}
    for r in results:
        if r.student_no not in student_data:
            student_data[r.student_no] = {
                'studentNo': r.student_no,
                'name': r.name,
                'className': r.class_name,
                'major': r.major,
                'semesters': {},
            }
        student_data[r.student_no]['semesters'][r.semester] = round(r.avg_score, 2)

    # 检查相邻学期成绩下滑
    warnings = []
    for sno, info in student_data.items():
        for i in range(1, len(semester_list)):
            prev_sem = semester_list[i - 1]
            curr_sem = semester_list[i]
            prev_avg = info['semesters'].get(prev_sem)
            curr_avg = info['semesters'].get(curr_sem)

            if prev_avg is not None and curr_avg is not None:
                decline = prev_avg - curr_avg
                if decline >= threshold:
                    warnings.append({
                        'studentNo': info['studentNo'],
                        'name': info['name'],
                        'className': info['className'],
                        'major': info['major'],
                        'prevSemester': prev_sem,
                        'currSemester': curr_sem,
                        'prevAvg': prev_avg,
                        'currAvg': curr_avg,
                        'decline': round(decline, 2),
                        'warningType': '成绩大幅下滑',
                        'level': '严重' if decline >= 20 else '警告',
                    })

    # 按下滑幅度排序
    warnings.sort(key=lambda x: x['decline'], reverse=True)

    # 分页
    total = len(warnings)
    start = (page - 1) * page_size
    end = start + page_size
    page_warnings = warnings[start:end]

    return success({
        'list': page_warnings,
        'total': total,
        'page': page,
        'pageSize': page_size,
    })


@warning_bp.route('/low', methods=['GET'])
@jwt_required()
def low_performance_warning():
    """
    持续低迷预警
    平均分连续多个学期低于阈值的学生触发预警
    阈值默认60分
    """
    threshold = request.args.get('threshold', 60, type=float)
    class_name = request.args.get('className', '').strip()
    major = request.args.get('major', '').strip()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('pageSize', 10, type=int)

    # 查询所有学期
    semesters = db.session.query(Score.semester).distinct().order_by(Score.semester).all()
    semester_list = [s[0] for s in semesters]

    # 计算每个学生每学期的平均分
    query = db.session.query(
        Score.student_no,
        Score.name,
        Score.class_name,
        Score.major,
        Score.semester,
        func.avg(Score.score).label('avg_score'),
    ).group_by(Score.student_no, Score.name, Score.class_name, Score.major, Score.semester)

    if class_name:
        query = query.filter(Score.class_name == class_name)
    if major:
        query = query.filter(Score.major == major)

    results = query.all()

    # 按学生组织数据
    student_data = {}
    for r in results:
        if r.student_no not in student_data:
            student_data[r.student_no] = {
                'studentNo': r.student_no,
                'name': r.name,
                'className': r.class_name,
                'major': r.major,
                'semesters': {},
            }
        student_data[r.student_no]['semesters'][r.semester] = round(r.avg_score, 2)

    # 找出连续低迷的学生
    warnings = []
    for sno, info in student_data.items():
        low_count = 0
        low_semesters = []
        avg_scores = []

        for sem in semester_list:
            avg = info['semesters'].get(sem)
            if avg is not None and avg < threshold:
                low_count += 1
                low_semesters.append(sem)
                avg_scores.append(avg)

        # 连续2个及以上学期低迷则预警
        if low_count >= 2:
            warnings.append({
                'studentNo': info['studentNo'],
                'name': info['name'],
                'className': info['className'],
                'major': info['major'],
                'lowSemesters': low_semesters,
                'avgScores': avg_scores,
                'lowCount': low_count,
                'overallAvg': round(sum(avg_scores) / len(avg_scores), 2),
                'warningType': '持续低迷',
                'level': '严重' if low_count >= 3 else '警告',
            })

    warnings.sort(key=lambda x: x['lowCount'], reverse=True)

    # 分页
    total = len(warnings)
    start = (page - 1) * page_size
    end = start + page_size
    page_warnings = warnings[start:end]

    return success({
        'list': page_warnings,
        'total': total,
        'page': page,
        'pageSize': page_size,
    })


@warning_bp.route('/summary', methods=['GET'])
@jwt_required()
def warning_summary():
    """预警概况统计：返回各类型预警的数量"""
    # 简化统计
    semesters = db.session.query(Score.semester).distinct().order_by(Score.semester).all()
    semester_list = [s[0] for s in semesters]

    if len(semester_list) < 2:
        return success({'declineCount': 0, 'lowCount': 0})

    # 统计成绩下滑数
    results = db.session.query(
        Score.student_no,
        Score.semester,
        func.avg(Score.score).label('avg_score'),
    ).group_by(Score.student_no, Score.semester).all()

    student_sems = {}
    for r in results:
        if r.student_no not in student_sems:
            student_sems[r.student_no] = {}
        student_sems[r.student_no][r.semester] = float(r.avg_score)

    decline_count = 0
    low_count = 0

    for sno, sems in student_sems.items():
        # 检查下滑
        for i in range(1, len(semester_list)):
            prev = sems.get(semester_list[i - 1])
            curr = sems.get(semester_list[i])
            if prev and curr and (prev - curr) >= 10:
                decline_count += 1
                break

        # 检查低迷
        lows = sum(1 for sem in semester_list if sems.get(sem, 100) < 60)
        if lows >= 2:
            low_count += 1

    return success({
        'declineCount': decline_count,
        'lowCount': low_count,
    })
