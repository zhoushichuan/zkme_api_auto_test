import allure
import pytest

from api.dashboard.create_kyc_program import get_kyc_property_List

from common.handle_ini import get_conf
from common.handle_mysql import HandleMysql


class Test_New_Chain_Exists_Create_Scheme_Page():
    @allure.title('检查新链已存在于创建方案页')
    @pytest.mark.parametrize('chain_name',[get_conf('new_blockchain','chain_name','blockchain_config')])
    def test_new_chain_exists_create_scheme_page(self, chain_name):
    # 查数据库
        sql_str = f"select id,value from  zkme.admin_kyc_property_info where value ='{chain_name}';"
        admin_kyc_prop = HandleMysql('test', 'zkme').query_sql(sql_str)
        chain_id_value = admin_kyc_prop[0]
        print('admin_kyc_prop==>', chain_id_value)
        
        # 请求接口
        r = get_kyc_property_List()
        dict1 = {}
        
        # 🔧 使用更简洁的查找逻辑
        target_id = chain_id_value.get('id')
        
        for dic in r['data']:
            if dic.get('levelName') == '1':
                # 遍历所有adminKycPropertyBoList分组
                for group in dic['adminKycPropertyBoList']:
                    # 在每个分组的value中查找
                    for item in group['value']:
                        if item.get('id') == target_id:
                            dict1 = {'id': item.get('id'), 'value': item.get('value')}
                            break
                    if dict1:  # 找到后退出
                        break
                break
        
        print('dict1==>', dict1)
        assert chain_id_value == dict1




