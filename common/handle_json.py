import os
import json
def read_json(file_name):
    '''读取json文件'''
    try:
        file_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+f'/data/{file_name}.json'
        print('===file_path===',file_path)
        # 从JSON文件中读取数据
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        return data
    except FileNotFoundError:
        print(f'文件{file_name}未找到.')
        return None
    except json.JSONDecodeError:
        print(f'文件{file_name}不是有效的json.')
        return None

def write_json(data,file_name):
    '''写json文件'''
    # 将字典写入JSON文件
    try:
        file_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+f'/data/{file_name}.json'
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=4)  # ensure_ascii=False允许非ASCII字符，indent=4增加可读性
        print(f'数据已成功写入{file_name}')
    except TypeError:
        print('数据无法系列化为Json.')
    except IOError:
        print(f'写入文件{file_name}出错.')


if __name__=='__main__':
    file_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print('===file_path===', file_path)