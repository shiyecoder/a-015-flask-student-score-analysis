# -*- coding: utf-8 -*-
"""
数据大屏路由模块
提供三个数据大屏的统计数据接口
大屏1: 成绩总览大屏 - 全局维度
大屏2: 班级对比大屏 - 班级维度
大屏3: 预警分析大屏 - 预警维度
"""

from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from sqlalchemy import func, case
from app import db
from app.models.score import Score
from app.models.student import Student
from app.utils.response import success

bigscreen_bp = Blueprint('bigscreen', __name__)


@bigscreen_bp.route('/overview', methods=['GET'])
@jwt_required()
def screen_overview():
    """
    大屏1: 成绩总览大屏
    包含全校核心指标、分数段分布、各科平均分趋势、专业对比等
    """
    # 核心指标
    student_count = Student.query.count()
    score_count = Score.query.count()
    overall_avg = db.session.query(func.avg(Score.score)).scalar() or 0
    pass_total = Score.query.filter(Score.score >= 60).count()
    pass_rate = round((pass_total / max(score_count, 1)) * 100, 2)
    excellent_total = Score.query.filter(Score.score >= 90).count()
    excellent_rate = round((excellent_total / max(score_count, 1)) * 100, 2)

    # 各学期平均分趋势
    semester_trend = db.session.query(
        Score.semester,
        func.avg(Score.score).label('avg'),
        func.count(Score.id).label('count'),
    ).group_by(Score.semester).order_by(Score.semester).all()

    # 各课程平均分
    course_avg = db.session.query(
        Score.course,
        func.avg(Score.score).label('avg'),
    ).group_by(Score.course).all()

    # 各专业平均分
    major_avg = db.session.query(
        Score.major,
        func.avg(Score.score).label('avg'),
    ).group_by(Score.major).all()

    # 全校分数段
    all_scores = Score.query.with_entities(Score.score).all()
    segments = [0, 0, 0, 0, 0]
    for s in all_scores:
        sc = s.score
        if sc < 60: segments[0] += 1
        elif sc < 70: segments[1] += 1
        elif sc < 80: segments[2] += 1
        elif sc < 90: segments[3] += 1
        else: segments[4] += 1

    # TOP10学生
    top_students = db.session.query(
        Score.student_no, Score.name, Score.class_name,
        func.avg(Score.score).label('avg'),
    ).group_by(Score.student_no, Score.name, Score.class_name
    ).order_by(func.avg(Score.score).desc()).limit(10).all()

    return success({
        'indicators': {
            'studentCount': student_count,
            'scoreCount': score_count,
            'overallAvg': round(overall_avg, 2),
            'passRate': pass_rate,
            'excellentRate': excellent_rate,
        },
        'semesterTrend': {
            'semesters': [r.semester for r in semester_trend],
            'avgScores': [round(r.avg, 2) for r in semester_trend],
            'counts': [r.count for r in semester_trend],
        },
        'courseAvg': {
            'courses': [r.course for r in course_avg],
            'values': [round(r.avg, 2) for r in course_avg],
        },
        'majorAvg': {
            'majors': [r.major for r in major_avg],
            'values': [round(r.avg, 2) for r in major_avg],
        },
        'scoreSegments': {
            'labels': ['不及格', '及格', '中等', '良好', '优秀'],
            'values': segments,
        },
        'topStudents': [{
            'studentNo': r.student_no,
            'name': r.name,
            'className': r.class_name,
            'avgScore': round(r.avg, 2),
        } for r in top_students],
    })


@bigscreen_bp.route('/class-compare', methods=['GET'])
@jwt_required()
def screen_class_compare():
    """
    大屏2: 班级对比大屏
    各班级维度的成绩对比和分析
    """
    # 各班级基础统计
    class_stats = db.session.query(
        Score.class_name,
        Score.major,
        func.count(Score.student_no.distinct()).label('student_count'),
        func.avg(Score.score).label('avg_score'),
        func.max(Score.score).label('max_score'),
        func.min(Score.score).label('min_score'),
        func.sum(case((Score.score >= 60, 1), else_=0)).label('pass_count'),
        func.sum(case((Score.score >= 90, 1), else_=0)).label('excellent_count'),
        func.count(Score.id).label('total_count'),
    ).group_by(Score.class_name, Score.major).all()

    # 各班级各学期平均分趋势
    class_semester = db.session.query(
        Score.class_name,
        Score.semester,
        func.avg(Score.score).label('avg'),
    ).group_by(Score.class_name, Score.semester).order_by(Score.semester).all()

    semesters = sorted(set(r.semester for r in class_semester))
    class_trends = {}
    for r in class_semester:
        if r.class_name not in class_trends:
            class_trends[r.class_name] = {}
        class_trends[r.class_name][r.semester] = round(r.avg, 2)

    # 各班级各课程平均分
    class_course = db.session.query(
        Score.class_name,
        Score.course,
        func.avg(Score.score).label('avg'),
    ).group_by(Score.class_name, Score.course).all()

    courses = sorted(set(r.course for r in class_course))
    class_course_data = {}
    for r in class_course:
        if r.class_name not in class_course_data:
            class_course_data[r.class_name] = {}
        class_course_data[r.class_name][r.course] = round(r.avg, 2)

    return success({
        'classStats': [{
            'className': r.class_name,
            'major': r.major,
            'studentCount': r.student_count,
            'avgScore': round(r.avg_score, 2),
            'maxScore': r.max_score,
            'minScore': r.min_score,
            'passRate': round((r.pass_count / max(r.total_count, 1)) * 100, 2),
            'excellentRate': round((r.excellent_count / max(r.total_count, 1)) * 100, 2),
        } for r in class_stats],
        'semesterTrend': {
            'semesters': semesters,
            'series': [{
                'name': cls,
                'data': [class_trends.get(cls, {}).get(sem, 0) for sem in semesters],
            } for cls in class_trends],
        },
        'courseCompare': {
            'courses': courses,
            'series': [{
                'name': cls,
                'data': [class_course_data.get(cls, {}).get(c, 0) for c in courses],
            } for cls in class_course_data],
        },
    })


@bigscreen_bp.route('/warning-screen', methods=['GET'])
@jwt_required()
def screen_warning():
    """
    大屏3: 预警分析大屏
    成绩下滑和持续低迷的预警数据统计
    """
    # 各学期数据
    semesters = db.session.query(Score.semester).distinct().order_by(Score.semester).all()
    semester_list = [s[0] for s in semesters]

    # 每学生每学期平均分
    student_semester = db.session.query(
        Score.student_no,
        Score.name,
        Score.class_name,
        Score.major,
        Score.semester,
        func.avg(Score.score).label('avg_score'),
    ).group_by(Score.student_no, Score.name, Score.class_name, Score.major, Score.semester).all()

    student_data = {}
    for r in student_semester:
        if r.student_no not in student_data:
            student_data[r.student_no] = {
                'name': r.name, 'className': r.class_name, 'major': r.major, 'sems': {}
            }
        student_data[r.student_no]['sems'][r.semester] = round(r.avg_score, 2)

    # 下滑预警统计
    decline_by_class = {}
    decline_by_major = {}
    decline_students = []

    # 低迷预警统计
    low_by_class = {}
    low_by_major = {}
    low_students = []

    for sno, info in student_data.items():
        # 下滑检测
        max_decline = 0
        for i in range(1, len(semester_list)):
            prev = info['sems'].get(semester_list[i - 1])
            curr = info['sems'].get(semester_list[i])
            if prev and curr:
                decline = prev - curr
                max_decline = max(max_decline, decline)

        if max_decline >= 10:
            cls = info['className']
            mjr = info['major']
            decline_by_class[cls] = decline_by_class.get(cls, 0) + 1
            decline_by_major[mjr] = decline_by_major.get(mjr, 0) + 1
            decline_students.append({
                'studentNo': sno,
                'name': info['name'],
                'className': cls,
                'decline': round(max_decline, 2),
            })

        # 低迷检测
        low_count = sum(1 for sem in semester_list if info['sems'].get(sem, 100) < 60)
        if low_count >= 2:
            cls = info['className']
            mjr = info['major']
            low_by_class[cls] = low_by_class.get(cls, 0) + 1
            low_by_major[mjr] = low_by_major.get(mjr, 0) + 1
            avg_all = sum(info['sems'].values()) / max(len(info['sems']), 1)
            low_students.append({
                'studentNo': sno,
                'name': info['name'],
                'className': cls,
                'avgScore': round(avg_all, 2),
            })

    # 各学期不及格人数趋势
    fail_trend = db.session.query(
        Score.semester,
        func.count(Score.student_no.distinct()).label('fail_count'),
    ).filter(Score.score < 60).group_by(Score.semester).order_by(Score.semester).all()

    decline_students.sort(key=lambda x: x['decline'], reverse=True)
    low_students.sort(key=lambda x: x['avgScore'])

    return success({
        'summary': {
            'declineCount': len(decline_students),
            'lowCount': len(low_students),
            'totalStudents': len(student_data),
        },
        'declineByClass': {
            'classes': list(decline_by_class.keys()),
            'values': list(decline_by_class.values()),
        },
        'declineByMajor': {
            'majors': list(decline_by_major.keys()),
            'values': list(decline_by_major.values()),
        },
        'lowByClass': {
            'classes': list(low_by_class.keys()),
            'values': list(low_by_class.values()),
        },
        'lowByMajor': {
            'majors': list(low_by_major.keys()),
            'values': list(low_by_major.values()),
        },
        'failTrend': {
            'semesters': [r.semester for r in fail_trend],
            'values': [r.fail_count for r in fail_trend],
        },
        'topDecline': decline_students[:10],
        'topLow': low_students[:10],
    })
