from phe import paillier

# 生成密钥对
public_key, private_key = paillier.generate_paillier_keypair()

# 加密两个数字
encrypted_number1 = public_key.encrypt(5)
encrypted_number2 = public_key.encrypt(7)

# 同态加法
encrypted_sum = encrypted_number1 + encrypted_number2

# 解密结果
decrypted_sum = private_key.decrypt(encrypted_sum)

print(f"The sum is: {decrypted_sum}")
