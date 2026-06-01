# coding=utf-8
"""
@Author: Freshield
@Contact: yangyufresh@163.com
@File: a1_bisearch.py
@Time: 2023-10-25 20:58
@Last_update: 2023-10-25 20:58
@Desc: None
@==============================================@
@      _____             _   _     _   _       @
@     |   __|___ ___ ___| |_|_|___| |_| |      @
@     |   __|  _| -_|_ -|   | | -_| | . |      @
@     |__|  |_| |___|___|_|_|_|___|_|___|      @
@                                    Freshield @
@==============================================@
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))

import json


def parse_field(input_dict, key1='FieldType', key2='Field_Visual') -> list:
    """
    解析查找字典中的FieldType和Field_Visual数值组
    使用递归的方法来进行解析
    1. 创建返回列表
    2. 如果FieldType和Field_Visual同时存在，则放到列表中
    3. 遍历字典中的每一个元素
        4. 如果是字典，则递归调用，并把结果放到列表中
        5. 如果是列表，则遍历列表中的每一个元素
            6. 如果是字典，则递归调用，并把结果放到列表中
    7. 返回最终结果
    """
    # 1. 创建返回列表
    rst_list = []

    # 2. 如果FieldType和Field_Visual同时存在，则放到列表中
    if (key1 in input_dict) and (key2 in input_dict):
        rst_list.append((input_dict[key1], input_dict[key2]))

    # 3. 遍历字典中的每一个元素
    for key, value in input_dict.items():
        # 4. 如果是字典，则递归调用，并把结果放到列表中
        if isinstance(value, dict):
            rst_list.extend(parse_field(value, key1, key2))
        # 5. 如果是列表，则遍历列表中的每一个元素
        elif isinstance(value, list):
            for item in value:
                # 6. 如果是字典，则递归调用，并把结果放到列表中
                if isinstance(item, dict):
                    rst_list.extend(parse_field(item, key1, key2))

    # 7. 返回最终结果
    return rst_list


def parse_json(json_file_path, key1='FieldType', key2='Field_Visual'):
    """
    读取json文件并解析
    """
    with open(json_file_path, 'r') as f:
        input_dict = json.loads(f.read())
    
    return parse_field(input_dict, key1, key2)


if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent.parent
    test_file_path = BASE_DIR / 'test' / 'data' / 'test_parse_json.json'
    rst = parse_json(test_file_path)
    print(json.dumps(rst, indent=4))
