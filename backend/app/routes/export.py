# -*- coding: utf-8 -*-
"""
数据导出路由模块
支持将分析结果导出为Excel和PDF格式
"""

import os
import io
from datetime import datetime
from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required
from sqlalchemy import func, case
import pandas as pd
from app import db
from app.models.score import Score
from app.models.student import Student
from app.utils.response import success, error

export_bp = Blueprint('export', __name__)


@export_bp.route('/excel', methods=['GET'])
@jwt_required()
def export_excel():
    """
    导出成绩数据为Excel文件
    支持按学期、班级、专业筛选后导出
    """
    semester = request.args.get('semester', '').strip()
    class_name = request.args.get('className', '').strip()
    major = request.args.get('major', '').strip()

    query = Score.query
    if semester:
        query = query.filter(Score.semester == semester)
    if class_name:
        query = query.filter(Score.class_name == class_name)
    if major:
        query = query.filter(Score.major == major)

    scores = query.order_by(Score.student_no, Score.semester, Score.course).all()

    # 转换为DataFrame
    data = [{
        '学号': s.student_no,
        '姓名': s.name,
        '班级': s.class_name,
        '专业': s.major,
        '学期': s.semester,
        '课程': s.course,
        '成绩': s.score,
    } for s in scores]

    df = pd.DataFrame(data)

    # 写入Excel到内存
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='成绩数据')
    output.seek(0)

    filename = f"成绩数据_{datetime.now().strftime('%Y%m%d%H%M%S')}.xlsx"
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename,
    )


@export_bp.route('/analysis-excel', methods=['GET'])
@jwt_required()
def export_analysis_excel():
    """
    导出分析报告为Excel
    包含班级统计、课程统计、排名等多个Sheet
    """
    semester = request.args.get('semester', '').strip()

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        # Sheet1: 班级统计
        class_query = db.session.query(
            Score.class_name,
            Score.course,
            func.avg(Score.score).label('avg_score'),
            func.count(Score.id).label('total_count'),
            func.sum(case((Score.score >= 60, 1), else_=0)).label('pass_count'),
            func.sum(case((Score.score >= 90, 1), else_=0)).label('excellent_count'),
        ).group_by(Score.class_name, Score.course)

        if semester:
            class_query = class_query.filter(Score.semester == semester)

        class_results = class_query.all()
        class_data = [{
            '班级': r.class_name,
            '课程': r.course,
            '平均分': round(r.avg_score, 2),
            '人数': r.total_count,
            '及格率(%)': round((r.pass_count / max(r.total_count, 1)) * 100, 2),
            '优秀率(%)': round((r.excellent_count / max(r.total_count, 1)) * 100, 2),
        } for r in class_results]
        pd.DataFrame(class_data).to_excel(writer, index=False, sheet_name='班级统计')

        # Sheet2: 总分排名
        rank_query = db.session.query(
            Score.student_no,
            Score.name,
            Score.class_name,
            Score.major,
            func.sum(Score.score).label('total_score'),
            func.avg(Score.score).label('avg_score'),
        ).group_by(Score.student_no, Score.name, Score.class_name, Score.major)

        if semester:
            rank_query = rank_query.filter(Score.semester == semester)

        rank_results = rank_query.order_by(func.sum(Score.score).desc()).all()
        rank_data = [{
            '排名': idx + 1,
            '学号': r.student_no,
            '姓名': r.name,
            '班级': r.class_name,
            '专业': r.major,
            '总分': round(r.total_score, 2),
            '平均分': round(r.avg_score, 2),
        } for idx, r in enumerate(rank_results)]
        pd.DataFrame(rank_data).to_excel(writer, index=False, sheet_name='总分排名')

    output.seek(0)

    filename = f"分析报告_{datetime.now().strftime('%Y%m%d%H%M%S')}.xlsx"
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename,
    )


@export_bp.route('/pdf', methods=['GET'])
@jwt_required()
def export_pdf():
    """
    导出分析报告为PDF格式
    包含统计数据和图表的综合分析报告
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.units import cm

    semester = request.args.get('semester', '').strip()

    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, topMargin=2*cm, bottomMargin=2*cm)
    elements = []

    # 尝试注册中文字体
    try:
        pdfmetrics.registerFont(TTFont('SimHei', 'simhei.ttf'))
        font_name = 'SimHei'
    except Exception:
        try:
            pdfmetrics.registerFont(TTFont('SimHei', 'C:/Windows/Fonts/simhei.ttf'))
            font_name = 'SimHei'
        except Exception:
            font_name = 'Helvetica'

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('CustomTitle', parent=styles['Title'], fontName=font_name, fontSize=18)
    body_style = ParagraphStyle('CustomBody', parent=styles['Normal'], fontName=font_name, fontSize=10)

    # 标题
    elements.append(Paragraph('学生成绩分析报告', title_style))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f'生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', body_style))
    elements.append(Spacer(1, 20))

    # 统计数据
    query = db.session.query(
        Score.course,
        func.avg(Score.score).label('avg_score'),
        func.count(Score.id).label('total_count'),
        func.sum(case((Score.score >= 60, 1), else_=0)).label('pass_count'),
    ).group_by(Score.course)

    if semester:
        query = query.filter(Score.semester == semester)

    results = query.all()

    # 创建表格
    table_data = [['课程', '平均分', '人数', '及格率(%)']]
    for r in results:
        total = max(r.total_count, 1)
        table_data.append([
            r.course,
            str(round(r.avg_score, 2)),
            str(r.total_count),
            str(round((r.pass_count / total) * 100, 2)),
        ])

    if len(table_data) > 1:
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a73e8')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), font_name),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f5f5f5')]),
        ]))
        elements.append(table)

    doc.build(elements)
    output.seek(0)

    filename = f"分析报告_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
    return send_file(
        output,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename,
    )
