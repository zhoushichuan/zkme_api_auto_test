# coding=utf-8
"""
@Author: Freshield
@Contact: yangyufresh@163.com
@File: MsgAesCryptor.py
@Time: 2023-04-27 16:10
@Last_update: 2023-04-27 16:10
@Desc: None
@==============================================@
@      _____             _   _     _   _       @
@     |   __|___ ___ ___| |_|_|___| |_| |      @
@     |   __|  _| -_|_ -|   | | -_| | . |      @
@     |__|  |_| |___|___|_|_|_|___|_|___|      @
@                                    Freshield @
@==============================================@
"""
import os
from pathlib import Path

import cv2
import base64
import traceback
import numpy as np

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

# from config import AES_KEY_PATH, AES_IV_PATH


class MsgAesCryptor(object):
    AES_DIR = Path(__file__).parent.parent / 'data'
    AES_KEY_PATH = AES_DIR / 'aes_key'
    AES_IV_PATH = AES_DIR / 'aes_iv'
    with open(AES_KEY_PATH, 'rb') as f:
        key = f.read()
    with open(AES_IV_PATH, 'rb') as f:
        iv = f.read()

    @classmethod
    def bytes_to_base64(cls, encrypted_text, ret_base64_str=True):
        """转换bytes到base64"""
        encrypted_text = base64.b64encode(encrypted_text)
        if ret_base64_str:
            encrypted_text = encrypted_text.decode('utf-8')
        return encrypted_text

    @classmethod
    def encrypt_bytes(cls, plain_text: bytes, ret_base64=True, ret_base64_str=True):
        """加密bytes"""
        cipher = Cipher(algorithms.AES(cls.key), modes.CBC(cls.iv), backend=default_backend())
        encryptor = cipher.encryptor()
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(plain_text) + padder.finalize()
        encrypted_text = encryptor.update(padded_data) + encryptor.finalize()

        # 转为Base64
        if ret_base64:
            encrypted_text = cls.bytes_to_base64(encrypted_text, ret_base64_str)

        return encrypted_text

    @classmethod
    def encrypt_file(cls, file_name, ret_base64=True, ret_base64_str=True):
        # 读取并加密文件
        with open(file_name, 'rb') as f:
            encrypted_text = cls.encrypt_bytes(f.read(), ret_base64, ret_base64_str)

        return encrypted_text

    @classmethod
    def decrypt_bytes(cls, encrypted_text):
        """解密bytes"""
        # 解密
        cipher = Cipher(algorithms.AES(cls.key), modes.CBC(cls.iv), backend=default_backend())
        decryptor = cipher.decryptor()
        decrypted_text = decryptor.update(encrypted_text) + decryptor.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        decrypted_text = unpadder.update(decrypted_text) + unpadder.finalize()

        return decrypted_text

    @classmethod
    def decrypt_file(cls, file_path, file_name=None):
        """对文件进行解密"""
        if file_name is not None:
            file_path = os.path.join(file_path, file_name)
        # 读取并解密文件
        with open(file_path, 'rb') as f:
            encrypted_text = f.read()
        decrypted_text = cls.decrypt_bytes(encrypted_text)
        return decrypted_text

    @classmethod
    def decrypt_file_as_img(cls, file_path, file_name=None):
        """对文件进行解密"""
        if file_name is not None:
            file_path = os.path.join(file_path, file_name)
        file_data = cls.decrypt_file(file_path)
        file_data = np.frombuffer(file_data, np.uint8)
        file_data = cv2.imdecode(file_data, cv2.IMREAD_COLOR)
        return file_data

    @classmethod
    def decrypt_base64(cls, encrypted_text, ret_str=True):
        """解密Base64"""
        # 转为bytes
        try:
            if type(encrypted_text) == str:
                encrypted_text = encrypted_text.encode('utf-8')
            encrypted_text = base64.b64decode(encrypted_text)
            encrypted_text = cls.decrypt_bytes(encrypted_text)
            if ret_str:
                encrypted_text = encrypted_text.decode('utf-8')
        except Exception as e:
            print(f'base64 decode error, info: {traceback.format_exc()}')
            raise ValueError(f'base64 decode error, info: {e}')

        return encrypted_text

    @classmethod
    def encrypt_text(cls, plain_text, ret_base64_str=True):
        """加密文本"""
        plain_text = plain_text.encode('utf-8')
        encrypted_text = cls.encrypt_bytes(plain_text, ret_base64=ret_base64_str, ret_base64_str=True)

        return encrypted_text

    @classmethod
    def encrypt_img(cls, img, img_type='.png', ret_base64=True, ret_str=True):
        """把图像数据转换为base64的字符串"""
        if type(img) is str:
            img_type = os.path.splitext(img)[-1]
            img = cv2.imread(img)
        _, img = cv2.imencode(img_type, img)
        img_data = img.tobytes()
        img_data = cls.encrypt_bytes(
            img_data, ret_base64=ret_base64, ret_base64_str=ret_str)

        if ret_str and (type(img_data) is bytes):
            img_data = img_data.decode('utf-8')

        return img_data

    @classmethod
    def decrypt_base64_as_img(cls, img_data):
        """把base64的字符串转换为图像数据"""
        img = cls.decrypt_base64(img_data, ret_str=False)
        try:
            assert type(img) == bytes, 'img data is not bytes'
            img = np.frombuffer(img, np.uint8)
            img = cv2.imdecode(img, cv2.IMREAD_COLOR)
        except Exception as e:
            print(f'cv2 decode error, info: {traceback.format_exc()}')
            raise ValueError(f'cv2 decode error, info: {e}')

        return img

