"""
用户列表相关接口
包含：
1. 获取项目方下的KYC用户信息列表
2. 获取商户信息
"""
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds, get_ds


def get_binding_cooperator_list_v2(payload, version: str = 'adv'):
    """
    获取项目方下的KYC用户信息列表 V2
    
    Args:
        payload: 请求参数字典，包含以下字段：
            - account: 账号 (可选) - 用户账号，如: "zhoutest"
            - citizenship: 国籍 (可选) - 用户国籍，如: "china"
            - startTime: 开始时间 (可选) - 格式: "YYYY-MM-DD HH:MM:SS"
            - endTime: 结束时间 (可选) - 格式: "YYYY-MM-DD HH:MM:SS"
            - page: 页码 (必填) - 当前页码，从1开始
            - size: 每页数量 (必填) - 每页返回的数据条数
            - kycStatus: KYC状态 (可选) - KYC认证状态
            - blockchainId: 区块链ID (可选) - 区块链标识
            - tokenId: Token ID (可选) - Token标识
            - userId: 用户ID (可选) - 用户唯一标识
            - userWalletAddress: 用户钱包地址 (可选) - 用户的钱包地址
        version: 版本类型，默认为 'adv' (advance)
                可选值: 'adv'/'advance', 'std'/'standard', 'spl'/'simple'
    
    Returns:
        dict: 接口返回的响应数据
            {
                "code": 80000000,
                "msg": "success",
                "timestamp": 1765261429366,
                "data": {
                    "list": [...],
                    "page": 1,
                    "size": 10,
                    "pageCount": 5,
                    ...
                }
            }
    
    Example:
        >>> # 完整条件查询
        >>> from datetime import datetime, timedelta
        >>> end_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        >>> start_time = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d %H:%M:%S")
        >>> payload = {
        ...     "account": "zhoutest",
        ...     "citizenship": "china",
        ...     "startTime": start_time,
        ...     "endTime": end_time,
        ...     "page": 1,
        ...     "size": 10
        ... }
        >>> response = get_binding_cooperator_list_v2(payload, version='adv')
    """
    return post_ds(get_yaml_config('dashboard', 'binding_cooperator_getListV2'), payload, version)


def get_mch_info(version='adv'):
    """
    获取当前登录商户的信息
    调用 /zkseradmin/api/mchInfo/info 接口
    
    Args:
        version: 版本类型，默认为 'adv' (advance)
                可选值: 'adv'/'advance', 'std'/'standard', 'spl'/'simple'
    
    Returns:
        dict: 接口返回的响应数据，包含商户信息
    
    Example:
        >>> response = get_mch_info(version='adv')
        >>> print(response)
    """
    # 请求接口（GET请求，无需传参）
    res = get_ds(get_yaml_config('dashboard', 'mchInfo_info'), None, version)
    print('get_mch_info接口返回:', res)
    return res
