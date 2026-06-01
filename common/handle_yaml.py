
import yaml
import os
def get_yaml_data(project,key1,key2=None):
    '''读取yaml文件数据'''
    if project in 'head_img':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/data/byteme/head_img.yaml'
    elif project in 'ID_info':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/data/ID_info.yaml'
    else:
        pass
    file = open(path,'r',encoding='utf-8')
    # 将yaml数据转换为字典
    file_data = yaml.load(file,Loader=yaml.SafeLoader)
    if key2==None:
        value = file_data[key1]
    else:
        value = file_data[key1][key2]
    print(value,type(value))
    file.close()
    return value

def get_yaml_config(project,key1,key2=None):
    '''读取yaml文件数据'''
    if project in 'web':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/web.yaml'
    elif project in 'widget':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/widget.yaml'
    elif project in 'app':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/app.yaml'
    elif project in 'dashboard':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/dashboard.yaml'
    elif project in 'nest':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/nest.yaml'
    elif project in 'byteme':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/byteme.yaml'
    else:
        pass
    file = open(path,'r',encoding='utf-8')
    # 将yaml数据转换为字典
    file_data = yaml.load(file,Loader=yaml.SafeLoader)
    if key2==None:
        value = file_data[key1]
    else:
        value = file_data[key1][key2]
    print(value,type(value))
    file.close()
    return value
def set_yaml_data(project,data):
    '''读取yaml文件数据'''
    if project in 'web':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/web.yaml'
    elif project in 'widget':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/widget.yaml'
    elif project in 'app':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/app.yaml'
    elif project in 'dashboard':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/dashboard.yaml'
    elif project in 'nest':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/nest.yaml'
    elif project in 'ID_info':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/data/ID_info.yaml'
    else:
        pass
    with open(path, 'r', encoding='utf-8') as f1:
        file_data = yaml.load(f1, Loader=yaml.SafeLoader)
        # file_data[key].update(data)
        file_data.update(data)

        print('====file_data======',file_data)
    with open(path,'w',encoding='utf-8') as f2:
    # 将yaml数据转换为字典
        yaml.safe_dump(file_data, f2, allow_unicode=True, default_flow_style=False)
    return True

def get_yaml_config(project,key1,key2=None):
    '''读取yaml文件数据'''
    if project in 'web':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/web.yaml'
    elif project in 'widget':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/widget.yaml'
    elif project in 'app':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/app.yaml'
    elif project in 'dashboard':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/dashboard.yaml'
    elif project in 'nest':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/nest.yaml'
    elif project in 'byteme':
        path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/byteme.yaml'
    else:
        pass
    file = open(path,'r',encoding='utf-8')
    # 将yaml数据转换为字典
    file_data = yaml.load(file,Loader=yaml.SafeLoader)
    if key2==None:
        value = file_data[key1]
    else:
        value = file_data[key1][key2]
    print(value,type(value))
    file.close()
    return value


def get_block_chain_url(key1,key2):
    '''读取区块链的数据'''
    path = os.path.dirname(os.path.abspath(os.path.dirname(__file__))) + '/config/block_chain.yaml'
    with open(path, "r",encoding='utf-8') as f:
        data = yaml.safe_load(f)
        value = data[key1][key2]
        print(value,type(value))
        return value


if __name__=='__main__':
    set_yaml_data('ID_info',{'ZHOU_ID_INFO':{"11112233fvv":2222}})
