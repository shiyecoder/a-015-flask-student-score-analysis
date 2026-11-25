# -*- coding: utf-8 -*-
"""
仪表盘路由模块
为首页提供各种统计图表数据，包含5-7个图表的数据接口
"""

from flask import Blueprint
from flask_jwt_extended import jwt_required
from sqlalchemy import func, case
from app import db
from app.models.score import Score
from app.models.student import Student
from app.utils.response import success

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/overview', methods=['GET'])
@jwt_required()
def get_overview():
    """
    首页概览数据
    返回总学生数、总成绩记录数、专业数、班级数等统计卡片数据
    以及7个图表所需的数据
    """
    # 统计卡片数据
    student_count = Student.query.count()
    score_count = Score.query.count()
    major_count = db.session.query(Student.major).distinct().count()
    class_count = db.session.query(Student.class_name).distinct().count()
    course_count = db.session.query(Score.course).distinct().count()
    semester_count = db.session.query(Score.semester).distinct().count()

    # 全校平均分
    overall_avg = db.session.query(func.avg(Score.score)).scalar()
    overall_avg = round(overall_avg, 2) if overall_avg else 0

    # 图表1: 各专业平均分对比（柱状图）
    major_avg = db.session.query(
        Score.major,
        func.avg(Score.score).label('avg_score'),
    ).group_by(Score.major).all()
    chart_major_avg = {
        'categories': [r.major for r in major_avg],
        'values': [round(r.avg_score, 2) for r in major_avg],
    }

    # 图表2: 各学期平均分趋势（折线图）
    semester_avg = db.session.query(
        Score.semester,
        func.avg(Score.score).label('avg_score'),
    ).group_by(Score.semester).order_by(Score.semester).all()
    chart_semester_trend = {
        'categories': [r.semester for r in semester_avg],
        'values': [round(r.avg_score, 2) for r in semester_avg],
    }

    # 图表3: 全校分数段分布（饼图）
    all_scores = Score.query.with_entities(Score.score).all()
    segments = {'不及格(0-59)': 0, '及格(60-69)': 0, '中等(70-79)': 0, '良好(80-89)': 0, '优秀(90-100)': 0}
    for s in all_scores:
        sc = s.score
        if sc < 60:
            segments['不及格(0-59)'] += 1
        elif sc < 70:
            segments['及格(60-69)'] += 1
        elif sc < 80:
            segments['中等(70-79)'] += 1
        elif sc < 90:
            segments['良好(80-89)'] += 1
        else:
            segments['优秀(90-100)'] += 1
    chart_score_dist = [{'name': k, 'value': v} for k, v in segments.items()]

    # 图表4: 各班级及格率对比（柱状图）
    class_stats = db.session.query(
        Score.class_name,
        func.count(Score.id).label('total'),
        func.sum(case((Score.score >= 60, 1), else_=0)).label('pass_count'),
    ).group_by(Score.class_name).all()
    chart_class_pass_rate = {
        'categories': [r.class_name for r in class_stats],
        'values': [round((r.pass_count / max(r.total, 1)) * 100, 2) for r in class_stats],
    }

    # 图表5: 各课程平均分对比（横向柱状图）
    course_avg = db.session.query(
        Score.course,
        func.avg(Score.score).label('avg_score'),
    ).group_by(Score.course).order_by(func.avg(Score.score).desc()).all()
    chart_course_avg = {
        'categories': [r.course for r in course_avg],
        'values': [round(r.avg_score, 2) for r in course_avg],
    }

    # 图表6: 各班级学生人数分布（饼图）
    class_student_count = db.session.query(
        Student.class_name,
        func.count(Student.id).label('count'),
    ).group_by(Student.class_name).all()
    chart_class_students = [
        {'name': r.class_name, 'value': r.count} for r in class_student_count
    ]

    # 图表7: 各专业优秀率趋势（折线图）
    major_semester_stats = db.session.query(
        Score.major,
        Score.semester,
        func.count(Score.id).label('total'),
        func.sum(case((Score.score >= 90, 1), else_=0)).label('excellent_count'),
    ).group_by(Score.major, Score.semester).order_by(Score.semester).all()

    # 组织为按专业分组的趋势数据
    major_excellent = {}
    semesters_set = sorted(set(r.semester for r in major_semester_stats))
    for r in major_semester_stats:
        if r.major not in major_excellent:
            major_excellent[r.major] = {}
        major_excellent[r.major][r.semester] = round((r.excellent_count / max(r.total, 1)) * 100, 2)

    chart_excellent_trend = {
        'semesters': semesters_set,
        'series': [
            {
                'name': major,
                'data': [major_excellent.get(major, {}).get(sem, 0) for sem in semesters_set],
            }
            for major in major_excellent.keys()
        ],
    }

    return success({
        'cards': {
            'studentCount': student_count,
            'scoreCount': score_count,
            'majorCount': major_count,
            'classCount': class_count,
            'courseCount': course_count,
            'semesterCount': semester_count,
            'overallAvg': overall_avg,
        },
        'chartMajorAvg': chart_major_avg,
        'chartSemesterTrend': chart_semester_trend,
        'chartScoreDist': chart_score_dist,
        'chartClassPassRate': chart_class_pass_rate,
        'chartCourseAvg': chart_course_avg,
        'chartClassStudents': chart_class_students,
        'chartExcellentTrend': chart_excellent_trend,
    })
