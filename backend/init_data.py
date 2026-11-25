# -*- coding: utf-8 -*-
"""
数据初始化脚本
用于创建数据库表并生成测试数据
分为两步：
1. 系统基础数据（角色、菜单、角色菜单、用户） —— 已有则跳过
2. 业务测试数据（学生、成绩） —— 已有则跳过
执行前请先通过 init.sql 创建数据库和表结构
"""

import os
import sys
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User
from app.models.role import Role
from app.models.menu import Menu
from app.models.role_menu import RoleMenu
from app.models.student import Student
from app.models.score import Score


def init_database():
    """初始化数据库：创建表并按需插入数据"""
    app = create_app()

    with app.app_context():
        db.create_all()
        print("数据库表检查完成")

        init_base_data()
        init_user_data()
        init_student_and_score_data()

        db.session.commit()
        print(f"\n初始化完成！")
        print(f"  用户数量: {User.query.count()}")
        print(f"  学生数量: {Student.query.count()}")
        print(f"  成绩记录: {Score.query.count()}")


def init_base_data():
    """初始化角色、菜单、角色菜单关联（已有则跳过）"""
    if Role.query.count() > 0:
        print("[跳过] 角色/菜单数据已存在")
        return

    roles = [
        Role(id=1, name='管理员', code='admin', description='系统管理员，拥有所有权限',
             create_time=datetime(2025, 9, 1, 8, 30)),
        Role(id=2, name='教师', code='teacher', description='教师角色，可以管理学生和成绩',
             create_time=datetime(2025, 9, 1, 8, 30)),
        Role(id=3, name='学生', code='student', description='学生角色，只能查看自己的成绩',
             create_time=datetime(2025, 9, 1, 8, 30)),
    ]
    for r in roles:
        db.session.add(r)
    db.session.flush()

    menus_data = [
        (1, '首页', '/dashboard', 'Dashboard', 'Odometer', 0, 1, 2, 1),
        (2, '学生管理', '/student', '', 'User', 0, 2, 1, 1),
        (3, '学生列表', '/student/list', 'student/StudentList', '', 2, 1, 2, 1),
        (4, '成绩管理', '/score', '', 'Document', 0, 3, 1, 1),
        (5, '成绩列表', '/score/list', 'score/ScoreList', '', 4, 1, 2, 1),
        (6, '成绩导入', '/score/import', 'score/ScoreImport', '', 4, 2, 2, 1),
        (7, '统计分析', '/analysis', '', 'DataAnalysis', 0, 4, 1, 1),
        (8, '班级统计', '/analysis/class', 'analysis/ClassAnalysis', '', 7, 1, 2, 1),
        (9, '课程统计', '/analysis/course', 'analysis/CourseAnalysis', '', 7, 2, 2, 1),
        (10, '分数段统计', '/analysis/segment', 'analysis/SegmentAnalysis', '', 7, 3, 2, 1),
        (11, '成绩排名', '/analysis/ranking', 'analysis/RankingAnalysis', '', 7, 4, 2, 1),
        (12, '个人分析', '/analysis/personal', 'analysis/PersonalAnalysis', '', 7, 5, 2, 1),
        (13, '预警中心', '/warning', '', 'Warning', 0, 5, 1, 1),
        (14, '成绩下滑预警', '/warning/decline', 'warning/DeclineWarning', '', 13, 1, 2, 1),
        (15, '持续低迷预警', '/warning/low', 'warning/LowWarning', '', 13, 2, 2, 1),
        (16, '数据导出', '/export', '', 'Download', 0, 6, 1, 1),
        (17, '导出管理', '/export/manage', 'export/ExportManage', '', 16, 1, 2, 1),
        (18, '数据大屏', '/bigscreen', '', 'Monitor', 0, 7, 1, 1),
        (19, '成绩总览', '/bigscreen/overview', 'bigscreen/OverviewScreen', '', 18, 1, 2, 1),
        (20, '班级对比', '/bigscreen/class', 'bigscreen/ClassScreen', '', 18, 2, 2, 1),
        (21, '预警大屏', '/bigscreen/warning', 'bigscreen/WarningScreen', '', 18, 3, 2, 1),
        (22, '系统管理', '/system', '', 'Setting', 0, 8, 1, 1),
        (23, '用户管理', '/system/user', 'system/UserManage', '', 22, 1, 2, 1),
        (24, '角色管理', '/system/role', 'system/RoleManage', '', 22, 2, 2, 1),
        (25, '菜单管理', '/system/menu', 'system/MenuManage', '', 22, 3, 2, 0),
    ]
    for m in menus_data:
        menu = Menu(
            id=m[0], name=m[1], path=m[2], component=m[3], icon=m[4],
            parent_id=m[5], sort_order=m[6], menu_type=m[7], visible=m[8],
            create_time=datetime(2025, 9, 1, 9, 0)
        )
        db.session.add(menu)
    db.session.flush()

    for i in range(1, 26):
        db.session.add(RoleMenu(role_id=1, menu_id=i))
    teacher_menus = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21]
    for mid in teacher_menus:
        db.session.add(RoleMenu(role_id=2, menu_id=mid))
    student_menus = [1, 7, 8, 9, 10, 11, 12]
    for mid in student_menus:
        db.session.add(RoleMenu(role_id=3, menu_id=mid))
    db.session.flush()
    print("[完成] 角色/菜单/角色菜单数据创建完成")


def init_user_data():
    """初始化用户账号（已有则跳过）"""
    if User.query.count() > 0:
        print("[跳过] 用户数据已存在")
        return

    pwd_hash = generate_password_hash('123456')
    users = [
        User(username='admin', password=pwd_hash, nickname='系统管理员',
             email='admin@school.edu.cn', phone='13800000001', gender=1, role_id=1,
             create_time=datetime(2025, 9, 1, 10, 0)),
        User(username='teacher1', password=pwd_hash, nickname='张老师',
             email='zhang@school.edu.cn', phone='13800000002', gender=1, role_id=2,
             create_time=datetime(2025, 9, 5, 14, 30)),
        User(username='teacher2', password=pwd_hash, nickname='李老师',
             email='li@school.edu.cn', phone='13800000003', gender=2, role_id=2,
             create_time=datetime(2025, 9, 10, 9, 15)),
        User(username='student1', password=pwd_hash, nickname='王同学',
             email='wang@student.edu.cn', phone='13800000004', gender=1, role_id=3,
             create_time=datetime(2025, 10, 1, 16, 20)),
        User(username='student2', password=pwd_hash, nickname='赵同学',
             email='zhao@student.edu.cn', phone='13800000005', gender=2, role_id=3,
             create_time=datetime(2025, 10, 15, 11, 45)),
    ]
    for u in users:
        db.session.add(u)
    db.session.flush()
    print("[完成] 用户数据创建完成")


def init_student_and_score_data():
    """初始化学生和成绩测试数据（已有则跳过）"""
    if Student.query.count() > 0:
        print("[跳过] 学生数据已存在")
        return

    random.seed(42)

    majors_config = {
        '计算机科学与技术': {
            'courses': ['高等数学', 'Python程序设计', '数据结构', '计算机网络', '数据库原理'],
            'classes': ['计科2301班', '计科2302班'],
            'code': '01',
        },
        '软件工程': {
            'courses': ['高等数学', 'Java程序设计', '软件工程导论', '操作系统', 'Web前端开发'],
            'classes': ['软工2301班', '软工2302班'],
            'code': '02',
        },
        '数据科学与大数据技术': {
            'courses': ['高等数学', 'Python程序设计', '概率论与数理统计', '大数据技术基础', '机器学习导论'],
            'classes': ['数据2301班', '数据2302班'],
            'code': '03',
        },
    }

    semesters = ['2023-2024-1', '2023-2024-2', '2024-2025-1', '2024-2025-2']

    semester_times = {
        '2023-2024-1': (datetime(2024, 1, 10), datetime(2024, 1, 20)),
        '2023-2024-2': (datetime(2024, 7, 1), datetime(2024, 7, 15)),
        '2024-2025-1': (datetime(2025, 1, 10), datetime(2025, 1, 20)),
        '2024-2025-2': (datetime(2025, 7, 1), datetime(2025, 7, 15)),
    }

    surnames = ['王', '李', '张', '刘', '陈', '杨', '赵', '黄', '周', '吴',
                '徐', '孙', '胡', '朱', '高', '林', '何', '郭', '马', '罗',
                '梁', '宋', '郑', '谢', '韩', '唐', '冯', '于', '董', '萧']
    male_names = ['浩然', '子轩', '宇航', '明哲', '博文', '天佑', '俊杰', '思远',
                  '志强', '嘉伟', '文博', '晨阳', '泽宇', '瑞霖', '鹏飞', '昊天',
                  '睿智', '宏达', '建华', '伟诚', '启明', '振宇', '凯旋', '铭轩',
                  '皓宇', '逸飞', '锦程', '致远', '弘毅', '承泽']
    female_names = ['诗涵', '梓萱', '欣怡', '雨桐', '思琪', '佳颖', '婉婷', '雅琳',
                    '静怡', '晓彤', '语嫣', '若曦', '紫萱', '心怡', '芷若', '雪莹',
                    '慧敏', '美琳', '嘉欣', '文静', '思颖', '雨薇', '梦瑶', '可馨',
                    '悦然', '清雅', '舒婷', '芸熙', '依诺', '沐晴']

    used_names = set()
    student_id_counter = 0

    for major, config in majors_config.items():
        for cls_idx, cls_name in enumerate(config['classes']):
            num_students = 25

            for seq in range(num_students):
                while True:
                    surname = random.choice(surnames)
                    gender = random.choice([1, 2])
                    given = random.choice(male_names if gender == 1 else female_names)
                    full_name = surname + given
                    if full_name not in used_names:
                        used_names.add(full_name)
                        break

                student_no = f"2023{config['code']}{cls_idx + 1}{seq + 1:02d}"

                create_day = datetime(2025, 9, 1 + (student_id_counter % 7),
                                     8 + (student_id_counter % 10),
                                     (student_id_counter * 5) % 60)

                student = Student(
                    student_no=student_no,
                    name=full_name,
                    class_name=cls_name,
                    major=major,
                    gender=gender,
                    phone=f'139{random.randint(10000000, 99999999)}',
                    email=f'{student_no}@stu.edu.cn',
                    status=1,
                    create_time=create_day,
                )
                db.session.add(student)
                db.session.flush()

                base_ability = random.gauss(75, 10)
                student_id_counter += 1

                scenario = random.random()
                is_declining = scenario < 0.08
                is_low = 0.08 <= scenario < 0.15
                is_excellent = scenario > 0.88

                for sem_idx, semester in enumerate(semesters):
                    time_range = semester_times[semester]
                    random_day = time_range[0] + timedelta(
                        days=random.randint(0, (time_range[1] - time_range[0]).days),
                        hours=random.randint(8, 17),
                        minutes=random.randint(0, 59),
                    )

                    for course in config['courses']:
                        if is_declining:
                            if sem_idx <= 1:
                                score_val = clamp(random.gauss(base_ability + 5, 6))
                            else:
                                drop = 15 + sem_idx * 5
                                score_val = clamp(random.gauss(base_ability - drop, 8))
                        elif is_low:
                            score_val = clamp(random.gauss(max(35, base_ability - 25), 10))
                        elif is_excellent:
                            score_val = clamp(random.gauss(min(95, base_ability + 15), 4))
                        else:
                            drift = random.gauss(0, 3)
                            score_val = clamp(random.gauss(base_ability + drift, 8))

                        score_obj = Score(
                            student_id=student.id,
                            student_no=student_no,
                            name=full_name,
                            class_name=cls_name,
                            major=major,
                            semester=semester,
                            course=course,
                            score=round(score_val, 1),
                            create_time=random_day,
                        )
                        db.session.add(score_obj)

    print("[完成] 学生和成绩数据创建完成")


def clamp(val, min_val=0, max_val=100):
    return max(min_val, min(max_val, val))


if __name__ == '__main__':
    init_database()
