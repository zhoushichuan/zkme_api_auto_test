# 根据key获取返回值value，当同一个key有多个时，可以返回多个value，以list方式返回

import sys
from pathlib import Path

def get_json_value_by_key(in_json, target_key, results=[]):
    if isinstance(in_json, dict):
        for key in in_json.keys():
            data = in_json[key]
            get_json_value_by_key(data, target_key, results=results)
            if key == target_key:
                results.append(data)
    elif isinstance(in_json, list) or isinstance(in_json, tuple):
        for data in in_json:  # 循环当前列表
            get_json_value_by_key(data, target_key, results=results)
    for i in range(len(results)):
        if isinstance(results[i], dict):
            results.remove(results[i])
    return results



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
            rst_list += parse_field(value, key1, key2)
        # 5. 如果是列表，则遍历列表中的每一个元素
        elif isinstance(value, list):
            for item in value:
                # 6. 如果是字典，则递归调用，并把结果放到列表中
                if isinstance(item, dict):
                    rst_list += parse_field(item, key1, key2)

    # 7. 返回最终结果
    return rst_list
if __name__=='__main__':
    parse_field()