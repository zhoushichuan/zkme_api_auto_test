import binascii
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
import base64


#测试环境
# key = "WpVog9P9NveQLEJYE1cnjg=="
# iv = "O//eOlxa0TKJYTSmG1+JZg=="

#生产环境
# key = "R0MazEvoiFoSXXtNRhZ3kA=="
# iv = "iYvv35y/U6gxISTNRQGveg=="



def base64_tr_byte(env=1):
    '''base64转成btye'''
    if env==1:
        key = "WpVog9P9NveQLEJYE1cnjg=="
        iv = "O//eOlxa0TKJYTSmG1+JZg=="
    elif env==2:
        key = "R0MazEvoiFoSXXtNRhZ3kA=="
        iv = "iYvv35y/U6gxISTNRQGveg=="
    else:
        pass
    byte_key = base64.b64decode(key)
    byte_iv = base64.b64decode(iv)
    print(type(byte_key), type(byte_iv))
    return {'byte_key':byte_key,'byte_iv':byte_iv}

def encrypt(data):
    key_iv = base64_tr_byte()
    key = key_iv['byte_key']
    iv = key_iv['byte_iv']
    # 参数key: 秘钥，要求是bytes类型，并且长度必须是16、24或32 bytes，因为秘钥的长度可以为：128位、192位、256位
    # 参数mode: 加密的模式，有ECB、CBC等等，最常用的是CBC
    # 参数iv: 初始向量，是CBC加密模式需要的初始向量，类似于加密算法中的盐
    # 创建用于加密的AES对象
    cipher1 = AES.new(key, AES.MODE_CBC,iv)
    # 使用对象进行加密，加密的时候，需要使用pad对数据进行填充，因为加密的数据要求必须是能被128整除
    # pad参数内容，第一个是待填充的数据，第二个是填充成多大的数据，需要填充成128位即16bytes
    ct = cipher1.encrypt(pad(data, 16))
    # 将加密后的结果（二进制）转换成64进制
    ct_b64 = base64.b64encode(ct)
    # print(ct_b64)
    return ct_b64

# def decrypt(ct_hex):
#     # 创建用于解密的AES对象
#     cipher2 = AES.new(key, AES.MODE_CBC, iv)
#     # 将十六进制的数据转换成二进制
#     hex_data = binascii.a2b_hex(ct_hex)
#     # 解密完成后，需要对数据进行取消填充，获取原来的数据
#     pt = unpad(cipher2.decrypt(hex_data), 16)
#     return pt


if __name__ == '__main__':
    data1 = "xb0b8iv37ecrqu4".encode()
    # data = base64_tr_byte()
    print("原始数据：",data1)
    enc_data = encrypt(data1)
    print("加密后的数据：",enc_data)
    # dec_data = decrypt(enc_data)
    # print("解密后的数据：", dec_data)