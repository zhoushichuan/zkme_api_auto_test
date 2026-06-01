

from datetime import time
from time import sleep

import allure
import pytest

from api.dashboard.create_kyc_program_standard import create_kyc_program_standard
from api.dashboard.create_kyc_program import query_user_kyc_list, update_status, query_kyc_info, check_questions, \
    update_status_std
from common.handle_ini import get_conf, set_conf
from common.handle_mysql import HandleMysql
from common.http_utils import post_ds

class TestCreateKycProgramStd():
    new_chain_name = get_conf('new_blockchain', 'chain_name', 'blockchain_config')
    # @pytest.mark.parametrize('new_chain_name,mch_no', [(get_conf('new_blockchain', 'chain_name', 'blockchain_config'),
    #                                                     get_conf('mch_info', 'mch_no_std', 'blockchain_config'))])
    @allure.title('选择新链，创建方案')
    def test_std_new_chain_create_kyc_program(self):
        mch_no = get_conf('mch_info', 'mch_no_std', 'blockchain_config')

        # 创建新的方案
        r1 = create_kyc_program_standard(self.new_chain_name)
        kycprogramid = r1['res']['data'].get('programId')
        programname = r1.get('programname')
        kyc_property_id = r1.get('kyc_property_id')

        # 获取方案的状态
        r2 = query_user_kyc_list(programname,'std')
        status = ''
        for pro_obj in r2['data']['list']:
            if pro_obj.get('kycProgramId') == kycprogramid and pro_obj.get('programName') == programname:
                status = pro_obj.get('status')
                break
            else:
                continue
        # 校验数据库表
        # 1.校验admin_kyc_value_info表
        sql1 = f"select  * from  zkme.admin_kyc_value_info where kyc_program_id ='{kycprogramid}';"
        kyc_value_info = HandleMysql('test', 'zkme').query_sql(sql1)
        kyc_property_ids = []
        for item in kyc_value_info:
            kyc_property_ids.append(item.get('kyc_property_id'))
        # 排序
        kyc_property_ids.sort()
        # 2.校验admin_kyc_program_info表
        sql2 = f"select highest_level_id ,category ,status  from zkme.admin_kyc_program_info where mch_no ='{get_conf('mch_info', 'mch_no_std', 'blockchain_config')}' and kyc_program_id ='{kycprogramid}';"
        kyc_program_info_list = HandleMysql('test', 'zkme').query_sql(sql2)
        kyc_program_info_dict = kyc_program_info_list[0]

        # 3.校验admin_kyc_operation_log表
        sql3 = f"select * from zkme.admin_kyc_operation_log where kyc_program_id ='{kycprogramid}' and status =2;"
        admin_kyc_operation_log = HandleMysql('test', 'zkme').query_sql(sql3)
        # 4.校验mch_country_info表
        sql5 = f"select * from zkme.mch_country_info where mch_no ='{mch_no}' and kyc_program_id ='{kycprogramid}';"
        mch_country_info = HandleMysql('test', 'zkme').query_sql(sql5)
        mch_country_list = []
        support_documents_list = []
        for country in mch_country_info:
            mch_country_list.append(country.get('country_id'))
            support_documents_list.append(country.get('support_documents'))
        # 5.校验mch_location_info表
        sleep(1)
        sql6 = f"select * from zkme.mch_location_info where mch_no ='{mch_no}' and kyc_program_id ='{kycprogramid}';"
        mch_location_info = HandleMysql('test', 'zkme').query_sql(sql6)
        country_id_str = mch_location_info[0].get('country_id_list')
        country_id_list = country_id_str.split(',')
        # 断言
        assert r1['res']['code'] == 80000000 and r1['res']['data'].get('programId')
        assert status == '2'
        assert kyc_property_id == kyc_property_ids
        assert kyc_program_info_dict == {'highest_level_id': 5, 'category': 2, 'status': 2}
        assert len(admin_kyc_operation_log) == 1
        assert len(mch_country_list) == 249 and len(support_documents_list) == 249
        assert len(country_id_list) == 249

    @pytest.mark.parametrize('new_chain_name', [get_conf('new_blockchain', 'chain_name', 'blockchain_config')])
    @allure.title('新链创建方案后，应用')
    def test_std_new_chain_create_kyc_program_apply(self, new_chain_name):
        # 创建新的方案
        r1 = create_kyc_program_standard(new_chain_name)
        status = ''
        kycprogramid = None
        programname = None
        if r1['res']['code'] == 80000000 and r1['res']['msg'] == 'success':
            kycprogramid = r1['res']['data'].get('programId')
            programname = r1.get('programname')
            print('programId==>', kycprogramid)
            r2 = query_user_kyc_list(programname,'std')
            for pro_obj in r2['data']['list']:
                if pro_obj.get('kycProgramId') == kycprogramid and pro_obj.get('programName') == programname:
                    status = pro_obj.get('status')
                    break
                else:
                    continue
        # 断言状态为created
        assert status == '2'
        # 应用方案
        r = update_status_std('one','std')
        status1 = ''
        if r['code'] == 80000000 and r['msg'] == 'success':
            # 获取方案的状态
            r2 = query_user_kyc_list(programname,'std')
            status1 = ''
            for pro_obj in r2['data']['list']:
                if pro_obj.get('kycProgramId') == kycprogramid and pro_obj.get('programName') == programname:
                    status1 = pro_obj.get('status')
                    break
                else:
                    continue
        else:
            pass
        if status1 == '1':
            # 把kycprogramid写到配置文件
            set_conf('program_info_std', 'programid_one_chain_apply', kycprogramid, 'blockchain_config')
        mch_no = get_conf('mch_info', 'mch_no_std', 'blockchain_config')
        # 1.校验admin_kyc_program_info表
        sql1 = f"select highest_level_id ,category ,status  from zkme.admin_kyc_program_info where mch_no ='{mch_no}' and kyc_program_id ='{kycprogramid}';"
        kyc_program_info_list = HandleMysql('test', 'zkme').query_sql(sql1)
        kyc_program_info_dict = kyc_program_info_list[0]
        # 2.校验admin_kyc_operation_log表
        sql2 = f"select * from zkme.admin_kyc_operation_log where kyc_program_id ='{kycprogramid}' and status =1;"
        admin_kyc_operation_log = HandleMysql('test', 'zkme').query_sql(sql2)
        # 3.校验mch_verify_contract表
        sql3 = f"select * from zkme.mch_verify_contract where mch_no ='{mch_no}' and kyc_program_id ='{kycprogramid}';"
        mch_verify_contract_statuts = 0
        for i in range(30):
            mch_verify_contract = HandleMysql('test', 'zkme').query_sql(sql3)
            if mch_verify_contract:
                mch_verify_contract_statuts = mch_verify_contract[0].get('status')
                break
            else:
                sleep(1)
                continue
        # mch_verify_contract = HandleMysql('test', 'zkme').query_sql(sql3)
        # mch_verify_contract_statuts = mch_verify_contract[0].get('status')
        # print('mch_verify_contract:',mch_verify_contract,type(mch_verify_contract))
        # 4.校验sys_admin_contract_transaction_record

        assert status1 == '1'
        assert kyc_program_info_dict == {'highest_level_id': 5, 'category': 2, 'status': 1}
        assert len(admin_kyc_operation_log) == 1
        assert mch_verify_contract_statuts == 1

    @allure.title('选择所有链（包含新链），创建方案')
    def test_std_all_chain_create_kyc_program(self):
        # 创建新的方案
        r1 = create_kyc_program_standard()
        kycprogramid = r1['res']['data'].get('programId')
        programname = r1.get('programname')
        # kyc_property_id = r1.get('kyc_property_id')
        # 获取方案的状态
        r2 = query_user_kyc_list(programname,'std')
        status = ''
        for pro_obj in r2['data']['list']:
            if pro_obj.get('kycProgramId') == kycprogramid and pro_obj.get('programName') == programname:
                status = pro_obj.get('status')
                break
            else:
                continue

        assert r1['res']['code'] == 80000000 and r1['res']['data'].get('programId')
        assert status == '2'

    @allure.title('只包含新链的方案详情页，主网或测试网包含新链')
    # @pytest.mark.parametrize('programid,programname',
    #                          [(get_conf('program_info','programid_one_chain','blockchain_config'),get_conf('program_info','programname_one_chain','blockchain_config')),
    #                           (get_conf('program_info','programid_all_chain','blockchain_config'),get_conf('program_info','programname_all_chain','blockchain_config'))])
    def test_std_program_detail_page_contain_new_chain(self):
        # 获取program_id
        programid = get_conf('program_info_std', 'programid_one_chain', 'blockchain_config')
        programname = get_conf('program_info_std', 'programname_one_chain', 'blockchain_config')
        print('programname==', programname)
        print('programid===', programid)
        res = query_user_kyc_list(programname,'std')
        program_id = None
        for program_obj in res['data']['list']:
            if program_obj.get('kycProgramId') == int(programid):
                program_id = program_obj.get('id')
                print('program_id==', program_id)
                break
            else:
                continue
        # 请求接口
        chain_name = get_conf('new_blockchain', 'chain_name', 'blockchain_config')
        sql_str = f"select id,value from  admin_kyc_property_info where value like '{chain_name}%';"
        admin_kyc_prop = HandleMysql('test', 'zkme').query_sql(sql_str)
        chain_id_value = admin_kyc_prop[0]
        chain_id_1 = chain_id_value.get('id')
        sleep(1)
        r1 = query_kyc_info(program_id,'std')
        flag = 0
        for chain_conf in r1['data']['kycList']:
            if chain_conf.get('levelName') == '1':
                for chain_obj in chain_conf.get('adminKycPropertyBoList'):
                    if flag == 0:
                        for chain_info in chain_obj.get('value'):
                            if chain_info.get('value') == chain_name:
                                flag = 1
                                chain_id_2 = chain_info.get('id')
                                isSelect = chain_info.get('isSelect')
                                break
                            else:
                                continue
                    elif flag == 1:
                        break
                    else:
                        continue
            elif flag == 1:
                break
            else:
                continue
        assert chain_id_1 == chain_id_2 and isSelect == True

    @allure.title('包含所有链的方案详情页，主网或测试网包含新链')
    # @pytest.mark.parametrize('programid,programname',
    #                          [(get_conf('program_info','programid_one_chain','blockchain_config'),get_conf('program_info','programname_one_chain','blockchain_config')),
    #                           (get_conf('program_info','programid_all_chain','blockchain_config'),get_conf('program_info','programname_all_chain','blockchain_config'))])
    def test_std_program_detail_page_contain_all_chain(self):
        # 获取program_id
        programid = get_conf('program_info_std', 'programid_all_chain', 'blockchain_config')
        programname = get_conf('program_info_std', 'programname_all_chain', 'blockchain_config')
        print('programname==', programname)
        print('programid===', programid)
        res = query_user_kyc_list(programname,'std')
        program_id = None
        for program_obj in res['data']['list']:
            if program_obj.get('kycProgramId') == int(programid):
                program_id = program_obj.get('id')
                print('program_id==', program_id)
                break
            else:
                continue
        # 请求接口
        chain_name = get_conf('new_blockchain', 'chain_name', 'blockchain_config')
        sql_str = f"select id,value from  admin_kyc_property_info where value like '{chain_name}%';"
        admin_kyc_prop = HandleMysql('test', 'zkme').query_sql(sql_str)
        chain_id_value = admin_kyc_prop[0]
        chain_id_1 = chain_id_value.get('id')
        sleep(1)
        r1 = query_kyc_info(program_id,'std')
        flag = 0
        for chain_conf in r1['data']['kycList']:
            if chain_conf.get('levelName') == '1':
                for chain_obj in chain_conf.get('adminKycPropertyBoList'):
                    if flag == 0:
                        for chain_info in chain_obj.get('value'):
                            if chain_info.get('value') == chain_name:
                                flag = 1
                                chain_id_2 = chain_info.get('id')
                                isSelect = chain_info.get('isSelect')
                                break
                            else:
                                continue
                    elif flag == 1:
                        break
                    else:
                        continue
            elif flag == 1:
                break
            else:
                continue
        assert chain_id_1 == chain_id_2 and isSelect == True

    @allure.title('查看问题集上链')
    # @pytest.mark.parametrize('kyc_program_id',
    #                          [get_conf('program_info','programid_one_chain_apply','blockchain_config')])
    def test_check_questions_not_in_blockchain(self):
        # 查询数据库获取hash
        kyc_program_id = get_conf('program_info_std', 'programid_one_chain_apply', 'blockchain_config')
        program_age = get_conf('program_info_std', 'one_chain_age', 'blockchain_config')
        age_hash_sql = f'select a.kyc_verify_property,a.value,b.hash_key  from zkme.admin_kyc_property_info a left join zkme.app_kyc_property_info_link_circuit_operator b on a.id =b.kyc_property_info_id where a.value ={program_age};'
        age_hash = HandleMysql('test', 'zkme').query_sql(age_hash_sql)
        age_hash_value = age_hash[0].get('hash_key')
        print('age_hash_value', age_hash_value)
        # 调用接口获取链上问题集
        sleep(1)
        res = check_questions(kyc_program_id,'std')
        age_hash_list = res['data']
        print('age_hash_list', age_hash_list)
        assert None in age_hash_list