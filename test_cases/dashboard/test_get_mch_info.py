"""
/zkseradmin/api/mchInfo/info 接口测试用例
测试获取商户信息接口
"""
import allure
import pytest

from api.dashboard.user_list import get_mch_info


class TestGetMchInfo:
    """商户信息接口测试类"""
    
    @allure.title('获取advance版本商户信息成功')
    def test_get_mch_info_advance(self):
        """测试获取advance版本商户信息"""
        # 调用接口
        res = get_mch_info(version='adv')
        
        # 断言：验证返回状态码
        assert res['code'] == 80000000, f"期望code为80000000，实际为{res.get('code')}"
        
        # 断言：验证msg
        assert res['msg'] == 'success', f"期望msg为success，实际为{res.get('msg')}"
        
        # 断言：验证data字段存在
        assert 'data' in res, "返回数据中缺少data字段"
        
        data = res['data']
        
        # 断言：验证必需字段存在
        assert 'mchNo' in data, "商户信息中缺少mchNo字段"
        assert 'level' in data, "商户信息中缺少level字段"
        assert 'isNoMint' in data, "商户信息中缺少isNoMint字段"
        
        print(f"\n✅ advance版本商户信息获取成功:")
        print(f"  - 商户编号: {data.get('mchNo')}")
        print(f"  - 商户等级: {data.get('level')}")
        print(f"  - 禁止Mint白名单: {data.get('isNoMint')}")
    
    @allure.title('获取standard版本商户信息成功')
    def test_get_mch_info_standard(self):
        """测试获取standard版本商户信息"""
        # 调用接口
        res = get_mch_info(version='std')
        
        # 断言：验证返回状态码
        assert res['code'] == 80000000, f"期望code为80000000，实际为{res.get('code')}"
        
        # 断言：验证msg
        assert res['msg'] == 'success', f"期望msg为success，实际为{res.get('msg')}"
        
        # 断言：验证data字段存在
        assert 'data' in res, "返回数据中缺少data字段"
        
        data = res['data']
        
        # 断言：验证必需字段存在
        assert 'mchNo' in data, "商户信息中缺少mchNo字段"
        assert 'level' in data, "商户信息中缺少level字段"
        assert 'isNoMint' in data, "商户信息中缺少isNoMint字段"
        
        print(f"\n✅ standard版本商户信息获取成功:")
        print(f"  - 商户编号: {data.get('mchNo')}")
        print(f"  - 商户等级: {data.get('level')}")
        print(f"  - 禁止Mint白名单: {data.get('isNoMint')}")
    
    @allure.title('验证商户信息返回字段完整性')
    def test_mch_info_fields(self):
        """验证商户信息接口返回的字段是否完整"""
        # 调用接口
        res = get_mch_info(version='adv')
        
        # 断言：基本验证
        assert res['code'] == 80000000
        assert 'data' in res
        
        data = res['data']
        
        # 验证关键字段
        required_fields = ['mchNo', 'level', 'isNoMint']
        missing_fields = [field for field in required_fields if field not in data]
        
        assert len(missing_fields) == 0, f"商户信息缺少以下字段: {', '.join(missing_fields)}"
        
        print(f"\n✅ 所有必需字段验证通过")


if __name__ == '__main__':
    pytest.main(['-s', '-v', __file__])
