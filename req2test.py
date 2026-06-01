import hashlib
import json

import time
import demjson3

import requests
from Cryptodome.Cipher import AES
from Cryptodome.Util.Padding import pad

AES_SECRET_KEY = ''


def calcSignature(content, timestamp):
    hashObj = hashlib.sha256()
    hashObj.update(content)
    # 摘要
    firstStepDigest = hashObj.hexdigest()
    # 拼接
    secondStepStr = firstStepDigest.lower() + '_' + str(timestamp)

    thirdStepBytes = encrypt(secondStepStr)

    # 再次摘要
    hashObj2 = hashlib.sha256()
    hashObj2.update(thirdStepBytes)
    sign = hashObj2.hexdigest().lower()

    return sign


def encrypt(secondStepStr):
    # 加密
    byteArray = secondStepStr.encode("UTF-8")
    padded = pad(byteArray, AES.block_size, style='pkcs7')
    cipher = AES.new(AES_SECRET_KEY.encode('utf8'), AES.MODE_ECB)
    thirdStepBytes = cipher.encrypt(padded)
    return thirdStepBytes

def decrypt(byteContent):
    # 加密
    byteArray = byteContent
    # padded = pad(byteArray, AES.block_size, style='pkcs7')
    cipher = AES.new(AES_SECRET_KEY.encode('utf8'), AES.MODE_ECB)
    thirdStepBytes = cipher.decrypt(byteArray)
    return thirdStepBytes


if __name__ == '__main__':
    for i in range(1):
        timestamp = int(round((time.time()+800) * 1000))
        headers = {
            "X-AppVersion": "zkserapi_1.0.0",
            "X-Timestamp": str(timestamp),
            # "X-Encryption": "true"
            # "X-Test": "true"
            "authorization": "252e0aabb5344cc186ceb1b0023f1aa0-1723524441065"
        }
        # _content = json.dumps({'email': 'guo47940@gmail.com'})
        _content = json.dumps({"clientPublicKey":"0x02deae770ac4bdbf2dcaf909e759f766973cacba2cc5ed61baed9bcba60919f3f5","zkmeId":"dunvjaqe2lmoJlk"})
        # with open(r'C:\Users\kjlkj\Downloads\req.json','r',encoding='utf-8') as f:
        #     jsonContent = json.load(f)
        #     _content = json.dumps(jsonContent)

        # _encryptContent = encrypt(_content)
        #
        headers["X-Signature"] = calcSignature(_content.encode('utf8'), timestamp)
        # headers["X-Signature"] = calcSignature(_encryptContent, timestamp)
        headers["Content-Type"] = "application/json"
        # headers['Accept-Encoding'] = "gzip, deflate, br"
        # headers["authorization"] = "NTk2NDc4ZTFiOTU4NDAxODhjMjQ2NThjNzk2YjBlZDItMTcxOTM5MTQyNTM4MA=="

        resp = requests.post("https://test-zk-gateway.bitkinetic.com/webapi/thresholdSign/generateSsiWallet",
                             data=_content.encode('utf-8'), headers=headers)
        # resp = requests.post("http://localhost:8611/test/testGateway", data=_encryptContent, headers=headers)
        # resp = requests.post("http://localhost:8611/test/testGateway", data=_encryptContent, headers=headers)
        # resp = requests.post("http://localhost:8611/test/testGateway", data=_content.encode('utf-8'), headers=headers)

        # resp = requests.post("http://localhost:8611/zkserapi/appUserDid/create_zkmeid_did_vector",
        #                      data=_content.encode('utf-8'), headers=headers)
        # resp = requests.post("https://testzk-zkserapi.bitkinetic.com/api/checkEmail", data=_content.encode('utf-8'), headers=headers)
        #
        respTimestamp = resp.headers.get('X-Timestamp')
        respSignature = resp.headers.get('X-Signature')
        sign = calcSignature(resp.content, respTimestamp)

        print(resp.headers)
        print(resp.content)
        # print(decrypt(resp.content))
        print(sign)
        print(respSignature)
        print(sign == respSignature)

    # sign = calcSignature(''.encode('utf-8'), 1719453739232)
    # print(sign)
