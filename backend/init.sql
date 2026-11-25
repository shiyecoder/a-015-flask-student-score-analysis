-- =====================================================
-- 学生成绩分析系统 - 数据库初始化脚本
-- 数据库名称: student_score_analysis
-- 字符集: utf8mb4
-- 仅包含建库建表和系统基础配置（角色/菜单/角色菜单）
-- 用户、学生、成绩等业务数据由 init_data.py 生成
-- =====================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS student_score_analysis DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE student_score_analysis;

-- =====================================================
-- 1. 角色表
-- =====================================================
DROP TABLE IF EXISTS sys_role_menu;
DROP TABLE IF EXISTS sys_user;
DROP TABLE IF EXISTS sys_role;
DROP TABLE IF EXISTS sys_menu;
DROP TABLE IF EXISTS score;
DROP TABLE IF EXISTS student;

CREATE TABLE sys_role (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '角色ID',
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '角色名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '角色编码',
    description VARCHAR(200) DEFAULT '' COMMENT '角色描述',
    status SMALLINT DEFAULT 1 COMMENT '状态: 0-禁用 1-启用',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色表';

INSERT INTO sys_role (id, name, code, description, status, create_time) VALUES
(1, '管理员', 'admin', '系统管理员，拥有所有权限', 1, '2025-09-01 08:30:00'),
(2, '教师', 'teacher', '教师角色，可以管理学生和成绩', 1, '2025-09-01 08:30:00'),
(3, '学生', 'student', '学生角色，只能查看自己的成绩', 1, '2025-09-01 08:30:00');

-- =====================================================
-- 2. 菜单表
-- =====================================================
CREATE TABLE sys_menu (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '菜单ID',
    name VARCHAR(50) NOT NULL COMMENT '菜单名称',
    path VARCHAR(200) DEFAULT '' COMMENT '路由路径',
    component VARCHAR(200) DEFAULT '' COMMENT '组件路径',
    icon VARCHAR(100) DEFAULT '' COMMENT '菜单图标',
    parent_id INT DEFAULT 0 COMMENT '父菜单ID',
    sort_order INT DEFAULT 0 COMMENT '排序序号',
    menu_type SMALLINT DEFAULT 1 COMMENT '菜单类型: 1-目录 2-菜单 3-按钮',
    visible SMALLINT DEFAULT 1 COMMENT '是否可见: 0-隐藏 1-显示',
    status SMALLINT DEFAULT 1 COMMENT '状态: 0-禁用 1-启用',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='菜单表';

INSERT INTO sys_menu (id, name, path, component, icon, parent_id, sort_order, menu_type, visible, status, create_time) VALUES
(1, '首页', '/dashboard', 'Dashboard', 'Odometer', 0, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(2, '学生管理', '/student', '', 'User', 0, 2, 1, 1, 1, '2025-09-01 09:00:00'),
(3, '学生列表', '/student/list', 'student/StudentList', '', 2, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(4, '成绩管理', '/score', '', 'Document', 0, 3, 1, 1, 1, '2025-09-01 09:00:00'),
(5, '成绩列表', '/score/list', 'score/ScoreList', '', 4, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(6, '成绩导入', '/score/import', 'score/ScoreImport', '', 4, 2, 2, 1, 1, '2025-09-01 09:00:00'),
(7, '统计分析', '/analysis', '', 'DataAnalysis', 0, 4, 1, 1, 1, '2025-09-01 09:00:00'),
(8, '班级统计', '/analysis/class', 'analysis/ClassAnalysis', '', 7, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(9, '课程统计', '/analysis/course', 'analysis/CourseAnalysis', '', 7, 2, 2, 1, 1, '2025-09-01 09:00:00'),
(10, '分数段统计', '/analysis/segment', 'analysis/SegmentAnalysis', '', 7, 3, 2, 1, 1, '2025-09-01 09:00:00'),
(11, '成绩排名', '/analysis/ranking', 'analysis/RankingAnalysis', '', 7, 4, 2, 1, 1, '2025-09-01 09:00:00'),
(12, '个人分析', '/analysis/personal', 'analysis/PersonalAnalysis', '', 7, 5, 2, 1, 1, '2025-09-01 09:00:00'),
(13, '预警中心', '/warning', '', 'Warning', 0, 5, 1, 1, 1, '2025-09-01 09:00:00'),
(14, '成绩下滑预警', '/warning/decline', 'warning/DeclineWarning', '', 13, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(15, '持续低迷预警', '/warning/low', 'warning/LowWarning', '', 13, 2, 2, 1, 1, '2025-09-01 09:00:00'),
(16, '数据导出', '/export', '', 'Download', 0, 6, 1, 1, 1, '2025-09-01 09:00:00'),
(17, '导出管理', '/export/manage', 'export/ExportManage', '', 16, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(18, '数据大屏', '/bigscreen', '', 'Monitor', 0, 7, 1, 1, 1, '2025-09-01 09:00:00'),
(19, '成绩总览', '/bigscreen/overview', 'bigscreen/OverviewScreen', '', 18, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(20, '班级对比', '/bigscreen/class', 'bigscreen/ClassScreen', '', 18, 2, 2, 1, 1, '2025-09-01 09:00:00'),
(21, '预警大屏', '/bigscreen/warning', 'bigscreen/WarningScreen', '', 18, 3, 2, 1, 1, '2025-09-01 09:00:00'),
(22, '系统管理', '/system', '', 'Setting', 0, 8, 1, 1, 1, '2025-09-01 09:00:00'),
(23, '用户管理', '/system/user', 'system/UserManage', '', 22, 1, 2, 1, 1, '2025-09-01 09:00:00'),
(24, '角色管理', '/system/role', 'system/RoleManage', '', 22, 2, 2, 1, 1, '2025-09-01 09:00:00'),
(25, '菜单管理', '/system/menu', 'system/MenuManage', '', 22, 3, 2, 0, 1, '2025-09-01 09:00:00');

-- =====================================================
-- 3. 角色菜单关联表
-- =====================================================
CREATE TABLE sys_role_menu (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    role_id INT NOT NULL COMMENT '角色ID',
    menu_id INT NOT NULL COMMENT '菜单ID',
    UNIQUE KEY uk_role_menu (role_id, menu_id),
    FOREIGN KEY (role_id) REFERENCES sys_role(id),
    FOREIGN KEY (menu_id) REFERENCES sys_menu(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色菜单关联表';

INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(1,8),(1,9),(1,10),
(1,11),(1,12),(1,13),(1,14),(1,15),(1,16),(1,17),(1,18),(1,19),(1,20),
(1,21),(1,22),(1,23),(1,24),(1,25);

INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(2,1),(2,2),(2,3),(2,4),(2,5),(2,6),(2,7),(2,8),(2,9),(2,10),
(2,11),(2,12),(2,13),(2,14),(2,15),(2,16),(2,17),(2,18),(2,19),(2,20),(2,21);

INSERT INTO sys_role_menu (role_id, menu_id) VALUES
(3,1),(3,7),(3,8),(3,9),(3,10),(3,11),(3,12);

-- =====================================================
-- 4. 用户表（仅建表，数据由 init_data.py 生成）
-- =====================================================
CREATE TABLE sys_user (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码(加密存储)',
    nickname VARCHAR(50) DEFAULT '' COMMENT '昵称',
    email VARCHAR(100) DEFAULT '' COMMENT '邮箱',
    phone VARCHAR(20) DEFAULT '' COMMENT '手机号',
    avatar VARCHAR(255) DEFAULT '' COMMENT '头像路径',
    gender SMALLINT DEFAULT 0 COMMENT '性别: 0-未知 1-男 2-女',
    status SMALLINT DEFAULT 1 COMMENT '状态: 0-禁用 1-启用',
    role_id INT COMMENT '角色ID',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (role_id) REFERENCES sys_role(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- =====================================================
-- 5. 学生表（仅建表，数据由 init_data.py 生成）
-- =====================================================
CREATE TABLE student (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    student_no VARCHAR(20) NOT NULL UNIQUE COMMENT '学号',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    class_name VARCHAR(50) NOT NULL COMMENT '班级',
    major VARCHAR(100) NOT NULL COMMENT '专业',
    avatar VARCHAR(255) DEFAULT '' COMMENT '学生照片',
    gender SMALLINT DEFAULT 0 COMMENT '性别: 0-未知 1-男 2-女',
    phone VARCHAR(20) DEFAULT '' COMMENT '联系电话',
    email VARCHAR(100) DEFAULT '' COMMENT '邮箱',
    status SMALLINT DEFAULT 1 COMMENT '状态: 0-休学 1-在读 2-毕业',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='学生信息表';

-- =====================================================
-- 6. 成绩表（仅建表，数据由 init_data.py 生成）
-- =====================================================
CREATE TABLE score (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '主键ID',
    student_id INT NOT NULL COMMENT '学生ID',
    student_no VARCHAR(20) NOT NULL COMMENT '学号',
    name VARCHAR(50) NOT NULL COMMENT '姓名',
    class_name VARCHAR(50) NOT NULL COMMENT '班级',
    major VARCHAR(100) NOT NULL COMMENT '专业',
    semester VARCHAR(20) NOT NULL COMMENT '学期',
    course VARCHAR(100) NOT NULL COMMENT '课程名称',
    score FLOAT NOT NULL COMMENT '成绩分数',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (student_id) REFERENCES student(id),
    INDEX idx_student_no (student_no),
    INDEX idx_semester (semester),
    INDEX idx_course (course),
    INDEX idx_class (class_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='成绩表';
