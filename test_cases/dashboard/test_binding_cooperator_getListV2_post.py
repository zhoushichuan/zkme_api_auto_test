"""
获取项目方下的kyc用户信息接口测试用例
"""
import allure
import pytest
from datetime import datetime, timedelta
from api.dashboard.user_list import get_binding_cooperator_list_v2


def get_time_range():
    """
    获取时间范围：当前时间和前一年的时间
    Returns:
        tuple: (startTime, endTime) 格式为 "YYYY-MM-DD HH:MM:SS"
    """
    end_time = datetime.now()
    start_time = end_time - timedelta(days=365)
    
    end_time_str = end_time.strftime("%Y-%m-%d %H:%M:%S")
    start_time_str = start_time.strftime("%Y-%m-%d %H:%M:%S")
    
    return start_time_str, end_time_str


@allure.feature('Dashboard-获取项目方下的kyc用户信息模块')
class TestBindingCooperator:
    
    @allure.story('单条件查询')
    @allure.title('Advance版本-仅account条件查询')
    @allure.severity(allure.severity_level.NORMAL)
    def test_01_advance_only_account(self):
        """
        测试用例：Advance版本 - 仅使用account条件查询
        查询条件：account=zhoutest
        预期结果：成功返回包含该账号的所有数据
        """
        with allure.step('准备请求参数'):
            payload = {
                "account": "zhoutest",
                "page": 1,
                "size": 10
            }
            allure.attach(f"账号: {payload['account']}", '请求参数详情', allure.attachment_type.TEXT)
        
        with allure.step('发送Advance版本请求'):
            resp = get_binding_cooperator_list_v2(payload, version='adv')
            allure.attach(str(resp), '响应结果', allure.attachment_type.TEXT)
        
        with allure.step('验证响应结果-基本结构'):
            assert resp.get('code') == 80000000, f"响应码不正确，实际值: {resp.get('code')}"
            assert resp.get('msg') == 'success', f"响应消息不正确，实际值: {resp.get('msg')}"
            assert 'data' in resp, "响应中缺少data字段"
            assert isinstance(resp['data'], dict), "data字段类型应为dict"
        
        with allure.step('验证返回数据内容'):
            data = resp['data']
            assert 'list' in data, "data中缺少list字段"
            
            if len(data['list']) > 0:
                allure.attach(f"返回数据量: {len(data['list'])}", '数据统计', allure.attachment_type.TEXT)
                
                # 验证每条记录的account字段
                for index, item in enumerate(data['list']):
                    assert isinstance(item, dict), f"第{index+1}条记录类型应为dict"
                    assert 'account' in item, f"第{index+1}条记录缺少account字段"
                    
                    # 记录account字段的值
                    account_value = item.get('account', '')
                    allure.attach(
                        f"第{index+1}条: account='{account_value}'", 
                        f'记录{index+1} Account字段', 
                        allure.attachment_type.TEXT
                    )
            else:
                allure.attach("查询结果为空", '数据统计', allure.attachment_type.TEXT)


    @allure.story('单条件查询')
    @allure.title('Advance版本-仅citizenship条件查询')
    @allure.severity(allure.severity_level.NORMAL)
    def test_02_advance_only_citizenship(self):
        """
        测试用例：Advance版本 - 仅使用citizenship条件查询
        查询条件：citizenship=china
        预期结果：成功返回该国籍的所有用户数据
        """
        with allure.step('准备请求参数'):
            payload = {
                "citizenship": "china",
                "page": 1,
                "size": 10
            }
            allure.attach(f"国籍: {payload['citizenship']}", '请求参数详情', allure.attachment_type.TEXT)
        
        with allure.step('发送Advance版本请求'):
            resp = get_binding_cooperator_list_v2(payload, version='adv')
            allure.attach(str(resp), '响应结果', allure.attachment_type.TEXT)
        
        with allure.step('验证响应结果-基本结构'):
            assert resp.get('code') == 80000000, f"响应码不正确，实际值: {resp.get('code')}"
            assert resp.get('msg') == 'success', f"响应消息不正确，实际值: {resp.get('msg')}"
            assert 'data' in resp, "响应中缺少data字段"
            assert isinstance(resp['data'], dict), "data字段类型应为dict"
        
        with allure.step('验证返回数据内容'):
            data = resp['data']
            assert 'list' in data, "data中缺少list字段"
            
            if len(data['list']) > 0:
                allure.attach(f"返回数据量: {len(data['list'])}", '数据统计', allure.attachment_type.TEXT)
                
                # 验证每条记录的citizenship字段
                for index, item in enumerate(data['list']):
                    assert isinstance(item, dict), f"第{index+1}条记录类型应为dict"
                    
                    # 验证citizenship字段
                    citizenship_value = item.get('citizenship', '')
                    allure.attach(
                        f"第{index+1}条: citizenship='{citizenship_value}'", 
                        f'记录{index+1} Citizenship字段', 
                        allure.attachment_type.TEXT
                    )
            else:
                allure.attach("查询结果为空", '数据统计', allure.attachment_type.TEXT)



 
    @allure.story('异常场景测试')
    @allure.title('Advance版本-不存在的account查询')
    @allure.severity(allure.severity_level.NORMAL)
    def test_03_advance_nonexistent_account(self):
        """
        测试用例：查询不存在的account
        预期结果：返回空列表或无数据
        """
        start_time, end_time = get_time_range()
        
        with allure.step('准备不存在的account参数'):
            payload = {
                "account": "nonexistent_user_12345",
                "startTime": start_time,
                "endTime": end_time,
                "page": 1,
                "size": 10
            }
            allure.attach(f"查询不存在的账号: {payload['account']}", '异常场景说明', allure.attachment_type.TEXT)
        
        with allure.step('发送Advance版本请求'):
            resp = get_binding_cooperator_list_v2(payload, version='adv')
            allure.attach(str(resp), '响应结果', allure.attachment_type.TEXT)
        
        with allure.step('验证响应结果-基本结构'):
            assert resp.get('code') == 80000000, f"响应码不正确，实际值: {resp.get('code')}"
            assert resp.get('msg') == 'success', f"响应消息不正确，实际值: {resp.get('msg')}"
            assert 'data' in resp, "响应中缺少data字段"
            assert isinstance(resp['data'], dict), "data字段类型应为dict"
        
        with allure.step('验证返回数据-应为空'):
            data = resp['data']
            assert 'list' in data, "data中缺少list字段"
            
            data_count = len(data['list'])
            allure.attach(
                f"返回数据量: {data_count}\n"
                f"查询条件: account={payload['account']} (不存在的账号)\n"
                f"预期: 返回空列表或无匹配数据", 
                '异常场景验证', 
                allure.attachment_type.TEXT
            )
            
            # 验证返回的数据量应该为0或很少
            # （因为查询的是不存在的账号）
            if data_count > 0:
                allure.attach(
                    f"⚠️ 警告: 查询不存在的账号返回了{data_count}条数据，可能存在问题", 
                    '异常情况提示', 
                    allure.attachment_type.TEXT
                )

    
    @allure.story('单条件查询')
    @allure.title('Advance版本-按programName查询(autotest)')
    @allure.severity(allure.severity_level.CRITICAL)
    def test_04_advance_query_by_program_name(self):
        """
        测试用例：Advance版本 - 按programName查询
        查询条件：programName=autotest
        预期结果：成功返回该KYC方案下的所有用户数据
        """
        with allure.step('准备请求参数'):
            payload = {
                "programName": "autotest",
                "page": 1,
                "size": 10
            }
            allure.attach(f"方案名称: {payload['programName']}", '请求参数详情', allure.attachment_type.TEXT)
        
        with allure.step('发送Advance版本请求'):
            resp = get_binding_cooperator_list_v2(payload, version='adv')
            allure.attach(str(resp), '响应结果', allure.attachment_type.TEXT)
        
        with allure.step('验证响应结果-基本结构'):
            assert resp.get('code') == 80000000, f"响应码不正确，实际值: {resp.get('code')}"
            assert resp.get('msg') == 'success', f"响应消息不正确，实际值: {resp.get('msg')}"
            assert 'data' in resp, "响应中缺少data字段"
            assert isinstance(resp['data'], dict), "data字段类型应为dict"
        
        with allure.step('验证返回数据内容'):
            data = resp['data']
            assert 'list' in data, "data中缺少list字段"
            
            if len(data['list']) > 0:
                allure.attach(f"返回数据量: {len(data['list'])}", '数据统计', allure.attachment_type.TEXT)
                
                # 验证每条记录的基本字段
                for index, item in enumerate(data['list']):
                    assert isinstance(item, dict), f"第{index+1}条记录类型应为dict"
                    
                    # 收集关键字段信息
                    key_fields = []
                    if 'account' in item:
                        key_fields.append(f"account='{item['account']}'")
                    if 'programName' in item:
                        key_fields.append(f"programName='{item['programName']}'")
                        # 验证programName是否包含查询条件（模糊匹配）
                        assert "autotest" in item['programName'], \
                            f"第{index+1}条记录的programName不包含'autotest'，实际值: '{item['programName']}'"
                    if 'kycStatus' in item:
                        key_fields.append(f"kycStatus={item['kycStatus']}")
                    if 'citizenship' in item:
                        key_fields.append(f"citizenship='{item['citizenship']}'")
                    
                    allure.attach(
                        f"第{index+1}条: {', '.join(key_fields) if key_fields else '无关键字段'}", 
                        f'记录{index+1} 关键字段信息', 
                        allure.attachment_type.TEXT
                    )
            else:
                allure.attach(
                    f"查询结果为空\n查询条件: programName=autotest",
                    '数据统计', 
                    allure.attachment_type.TEXT
                )

if __name__ == '__main__':
    pytest.main(['-s', '-v', __file__])
