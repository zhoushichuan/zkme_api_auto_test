import os
import uuid
from typing import Optional, Tuple, Dict, Any
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds, get_ds, put_ds, post_ds_file


def generate_token_id():
    """生成动态token ID"""
    return "c21mq" + str(uuid.uuid4()).replace("-", "")[:12]


def find_project_root():
    """查找项目根目录"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # 从当前文件位置向上查找，直到找到包含zkme_auto_test目录的根目录
    while current_dir and current_dir != os.path.dirname(current_dir):
        # 检查是否存在zkme_auto_test目录或者data目录
        if os.path.exists(os.path.join(current_dir, 'zkme_auto_test', 'data')):
            return current_dir
        # 如果当前目录就是zkme_auto_test，那么父目录就是根目录
        if os.path.basename(current_dir) == 'zkme_auto_test':
            return current_dir
        current_dir = os.path.dirname(current_dir)
    return None


def get_default_file_path():
    """获取默认的文件路径"""
    # 可能的文件路径列表
    possible_paths = [
        # 相对路径（当前工作目录下）
        os.path.join('zkme_auto_test', 'data', 'RecipientsTemplate.xlsx'),
        os.path.join('data', 'RecipientsTemplate.xlsx'),
        'RecipientsTemplate.xlsx',
        
        # 绝对路径（基于项目根目录）
        None  # 这里会被下面的逻辑替换
    ]
    
    # 尝试基于项目根目录的路径
    project_root = find_project_root()
    if project_root:
        possible_paths.append(os.path.join(project_root, 'zkme_auto_test', 'data', 'RecipientsTemplate.xlsx'))
        possible_paths.append(os.path.join(project_root, 'data', 'RecipientsTemplate.xlsx'))
    
    # 移除None值
    possible_paths = [p for p in possible_paths if p is not None]
    
    # 尝试每个可能的路径
    for path in possible_paths:
        if os.path.exists(path):
            print(f"Found file at: {path}")
            return path
    
    # 如果都没找到，返回最可能的路径并提示错误
    default_path = os.path.join('zkme_auto_test', 'data', 'RecipientsTemplate.xlsx')
    print(f"File not found. Tried paths: {possible_paths}")
    print(f"Using default path: {default_path}")
    return default_path


def token_file_recipient_import(file_path: str = None, version: str = 'adv', token_id: str = None):
    """
    Token文件收件人导入接口
    :param file_path: 文件路径，如果为None则使用默认路径
    :param version: 版本类型 ('adv', 'std', 'spl')
    :param token_id: 指定的token ID，如果为None则生成新的
    :return: (响应结果, token_id)
    """
    
    if file_path is None:
        file_path = get_default_file_path()
        print(f"📁 使用默认文件路径: {file_path}")
    else:
        print(f"📁 使用指定文件路径: {file_path}")

    # 转换为绝对路径并检查文件是否存在
    abs_file_path = os.path.abspath(file_path)
    if not os.path.exists(abs_file_path):
        print(f"❌ 文件不存在: {abs_file_path}")
        print(f"原始路径: {file_path}")
        # 尝试查找所有可能的路径
        possible_paths = [
            file_path,
            os.path.join(os.getcwd(), file_path),
            os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'RecipientsTemplate.xlsx'),
            os.path.join('D:', 'zkme-autotest', 'zkme_auto_test', 'data', 'RecipientsTemplate.xlsx'),
        ]
        print("尝试的路径:")
        for p in possible_paths:
            abs_p = os.path.abspath(p)
            exists = os.path.exists(abs_p)
            print(f"  {'✅' if exists else '❌'} {abs_p}")
            if exists:
                abs_file_path = abs_p
                break
        else:
            raise FileNotFoundError(f"在所有可能路径中都找不到文件: RecipientsTemplate.xlsx")
    
    print(f"✅ 使用文件路径: {abs_file_path}")
    file_path = abs_file_path
    
    # 生成或使用指定的token ID
    if token_id is None:
        token_id = generate_token_id()
    
    # 构建完整的接口URL  
    base_url = get_yaml_config('dashboard', 'token_file_recipient_import')
    url = f"{base_url}/{token_id}"
    print(f"文件上传URL: {url}")
    
    # 准备文件上传参数
    files = [
        ('files', ('RecipientsTemplate.xlsx', open(file_path, 'rb'),
                   'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'))
    ]
    
    # 使用新的文件上传函数
    result = post_ds_file(url, files=files, data={}, version=version)
    return result, token_id


def token_statistics_plan_overview(token_id: str, version: str = 'adv'):
    """
    Token统计计划概览接口
    :param token_id: 必须与文件导入接口使用相同的token ID
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: 响应结果
    """
    # 构建完整的接口URL
    base_url = get_yaml_config('dashboard', 'token_statistics_plan_overview')
    url = f"{base_url}/{token_id}"
    
    # 使用GET请求
    return get_ds(url, parameters=None, version=version)


def token_apijson_get_recipients(plan_id: str, page: int = 0, count: int = 100, version: str = 'adv'):
    """
    Token APIJSON GET接口 - 查询收件人列表
    :param plan_id: 必须与其他接口使用相同的token ID (plan_id)
    :param page: 页码，默认0
    :param count: 每页数量，默认100
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: 响应结果
    """
    # 构建查询参数
    payload = {
        "[]": {
            "page": page,
            "count": count,
            "query": 2,
            "TdRecipient": {
                "plan_id": plan_id,
                "@order": "created_at-"
            }
        }
    }
    
    # 使用POST请求（根据curl命令，这实际上是POST请求，不是GET）
    url = get_yaml_config('dashboard', 'apijson_get')
    return post_ds(url, payload, version)


def token_apijson_put_distribution_plan(plan_id: str, plan_internal_id: str, amount: int, version: str = 'adv'):
    """
    Token APIJSON PUT接口 - 更新分发计划
    :param plan_id: 必须与其他接口使用相同的token ID (plan_id)
    :param plan_internal_id: 内部计划ID
    :param amount: 分发数量
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: 响应结果
    """
    # 构建更新参数
    payload = {
        "TdTokenDistributionPlan": {
            "id": plan_internal_id,
            "plan_id": plan_id,
            "amount": amount
        }
    }
    
    # 使用现有的PUT接口配置
    url = get_yaml_config('dashboard', 'apijson_put')
    return post_ds(url, payload, version)


def token_file_workflow(file_path: str = None, version: str = 'adv'):
    """
    完整的Token文件工作流：先导入文件，然后获取统计概览
    :param file_path: 文件路径，如果为None则使用默认路径
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: (导入结果, 统计结果, token_id)
    """
    # 步骤1：导入文件
    import_result, token_id = token_file_recipient_import(file_path, version)
    assert import_result.get('code') == 200, f"文件上传接口失败: {import_result}"
    
    # 步骤2：获取统计概览（使用相同的token_id）
    statistics_result = token_statistics_plan_overview(token_id, version)
    assert statistics_result.get('code') == 200, f"统计概览接口失败: {statistics_result}"
    
    return import_result, statistics_result, token_id


def token_file_upload(file_path: str = None, version: str = 'adv'):
    """
    Token图片文件上传接口
    :param file_path: 图片文件路径，如果为None则使用默认路径 (token_img.png)
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: 接口响应结果
    """
    if file_path is None:
        # 使用默认的图片文件路径
        file_path = get_default_image_path()
        print(f"📁 使用默认图片路径: {file_path}")
    else:
        print(f"📁 使用指定图片路径: {file_path}")

    # 转换为绝对路径并检查文件是否存在
    abs_file_path = os.path.abspath(file_path)
    if not os.path.exists(abs_file_path):
        print(f"❌ 图片文件不存在: {abs_file_path}")
        # 尝试查找可能的路径
        possible_paths = [
            file_path,
            os.path.join(os.getcwd(), file_path),
            os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'token_img.png'),
            os.path.join('D:', 'zkme-autotest', 'zkme_auto_test', 'data', 'token_img.png'),
        ]
        print("尝试的图片路径:")
        for p in possible_paths:
            abs_p = os.path.abspath(p)
            exists = os.path.exists(abs_p)
            print(f"  {'✅' if exists else '❌'} {abs_p}")
            if exists:
                file_path = abs_p
                print(f"✅ 找到图片文件: {file_path}")
                break
        else:
            raise FileNotFoundError(f"未找到图片文件: {file_path}")

    # 构建完整的接口URL
    base_url = get_yaml_config('dashboard', 'token_file_upload')
    url = base_url

    # 准备文件上传参数
    files = [
        ('file', ('token_img.png', open(file_path, 'rb'), 'image/png'))
    ]

    # 调用文件上传接口
    result = post_ds_file(url, files=files, data={}, version=version)
    
    # 关闭文件句柄
    files[0][1][1].close()
    
    print(f"图片上传接口响应: {result}")
    return result


def get_default_image_path():
    """获取默认的图片文件路径"""
    return os.path.join('zkme_auto_test', 'data', 'token_img.png')


def token_file_download_url(file_path: str, expire_hours: int = 8760, version: str = 'adv'):
    """
    Token文件下载URL获取接口
    :param file_path: 文件路径（从上传接口返回的filePath）
    :param expire_hours: 过期时间（小时），默认8760小时（1年）
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: 接口响应结果
    """
    print(f"🔗 开始获取文件下载URL")
    print(f"📁 文件路径: {file_path}")
    print(f"⏰ 过期时间: {expire_hours} 小时")
    
    # 构建请求payload
    payload = {
        "filePath": file_path,
        "expireHours": expire_hours
    }
    
    # 构建完整的接口URL
    url = get_yaml_config('dashboard', 'token_file_download_url')
    
    # 调用接口
    result = post_ds(url, payload, version)
    
    print(f"下载URL接口响应: {result}")
    return result


def token_complete_workflow(plan_id: str, file_path: str = None, plan_internal_id: str = None, amount: int = 6, version: str = 'adv'):
    """
    完整的Token文件处理工作流：包含所有4个接口
    :param plan_id: 计划ID，用于后续接口调用（必需参数）
    :param file_path: 文件路径，如果为None则使用默认路径
    :param plan_internal_id: 内部计划ID，如果为None则自动生成时间戳ID
    :param amount: 分发数量，默认6
    :param version: 版本类型 ('adv', 'std', 'spl')
    :return: dict包含所有接口的结果和相关ID
    """
    import time

    # 生成内部计划ID（如果未提供）
    if plan_internal_id is None:
        plan_internal_id = str(int(time.time() * 1000))  # 使用毫秒时间戳

    # 步骤1：导入文件（使用传入的plan_id作为token_id）
    import_result, token_id = token_file_recipient_import(file_path, version, token_id=plan_id)
    assert import_result.get('code') == 80000000, f"文件上传接口失败: {import_result}"
    print(f"文件上传成功，使用的token_id: {token_id} (来自plan_id)")

    # 步骤2：获取统计概览（使用相同的token_id）
    statistics_result = token_statistics_plan_overview(token_id, version)
    assert statistics_result.get('code') == 80000000, f"统计概览接口失败: {statistics_result}"

    # 步骤3：更新分发计划（使用传入的plan_id）
    distribution_result = token_apijson_put_distribution_plan(plan_id, plan_internal_id, amount, version)
    assert distribution_result.get('code') == 200, f"更新分发计划接口失败: {distribution_result}"

    # 步骤4：查询收件人列表（使用传入的plan_id）
    recipients_result = token_apijson_get_recipients(plan_id, version=version)
    assert recipients_result.get('code') == 200, f"查询收件人列表接口失败: {recipients_result}"

    return {
        'token_id': token_id,  # 文件上传生成的token_id
        'plan_id': plan_id,  # 传入的计划ID
        'plan_internal_id': plan_internal_id,
        'import_result': import_result,
        'statistics_result': statistics_result,
        'recipients_result': recipients_result,
        'distribution_result': distribution_result
    }