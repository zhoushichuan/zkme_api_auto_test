import string
import random

from api.dashboard.log_in_dashboard import login_ds
from common.block_chain.generate_aptos_wallet_address import generate_aptos_wallet_address
from common.block_chain.generate_wallet_address import generate_wallets, generate_cosmos_wallet_sei, \
    generate_cosmos_wallet_neutron, generate_wallet_for_ton,generate_wallet_for_solana
from common.handle_ini import get_conf, set_conf
from common.handle_json import write_json
from common.handle_mysql import HandleMysql
from common.handle_yaml import get_yaml_config
from common.http_utils import post_ds, get_ds
from datetime import datetime

from common.support_new_blockchain import generate_contract_name


def query_user_kyc_list(programName,version='adv'):
    '''搜索用户kyc方案'''
    #kyc列表页
    data = {"auditedUser":"","filterHighestLevel":"","hideUnapplied":0,"highestLevel":"","items":"",
            "pageReq":{"first":1,"hasNext":True,"hasPre":False,"nextPage":2,"page":1,"pageCount":2,"prePage":1,"size":10,"total":20},
            "pinCurrentApply":0,"programName":programName,"time":"0"}
    #请求接口
    r = post_ds(get_yaml_config('dashboard', 'queryUserKycList'), data,version)
    return r

def get_kyc_property_List(category=2,version='adv'):
    '''查询kyc配置列表信息'''
    #请求data
    data = {'category':category}
    #请求数据
    r = post_ds(get_yaml_config('dashboard','getKycPropertyList'),data,version)
    return r

def get_country_list(version='adv'):
    '''获取国家列表'''
    #请求接口
    res = post_ds(get_yaml_config('dashboard','getCountryList'),version)
    return res
def create_kyc_program(new_chain_name=None,program_name='autotest',age=18,geo=1):
    '''创建kyc方案'''
    #生成随机的方案名称
    # 生成一个长度为10的包含字母和数字的随机字符串
    random_string = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    program_name = program_name+random_string
    print(program_name)
    ids = []
    #组装ids
    kyc_property_info = get_kyc_property_List()
    for level in kyc_property_info['data']:
        for obj in level['adminKycPropertyBoList']:
            if obj.get('kycVerifyProperty')=='Age':
                for id_obj in obj['value']:
                    if id_obj['value'] == str(age):
                        id = id_obj.get('id')
                        ids.append(id)
                        break
                    else:
                        continue
            elif obj.get('kycVerifyProperty')=='Mainnet' or obj.get('kycVerifyProperty')=='Testnet':
                if new_chain_name in [get_conf('new_blockchain','chain_name','blockchain_config')]:
                    for id_obj in obj['value']:
                        if str(new_chain_name) in id_obj['value']:
                            id = id_obj.get('id')
                            ids.append(id)
                            break
                        else:
                            continue
                elif new_chain_name in ['more','many']:
                    for id_obj in obj['value']:
                        new_chain = get_conf('new_blockchain','chain_name','blockchain_config')
                        # print('new_chain',new_chain)
                        if str(new_chain) in id_obj['value']:
                            id = id_obj.get('id')
                            ids.append(id)
                            #添加neutron链id
                            ids.append(34)
                            #添加aptos链id
                            ids.append(33)
                            break
                        else:
                            continue
                else:
                    for id_obj in obj['value']:
                        id = id_obj.get('id')
                        ids.append(id)
            elif obj.get('kycVerifyProperty')=='Location' :
                if geo:
                    for id_obj in obj['value']:
                        id = id_obj.get('id')
                        ids.append(id)
                else:
                    pass
            else:
                for id_obj in obj['value']:
                    id = id_obj.get('id')
                    ids.append(id)
    #去掉Ethereum Goerli Testnet链
    if 20 in ids:
        ids.remove(20)
    else:
        pass
    ids.sort()
    print('ids==>',ids)
    #组装国家信息
    country_info = get_country_list()
    locationIds = []
    countryBoList = []
    for ct in country_info['data']:
        country = {}
        country['id'] = int(ct['id'])
        country['isSelect'] = 1
        country['supportDocuments'] = str(ct['supportDocuments']).split(',')
        countryBoList.append(country)
        locationIds.append(int(ct['id']))
    print('countryBoList==>',countryBoList)
    print('locationIds==>',locationIds)
    #获取当前时间的年份
    now =  datetime.now()
    cur_year = now.year
    #生成钱包地址
    wallet_address_solana = generate_wallet_for_solana()
    evm_wallet_address = generate_wallets()[0].get('address')
    sei_wallet_address = generate_cosmos_wallet_sei().get('address')
    neutron_wallet_address = generate_cosmos_wallet_neutron().get('address')
    aptos_wallet_address = generate_aptos_wallet_address().get('wallet_address')
    ton_wallet_address = generate_wallet_for_ton()


    #请求data
    data = {"ids":ids,
            "countryBoList":countryBoList,
            "programName": program_name,
            "status": 2,
            "category":2,
            "userId":cur_year,
            "locationIds":locationIds,
            "walletAddressEvm":evm_wallet_address,
            "walletAddressSei":sei_wallet_address,
            "walletAddressNeutron":neutron_wallet_address,
            "walletAddressAptos":aptos_wallet_address,
            "walletAddressTon":ton_wallet_address,
            "walletAddressSolana":wallet_address_solana
            }
    print('创建方案data',data)
    write_json(data, 'test_data1')
    res = post_ds(get_yaml_config('dashboard','createKycProgram'),data)
    if res['code']==80000000 and res['msg']=='success':
        if new_chain_name is None:
            set_conf('program_info', 'programid_all_chain', res['data'].get('programId'), 'blockchain_config')
            set_conf('program_info', 'programname_all_chain',program_name , 'blockchain_config')
            set_conf('program_info', 'all_chain_age', age, 'blockchain_config')
        elif new_chain_name in ['more','many']:
            set_conf('program_info', 'programid_more_chain', res['data'].get('programId'), 'blockchain_config')
            set_conf('program_info', 'programname_more_chain', program_name, 'blockchain_config')
            set_conf('program_info', 'more_chain_age', age, 'blockchain_config')
        else:
            set_conf('program_info', 'programid_one_chain', res['data'].get('programId'), 'blockchain_config')
            set_conf('program_info', 'programname_one_chain', program_name, 'blockchain_config')
            set_conf('program_info', 'one_chain_age', age, 'blockchain_config')

    return {'res':res,'programname':program_name,'kyc_property_id':ids}


def query_kyc_info(program_id,version='adv',category=2):
    '''查询kyc信息'''
    data = {"id":program_id,"category":category}
    res = post_ds(get_yaml_config('dashboard','queryKycInfo'),data,version)
    return res
def update_status(chain_number='one',version='adv'):
    '''更新方案状态'''
    #获取program_id
    data = {}
    if chain_number =='one':
        r = query_user_kyc_list(get_conf('program_info', 'programname_one_chain', 'blockchain_config'))
        data = {'status': 1}
        if len(r['data']['list']) == 1:
            programid_one_chain = get_conf('program_info', 'programid_one_chain', 'blockchain_config')
            if r['data']['list'][0].get('kycProgramId') == int(programid_one_chain):
                program_id = r['data']['list'][0].get('id')
                data['id'] = program_id
                print('program_id==', program_id)
        else:
            for program_obj in r['data']['list']:
                programid_one_chain = get_conf('program_info', 'programid_one_chain', 'blockchain_config')
                if program_obj.get('kycProgramId') == int(programid_one_chain):
                    program_id = program_obj.get('id')
                    print('program_id==', program_id)
                    data['id'] = program_id
                    break
                else:
                    continue
    elif chain_number in ['more','many']:
        r = query_user_kyc_list(get_conf('program_info', 'programname_more_chain', 'blockchain_config'))
        data = {'status': 1}
        if len(r['data']['list']) == 1:
            if r['data']['list'][0].get('kycProgramId') == int(get_conf('program_info', 'programid_more_chain', 'blockchain_config')):
                program_id = r['data']['list'][0].get('id')
                data['id'] = program_id
                print('program_id==', program_id)
        else:
            for program_obj in r['data']['list']:
                if program_obj.get('kycProgramId') == int(get_conf('program_info', 'programid_more_chain', 'blockchain_config')):
                    program_id = program_obj.get('id')
                    print('program_id==', program_id)
                    data['id'] = program_id
                    break
                else:
                    continue
    elif chain_number=='all':
        r = query_user_kyc_list(get_conf('program_info','programname_all_chain','blockchain_config'))
        data = {'status':1}
        if len(r['data']['list']) == 1:
            if r['data']['list'][0].get('kycProgramId') == int(get_conf('program_info','programid_all_chain','blockchain_config')):
                program_id = r['data']['list'][0].get('id')
                data['id'] = program_id
                print('program_id==',program_id)
        else:
            for program_obj in r['data']['list']:
                if program_obj.get('kycProgramId') == int(get_conf('program_info', 'programid_all_chain', 'blockchain_config')):
                    program_id = program_obj.get('id')
                    print('program_id==', program_id)
                    data['id'] = program_id
                    break
                else:
                    continue
    else:
        pass
    #应用方案
    r = post_ds(get_yaml_config('dashboard','updateStatus'),data,version)
    return r
def update_status_std(chain_number='one',version='std'):
    '''更新方案状态'''
    #获取program_id
    data = {}
    if chain_number =='one':
        r = query_user_kyc_list(get_conf('program_info_std', 'programname_one_chain', 'blockchain_config'),version)
        data = {'status': 1}
        if len(r['data']['list']) == 1:
            programid_one_chain = get_conf('program_info_std', 'programid_one_chain', 'blockchain_config')
            if r['data']['list'][0].get('kycProgramId') == int(programid_one_chain):
                program_id = r['data']['list'][0].get('id')
                data['id'] = program_id
                print('program_id==', program_id)
        else:
            for program_obj in r['data']['list']:
                programid_one_chain = get_conf('program_info_std', 'programid_one_chain', 'blockchain_config')
                if program_obj.get('kycProgramId') == int(programid_one_chain):
                    program_id = program_obj.get('id')
                    print('program_id==', program_id)
                    data['id'] = program_id
                    break
                else:
                    continue
    elif chain_number in ['more','many']:
        r = query_user_kyc_list(get_conf('program_info_std', 'programname_more_chain', 'blockchain_config'),version)
        data = {'status': 1}
        if len(r['data']['list']) == 1:
            if r['data']['list'][0].get('kycProgramId') == int(get_conf('program_info', 'programid_more_chain', 'blockchain_config')):
                program_id = r['data']['list'][0].get('id')
                data['id'] = program_id
                print('program_id==', program_id)
        else:
            for program_obj in r['data']['list']:
                if program_obj.get('kycProgramId') == int(get_conf('program_info', 'programid_more_chain', 'blockchain_config')):
                    program_id = program_obj.get('id')
                    print('program_id==', program_id)
                    data['id'] = program_id
                    break
                else:
                    continue
    elif chain_number=='all':
        r = query_user_kyc_list(get_conf('program_info_std','programname_all_chain','blockchain_config'),version)
        data = {'status':1}
        if len(r['data']['list']) == 1:
            if r['data']['list'][0].get('kycProgramId') == int(get_conf('program_info','programid_all_chain','blockchain_config')):
                program_id = r['data']['list'][0].get('id')
                data['id'] = program_id
                print('program_id==',program_id)
        else:
            for program_obj in r['data']['list']:
                if program_obj.get('kycProgramId') == int(get_conf('program_info', 'programid_all_chain', 'blockchain_config')):
                    program_id = program_obj.get('id')
                    print('program_id==', program_id)
                    data['id'] = program_id
                    break
                else:
                    continue
    else:
        pass
    #应用方案
    r = post_ds(get_yaml_config('dashboard','updateStatus'),data,version)
    return r
def check_questions(kyc_program_id,version='adv'):
    '''通过浏览器查看问题集'''
    chain_name = get_conf('new_blockchain','chain_name','blockchain_config')
    if version in ['adv','advance']:
        mch_no = get_conf('mch_info', 'mch_no', 'blockchain_config')
    elif version in ['std','standard']:
        mch_no = get_conf('mch_info', 'mch_no_std', 'blockchain_config')
    cosmos_chain = ['Sei','Neutron','sei','neutron']
    #钱包类型: 1-EVM, 2-Cosmos(sei)，3-Cosmos(neutron)，4-Aptos
    # aptos_chain = ['Aptos','aptos']
    if chain_name in cosmos_chain:
        url = get_yaml_config('dashboard','cosmos_getQuestions')
        if chain_name in ['Sei','sei']:
            type = 2
        else:
            type = 3
    # elif chain_name in aptos_chain:
    #     url = get_yaml_config('dashboard','aptos_getQuestions')
    else:
        url = get_yaml_config('dashboard','evm_getQuestions')
        type = 1
    #获取verify_contract_name
    config_contract_name = generate_contract_name(chain_name).get('config_contract_name')
    #获取mchWalletAddress
    mch_sql = f"select * from zkme.mch_wallets_config mwc where mch_no ='{mch_no}' and kyc_program_id ='{kyc_program_id}' and `type`={type};"
    print('mch_sql==>',mch_sql)
    mch_wallets_config = HandleMysql('test', 'zkme').query_sql(mch_sql)
    print('mch_wallets_config==',mch_wallets_config)
    #请求数据
    data = {"contractName":config_contract_name,"mchWalletAddress":mch_wallets_config[0].get('wallet_address')}
    print('data==>',data)
    #请求接口
    res = get_ds(url,data,version)
    return res

if __name__=='__main__':
    # check_questions(202407100106)
    # login_ds()
    # d = check_questions('202407120021','std')
    # print(d['data'],type(d['data']))
    #
    # check_questions('202407110115','adv')
    get_kyc_property_List()
    # query_user_kyc_list(get_conf('program_info', 'programname_one_chain', 'blockchain_config'))
    # update_status()
    # for i in range(10):
    #     query_user_kyc_list(get_conf('program_info', 'programname_one_chain', 'blockchain_config'))
    #     query_user_kyc_list(get_conf('program_info', 'programname_all_chain', 'blockchain_config'))

    # id = 1351
    # check_questions('202407090003')
    # query_user_kyc_list('autoteste00VRMyk6D')
    # get_kyc_property_List()
    # query_kyc_info(202407090022)
    # get_country_list()

