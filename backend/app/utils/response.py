# -*- coding: utf-8 -*-
"""
统一响应工具模块
封装API响应格式，确保前后端数据交互的一致性
"""

from flask import jsonify


def success(data=None, message='操作成功'):
    """
    成功响应
    Args:
        data: 返回的数据
        message: 成功提示信息
    Returns:
        JSON格式的成功响应
    """
    return jsonify({
        'code': 200,
        'message': message,
        'data': data
    })


def error(message='操作失败', code=400):
    """
    错误响应
    Args:
        message: 错误提示信息
        code: 错误状态码
    Returns:
        JSON格式的错误响应
    """
    return jsonify({
        'code': code,
        'message': message,
        'data': None
    })


def page_response(items, total, page, page_size):
    """
    分页响应
    Args:
        items: 当前页数据列表
        total: 总记录数
        page: 当前页码
        page_size: 每页条数
    Returns:
        JSON格式的分页响应
    """
    return jsonify({
        'code': 200,
        'message': '查询成功',
        'data': {
            'list': items,
            'total': total,
            'page': page,
            'pageSize': page_size
        }
    })
