#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
读取docx文档内容并输出到文本文件
"""

import sys
import os

try:
    from docx import Document
except ImportError:
    print("正在安装python-docx...")
    os.system(f"{sys.executable} -m pip install python-docx -q")
    from docx import Document


def read_docx(file_path, output_path):
    """读取docx文件并将内容保存到txt文件"""
    print(f"正在读取: {file_path}")
    doc = Document(file_path)
    
    content = []
    content.append(f"{'='*80}")
    content.append(f"文件: {os.path.basename(file_path)}")
    content.append(f"{'='*80}")
    content.append("")
    
    # 读取段落
    for i, para in enumerate(doc.paragraphs):
        if para.text.strip():
            style_name = para.style.name if para.style else "Normal"
            if 'Heading' in style_name:
                content.append(f"\n{'#' * (int(style_name[-1]) if style_name[-1].isdigit() else 1)} {para.text}")
            else:
                content.append(para.text)
    
    # 读取表格
    for i, table in enumerate(doc.tables):
        content.append(f"\n--- 表格 {i+1} ---")
        for row in table.rows:
            row_data = [cell.text.strip() for cell in row.cells]
            content.append(" | ".join(row_data))
        content.append("--- 表格结束 ---\n")
    
    text = "\n".join(content)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(text)
    
    print(f"内容已保存到: {output_path}")
    return text


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    files = [
        ("陈照亮-任务书.docx", "任务书_内容.txt"),
        ("开题报告-陈照亮(1).docx", "开题报告_内容.txt"),
    ]
    
    for docx_file, txt_file in files:
        docx_path = os.path.join(base_dir, docx_file)
        txt_path = os.path.join(base_dir, txt_file)
        if os.path.exists(docx_path):
            read_docx(docx_path, txt_path)
        else:
            print(f"文件不存在: {docx_path}")
