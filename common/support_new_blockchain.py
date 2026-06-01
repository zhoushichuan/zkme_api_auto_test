

def generate_contract_name(chain_name,blockchain_type='Mainnet'):
    '''根据链名获取合约名称'''
    print('chain_name',chain_name)
    if ',' in chain_name:
        chain_name_0 = chain_name.split(',')[0]
        chain_name_1 = chain_name.split(',')[1]
        if len(chain_name_0) >= 3:
            chain_name_final = chain_name_0.lower()
            print('chain_name_final',chain_name_final)
        else:
            chain_name_final = chain_name_0.lower() + chain_name_1.lower()
    else:
        chain_name_final = chain_name.lower()
    # chain_name_final = ''
    if blockchain_type in ['main','Mainnet','mainnet']:
        name_suffix = '_main'
    else:
        name_suffix = None
    assets_contract_name = chain_name_final+'_assets'+ name_suffix
    verify_contract_name = chain_name_final+'_verify'+ name_suffix
    config_contract_name = chain_name_final+'_conf'+ name_suffix
    print({'assets_contract_name':assets_contract_name,'verify_contract_name':verify_contract_name,'config_contract_name':config_contract_name})
    return {'assets_contract_name':assets_contract_name,'verify_contract_name':verify_contract_name,'config_contract_name':config_contract_name}




if __name__=='__main__':
    generate_contract_name('Arbitrum')