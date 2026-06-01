
import configparser
import os

def get_conf(section: str, options: str,config_name='config') -> object:
    '''
        获取可变配置，读取config.ini下的数据
        :param title:
        :param key:
        :return:
    '''
    config = configparser.RawConfigParser()
    path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config.read(path + '/config/'+f'{config_name}.ini', encoding='utf-8')
    cf = config.get(section, options)
    if cf:
        return cf
    else:
        return
def set_conf(section, options ,value,config_name='config'):
    '''
        获取可变配置，读取config.ini下的数据
        :param title:
        :param key:
        :return:
    '''
    config = configparser.RawConfigParser()
    path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config.read(path + '/config/'+f'{config_name}.ini', encoding='utf-8')
    config.set(section, options,value)
    config.write(open(path +'/config/'+f'{config_name}.ini', 'w'))
    return True
def set_face_conf(section, options ,value):
    '''
        获取可变配置，读取config.ini下的数据
        :param title:
        :param key:
        :return:
    '''
    config = configparser.RawConfigParser()
    path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    config.read(path + '/config/face_config.ini', encoding='utf-8')
    config.set(section, options,value)
    config.write(open(path + '/config/face_config.ini', 'w'))
    return True


if __name__=='__main__':
    get_conf('token','web_id_token')