"""
生成模拟学生成绩数据集
- 3个专业，每个专业2个班级，每班约25人，共约150名学生
- 4个学期的成绩记录
- 每学期5门课程
- 包含成绩下滑、持续低迷等预警场景
"""

import random
import pandas as pd
from itertools import product

random.seed(42)

# ============ 姓名库 ============
SURNAMES = [
    "王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴",
    "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗",
    "梁", "宋", "郑", "谢", "韩", "唐", "冯", "于", "董", "萧",
    "程", "曹", "袁", "邓", "许", "傅", "沈", "曾", "彭", "吕",
    "苏", "卢", "蒋", "蔡", "贾", "丁", "魏", "薛", "叶", "阎",
    "余", "潘", "杜", "戴", "夏", "钟", "汪", "田", "任", "姜",
    "范", "方", "石", "姚", "谭", "廖", "邹", "熊", "金", "陆",
    "郝", "孔", "白", "崔", "康", "毛", "邱", "秦", "江", "史",
    "顾", "侯", "邵", "龙", "万", "段", "雷", "钱", "汤", "尹",
]

MALE_NAMES = [
    "浩然", "子轩", "宇航", "明哲", "博文", "天佑", "俊杰", "思远",
    "志强", "嘉伟", "文博", "晨阳", "泽宇", "瑞霖", "鹏飞", "昊天",
    "睿智", "宏达", "建华", "伟诚", "启明", "振宇", "凯旋", "铭轩",
    "皓宇", "逸飞", "锦程", "致远", "弘毅", "承泽", "景行", "修远",
    "子墨", "一鸣", "梓豪", "宸熙", "奕辰", "骏驰", "书航", "晟睿",
    "哲瀚", "彦博", "靖宇", "恒毅", "峻熙", "翰林", "煜祺", "楷瑞",
]

FEMALE_NAMES = [
    "诗涵", "梓萱", "欣怡", "雨桐", "思琪", "佳颖", "婉婷", "雅琳",
    "静怡", "晓彤", "语嫣", "若曦", "紫萱", "心怡", "芷若", "雪莹",
    "慧敏", "美琳", "嘉欣", "文静", "思颖", "雨薇", "梦瑶", "可馨",
    "悦然", "清雅", "舒婷", "芸熙", "依诺", "沐晴", "知意", "锦书",
    "念薇", "映雪", "晗玥", "瑾瑜", "乐萱", "曼琳", "怡宁", "雅楠",
    "诗瑶", "韵竹", "若兮", "安然", "沁园", "凝香", "昕蕊", "妙菡",
]

MAJORS = {
    "计算机科学与技术": {
        "courses": ["高等数学", "Python程序设计", "数据结构", "计算机网络", "数据库原理"],
        "classes": ["计科2301班", "计科2302班"],
    },
    "软件工程": {
        "courses": ["高等数学", "Java程序设计", "软件工程导论", "操作系统", "Web前端开发"],
        "classes": ["软工2301班", "软工2302班"],
    },
    "数据科学与大数据技术": {
        "courses": ["高等数学", "Python程序设计", "概率论与数理统计", "大数据技术基础", "机器学习导论"],
        "classes": ["数据2301班", "数据2302班"],
    },
}

SEMESTERS = ["2023-2024-1", "2023-2024-2", "2024-2025-1", "2024-2025-2"]


def generate_name(used_names: set) -> str:
    """生成不重复的真实感姓名"""
    while True:
        surname = random.choice(SURNAMES)
        given = random.choice(MALE_NAMES + FEMALE_NAMES)
        name = surname + given
        if name not in used_names:
            used_names.add(name)
            return name


def generate_student_id(major_code: str, class_idx: int, seq: int) -> str:
    """生成学号，格式: 2023 + 专业代码 + 班级号 + 序号"""
    return f"2023{major_code}{class_idx + 1}{seq + 1:02d}"


def clamp_score(score: float) -> float:
    return round(max(0, min(100, score)), 1)


def generate_scores(base: float, std: float = 8) -> float:
    return clamp_score(random.gauss(base, std))


def main():
    major_codes = {"计算机科学与技术": "01", "软件工程": "02", "数据科学与大数据技术": "03"}

    students = []
    all_scores = []
    used_names = set()
    student_id_counter = 0

    for major, info in MAJORS.items():
        for cls_idx, cls_name in enumerate(info["classes"]):
            num_students = random.randint(23, 27)
            for seq in range(num_students):
                sid = generate_student_id(major_codes[major], cls_idx, seq)
                name = generate_name(used_names)
                students.append({
                    "学号": sid,
                    "姓名": name,
                    "班级": cls_name,
                    "专业": major,
                })

                # 为每个学生设定一个基础能力值
                base_ability = random.gauss(75, 10)
                student_id_counter += 1

                # 决定该学生是否属于特殊场景
                scenario = random.random()
                is_declining = scenario < 0.08        # ~8% 成绩大幅下滑
                is_low = 0.08 <= scenario < 0.15      # ~7% 持续低迷
                is_excellent = scenario > 0.88         # ~12% 优秀学生

                for sem_idx, semester in enumerate(SEMESTERS):
                    for course in info["courses"]:
                        if is_declining:
                            # 前两学期正常，后两学期大幅下滑
                            if sem_idx <= 1:
                                score = generate_scores(base_ability + 5, 6)
                            else:
                                drop = 15 + sem_idx * 5
                                score = generate_scores(base_ability - drop, 8)
                        elif is_low:
                            score = generate_scores(max(35, base_ability - 25), 10)
                        elif is_excellent:
                            score = generate_scores(min(95, base_ability + 15), 4)
                        else:
                            drift = random.gauss(0, 3)
                            score = generate_scores(base_ability + drift, 8)

                        all_scores.append({
                            "学号": sid,
                            "姓名": name,
                            "班级": cls_name,
                            "专业": major,
                            "学期": semester,
                            "课程": course,
                            "成绩": score,
                        })

    df_students = pd.DataFrame(students)
    df_scores = pd.DataFrame(all_scores)

    # 导出学生基本信息表
    df_students.to_excel("data/学生基本信息表.xlsx", index=False, engine="openpyxl")

    # 按学期分别导出成绩表（模拟真实的班级成绩表导入场景）
    for semester in SEMESTERS:
        sem_data = df_scores[df_scores["学期"] == semester]
        pivot = sem_data.pivot_table(
            index=["学号", "姓名", "班级", "专业"],
            columns="课程",
            values="成绩",
        ).reset_index()
        pivot.columns.name = None
        filename = f"data/{semester}学期成绩表.xlsx"
        pivot.to_excel(filename, index=False, engine="openpyxl")

    # 导出完整的长格式成绩表（方便分析使用）
    df_scores.to_excel("data/全部成绩数据.xlsx", index=False, engine="openpyxl")

    # 打印数据概况
    print("=" * 50)
    print("数据生成完成！")
    print("=" * 50)
    print(f"学生总数: {len(df_students)}")
    print(f"成绩记录总数: {len(df_scores)}")
    print(f"\n专业分布:")
    print(df_students["专业"].value_counts().to_string())
    print(f"\n班级分布:")
    print(df_students["班级"].value_counts().to_string())
    print(f"\n学期: {', '.join(SEMESTERS)}")
    print(f"\n各专业课程:")
    for major, info in MAJORS.items():
        print(f"  {major}: {', '.join(info['courses'])}")
    print(f"\n生成文件:")
    print(f"  data/学生基本信息表.xlsx")
    for sem in SEMESTERS:
        print(f"  data/{sem}学期成绩表.xlsx")
    print(f"  data/全部成绩数据.xlsx")


if __name__ == "__main__":
    main()
