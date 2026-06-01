# coding=utf-8
"""
@Author: Freshield
@Contact: yangyufresh@163.com
@File: a1_bisearch.py
@Time: 2023-10-25 20:58
@Last_update: 2023-10-25 20:58
@Desc: None
@==============================================@
@      _____             _   _     _   _       @
@     |   __|___ ___ ___| |_|_|___| |_| |      @
@     |   __|  _| -_|_ -|   | | -_| | . |      @
@     |__|  |_| |___|___|_|_|_|___|_|___|      @
@                                    Freshield @
@==============================================@
"""
import json
import base64
import hashlib
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

SECRET_KEY = ''

def generate_key_and_iv(key_length, iv_length, iterations, salt, password, digest_length):
    total_length = key_length + iv_length
    derived_bytes = b''
    block = None
    while len(derived_bytes) < total_length:
        if block:
            block = hashlib.md5(block + password + salt).digest()
        else:
            block = hashlib.md5(password + salt).digest()
        derived_bytes += block
        for _ in range(1, iterations):
            block = hashlib.md5(block).digest()
    return derived_bytes[:key_length], derived_bytes[key_length:total_length]

def aes_encrypt(plain_text):
    salt = get_random_bytes(8)
    password = 
    key_length = 32
    iv_length = 16
    iterations = 1
    digest_length = 16

    key, iv = generate_key_and_iv(key_length, iv_length, iterations, salt, password, digest_length)

    cipher = AES.new(key, AES.MODE_CBC, iv)
    # Pad the plain_text to be multiple of block size (16 bytes for AES)
    padding_len = 16 - len(plain_text) % 16
    padded_plain_text = plain_text + chr(padding_len) * padding_len
    encrypted_data = cipher.encrypt(padded_plain_text.encode('utf-8'))
    
    # Combine the salt, iv, and encrypted_data into the final output
    encrypted_text = base64.b64encode(b"Salted__" + salt + encrypted_data).decode('utf-8')

    # print(f"Salt: {salt.hex()}")
    # print(f"IV: {iv.hex()}")
    print(f"Encrypted Text: {encrypted_text}")
    # print(f"Key: {key.hex()}")

    return encrypted_text

def aes_decrypt(encrypted_text):
    encrypted_data = base64.b64decode(encrypted_text)
    salt = encrypted_data[8:16]
    # iv = encrypted_data[16:32]
    cipher_text = encrypted_data[16:]
    
    password = 
    key_length = 32
    iv_length = 16
    iterations = 1
    digest_length = 16
    
    key, iv = generate_key_and_iv(key_length, iv_length, iterations, salt, password, digest_length)
    
    print(f"Salt: {salt.hex()}")
    print(f"IV: {iv.hex()}")
    print(f"Cipher Text: {cipher_text.hex()}")
    print(f"Key: {key.hex()}")
    
    cipher = AES.new(key, AES.MODE_CBC, iv)
    decrypted_data = cipher.decrypt(cipher_text)
    
    print(f"Decrypted data (raw): {decrypted_data}")

    # Unpad the decrypted data
    padding_len = decrypted_data[-1]
    print(f"Padding length: {padding_len}")
    decrypted_data = decrypted_data[:-padding_len]
    
    return decrypted_data.decode('utf-8')

def main():
    # plain_text = "helloworld!"
    formData = {
        'ia': base64.b64encode('l1973765549@gmail.com'.encode()).decode(),
        'ip': base64.b64encode('qwe456789.Q'.encode()).decode(),
        'vc': base64.b64encode('rivs'.encode()).decode(),
        'vt': base64.b64encode('78303059-c21a-47be-8531-a7529c0c8695'.encode()).decode()
    }
    plain_text = json.dumps(formData)
    encrypted_text = aes_encrypt(plain_text)
    print(f"\nEncrypted: {encrypted_text}")

    decrypted = aes_decrypt(encrypted_text)
    print(f"\nDecrypted: {decrypted}")

if __name__ == "__main__":
    main()