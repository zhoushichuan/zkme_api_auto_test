import allure
import pytest

from common.handle_ini import get_conf
from common.handle_mysql import HandleMysql
from common.random_email import generate_random_email
from common.support_new_blockchain import generate_contract_name


class TestBlockchainConfigTable():
    '''校验区块链配置表数据'''
    @allure.title('扩链-校验区块链配置表数据')
    @pytest.mark.parametrize('chain_name,support_contract_version,chain_id,support_server,network_type',
                             [(get_conf('new_blockchain','chain_name','blockchain_config'),
                             get_conf('new_blockchain','support_contract_version','blockchain_config'),
                             get_conf('new_blockchain','chain_id','blockchain_config'),
                             get_conf('new_blockchain','support_server','blockchain_config'),
                            get_conf('new_blockchain','network_type','blockchain_config'))])
    def test_blockchain_config_table_data(self,chain_name,support_contract_version,chain_id,support_server,network_type):
        #1.开始校验admin_kyc_property_info表
        sql_str = f"select kyc_level_id,`type`,status,`order`,`level` from  admin_kyc_property_info where value ='{chain_name}' and `level`  ={support_contract_version};"
        admin_kyc_prop = HandleMysql('test','zkme').query_sql(sql_str)
        print('admin_kyc_prop==>',admin_kyc_prop)
        kyc_level_id = admin_kyc_prop[0].get('kyc_level_id')
        type =admin_kyc_prop[0].get('type')
        status = admin_kyc_prop[0].get('status')
        order = admin_kyc_prop[0].get('order')
        level = admin_kyc_prop[0].get('level')
        assert kyc_level_id==1 and type==0 and order ==0 and status==3 and level==int(support_contract_version)
        #2.开始校验app_blockchain_info表
        sql_str1 = f"select id,assets_contract_name,verify_contract_name,config_contract_name,show_api,show_popupapi,show_webapi,network_type,status from app_blockchain_info where chain_id ='{chain_id}' and chain_name ='{chain_name}';"
        blockchain_info = HandleMysql('test','zkme').query_sql(sql_str1)
        blockchain_info_dict = blockchain_info[0]
        # print('blockchain_info_dict==>',blockchain_info_dict)
        app_blockchain_info_id = blockchain_info[0].get('id')
        del blockchain_info_dict['id']
        #对字典进行排序
        blockchain_query_info_sort = dict(sorted(blockchain_info_dict.items()))
        #读取区块链的配置信息
        blockchain_config = {'show_api':0,'show_popupapi':0,'show_webapi':0,'status':0,'network_type':int(network_type)}
        #读取合约配置信息
        contract_name = generate_contract_name(chain_name)
        blockchain_config['assets_contract_name'] = contract_name.get('assets_contract_name')
        blockchain_config['verify_contract_name'] = contract_name.get('verify_contract_name')
        blockchain_config['config_contract_name'] = contract_name.get('config_contract_name')
        #读取支持的api配置
        print('support_server==================================>',support_server)
        if ',' in support_server:
            support_server1 = str(support_server).split(',')
            for s in support_server1:
                key = 'show_'+s
                blockchain_config[key] = 1
        else:
            key = 'show_' + str(support_server)
            blockchain_config[key] = 1
            support_server1 = [support_server]

        #对字典进行排序
        blockchain_config_sort = dict(sorted(blockchain_config.items()))
        print('blockchain_config_sort==>',blockchain_config_sort)
        print('blockchain_query_info_sort==>',blockchain_query_info_sort)
        assert blockchain_query_info_sort == blockchain_config_sort
        #3.开始server_contract_config表进行校验
        #查询数据库获取配置
        sql_str2 = f"select server_name ,contract_name,blockchain_info_id,operator_type,contract_version ,status  from zkme.server_contract_config where blockchain_info_id={app_blockchain_info_id};"
        server_contract_config = HandleMysql('test','zkme').query_sql(sql_str2)
        #对结果进行排序
        ser_conf_dict = {}
        for server_conf in server_contract_config:
            server_conf_sort = dict(sorted(server_conf.items()))
            if server_conf['server_name']=='popup' and server_conf['contract_name'].split('_')[1]=='assets':
                ser_conf_dict['popup_assets'] = server_conf_sort
            elif server_conf['server_name']=='popup' and server_conf['contract_name'].split('_')[1]=='verify':
                ser_conf_dict['popup_verify'] = server_conf_sort
            elif server_conf['server_name']=='webapi':
                ser_conf_dict['webapi_assets'] = server_conf_sort
            else:
                ser_conf_dict['api_assets'] = server_conf_sort
        print('ser_conf_dict==>',ser_conf_dict)
        #读取配置
        dict_read = {}
        print('support_server=====>',support_server)

        for s1 in support_server1:
            if s1 in 'popupapi':
                s1_name = 'popup'
                dic_serv_conf1 = {'server_name': s1_name, 'contract_name':blockchain_config['assets_contract_name'],'operator_type':'mintSbt','contract_version':1,'status':1,'blockchain_info_id':app_blockchain_info_id}
                dic_serv_conf2 = {'server_name': s1_name, 'contract_name':blockchain_config['verify_contract_name'],'operator_type':'confirm','contract_version':1,'status':1,'blockchain_info_id':app_blockchain_info_id}
                dic_serv_conf1_sort = dict(sorted(dic_serv_conf1.items()))
                dic_serv_conf2_sort = dict(sorted(dic_serv_conf2.items()))
                dict_read['popup_assets'] = dic_serv_conf1_sort
                dict_read['popup_verify'] = dic_serv_conf2_sort
            else:
                dic_serv_conf1 = {'server_name': s1,'contract_name': blockchain_config['assets_contract_name'],'operator_type': 'mintSbt', 'contract_version': 1, 'status': 1,'blockchain_info_id':app_blockchain_info_id}
                dic_serv_conf1_sort = dict(sorted(dic_serv_conf1.items()))
                if s1 == 'webapi':
                    dict_read['webapi_assets'] = dic_serv_conf1_sort

                else:
                    dict_read['api_assets'] = dic_serv_conf1_sort

        #断言
        print('dict_read==>',dict_read)
        assert ser_conf_dict == dict_read











