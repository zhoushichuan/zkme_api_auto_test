
import string
import random

from api.dashboard.create_kyc_program import get_kyc_property_List, get_country_list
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
def create_kyc_program_standard(new_chain_name=None,program_name='autotest',age=18,geo=1):
    '''创建kyc方案'''
    #生成随机的方案名称
    # 生成一个长度为10的包含字母和数字的随机字符串
    random_string = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
    program_name = program_name+random_string
    print(program_name)
    ids = []
    #组装ids
    kyc_property_info = get_kyc_property_List(version='std')
    write_json(kyc_property_info,'kyc_property_info')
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
                            # ids.append(34)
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
    country_info = get_country_list(version='std')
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
    evm_wallet_address = generate_wallets()[0].get('address')
    sei_wallet_address = generate_cosmos_wallet_sei().get('address')
    neutron_wallet_address = generate_cosmos_wallet_neutron().get('address')
    aptos_wallet_address = generate_aptos_wallet_address().get('wallet_address')
    ton_wallet_address = generate_wallet_for_ton()
    wallet_address_solana = generate_wallet_for_solana()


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
            "walletAddressTon": ton_wallet_address,
            "walletAddressSolana": wallet_address_solana
            }
    print('创建方案data',data)
    write_json(data, 'test_data1')
    res = post_ds(get_yaml_config('dashboard','createKycProgram'),data,'std')
    if res['code'] == 80000000 and res['msg'] == 'success':
        if new_chain_name is None:
            set_conf('program_info_std', 'programid_all_chain', res['data'].get('programId'), 'blockchain_config')
            set_conf('program_info_std', 'programname_all_chain', program_name, 'blockchain_config')
            set_conf('program_info_std', 'all_chain_age', age, 'blockchain_config')
        elif new_chain_name in ['more', 'many']:
            set_conf('program_info_std', 'programid_more_chain', res['data'].get('programId'), 'blockchain_config')
            set_conf('program_info_std', 'programname_more_chain', program_name, 'blockchain_config')
            set_conf('program_info_std', 'more_chain_age', age, 'blockchain_config')
        else:
            set_conf('program_info_std', 'programid_one_chain', res['data'].get('programId'), 'blockchain_config')
            set_conf('program_info_std', 'programname_one_chain', program_name, 'blockchain_config')
            set_conf('program_info_std', 'one_chain_age', age, 'blockchain_config')

    return {'res':res,'programname':program_name,'kyc_property_id':ids}

if __name__=='__main__':
    create_kyc_program_standard('Arbitrum')