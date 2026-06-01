import asyncio
import json
import subprocess
from enum import Enum
import os
import base64
from api.widget.get_kyclist import getKycList
from api.widget.get_user_info import get_user_info
import jsonpath

# 定义输入数据结构
def input_context(IssuerClaimContent):
    class CircuitOperator(Enum):
        Noop = '0'
        Equals = '1'
        LessThan = '2'
        GreaterThan = '3'
        In = '4'
        Notin = '5'

    CircuitUserId=get_user_info()['data']['circuitUserId']

    get_threshold_res=getKycList()
    timeset=jsonpath.jsonpath(get_threshold_res,"$.timestamp")[0]
    QuestionHashKeys_circuitOperator=jsonpath.jsonpath(get_threshold_res,"$..circuitOperator")
    print("QuestionHashKeys_circuitOperator",QuestionHashKeys_circuitOperator[0])
    QuestionHashKeys_IssuerClaimContent=jsonpath.jsonpath(get_threshold_res,"$..content")
    QuestionHashKeys_hashKey=jsonpath.jsonpath(get_threshold_res,"$..hashKey")
    input_data_list =[]
    for i in range(len(QuestionHashKeys_IssuerClaimContent)):
        input_data_list.append({
        "issuerClaim": [
            CircuitUserId,        # CircuitUserId
            QuestionHashKeys_hashKey[i],    # QuestionHashKey
            timeset,     # ExpiryDate
            IssuerClaimContent   # IssuerClaimContent
        ],
        "userID": CircuitUserId,  # CircuitUserId
        "claimSchema": QuestionHashKeys_hashKey[i],  # QuestionHashKey
        "operator": QuestionHashKeys_circuitOperator[i],  # CircuitOperator
        "timestamp": timeset,  # VerificationDate (假设为ISO格式的字符串)
        "value": [QuestionHashKeys_IssuerClaimContent[i]] + ["0"] * 63  # 问题条件内容
         })
        print(input_data_list[i])
    return input_data_list
def convert_enum_to_value(data):
    if isinstance(data, dict):
        return {k: convert_enum_to_value(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [convert_enum_to_value(v) for v in data]
    elif isinstance(data, Enum):
        return data.value
    else:
        return data

async def full_prove(input_data, wasm_path, zkey_path):
    path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_json_path = os.path.join( path,"generate_zkp",'input.json')
    proof_json_path = os.path.join( path,"generate_zkp",'proof.json')
    public_json_path =os.path.join( path,"generate_zkp", 'public.json')

    # Convert enums to their values
    input_data_serializable = convert_enum_to_value(input_data)

    # Save input data to a file
    with open(input_json_path, 'w') as f:
        json.dump(input_data_serializable, f)

    # Use full path to snarkjs
    snarkjs_path = 'D:\\nodejs\\node_global\\snarkjs.cmd'

    print(f"Running command: {snarkjs_path} groth16 fullprove {input_json_path} {wasm_path} {zkey_path} {proof_json_path} {public_json_path}")

    # Run the snarkjs groth16 fullProve command
    process = await asyncio.create_subprocess_exec(
        snarkjs_path, 'groth16', 'fullprove',
        input_json_path, wasm_path, zkey_path,
        proof_json_path, public_json_path,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

    stdout, stderr = await process.communicate()

    print(f"stdout: {stdout.decode()}")
    print(f"stderr: {stderr.decode()}")

    if process.returncode != 0:
        raise Exception(f"Error: {stderr.decode()}")

    # Read the proof and public signals from the output files
    if not os.path.exists(proof_json_path) or not os.path.exists(public_json_path):
        raise Exception("Proof or public signals file not found after running snarkjs command")

    with open(proof_json_path) as f:
        proof = json.load(f)

    return proof
#主函数
def generate_proof(IssuerClaimContent):
    # 原始文件地址
    path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    wasm_path =os.path.join( path,"generate_zkp",'zkMeCredentialQuery.wasm')
    zkey_path = os.path.join( path,"generate_zkp",'zkMeCredentialQuery_final.zkey')

    proofs = []
    input_data_list=input_context(IssuerClaimContent)
    for input_data in input_data_list:
        print("input_data",input_data)
        print("wasm_path", wasm_path)
        print("zkey_path", zkey_path)
        proof = asyncio.run(full_prove(input_data, wasm_path, zkey_path))
        proofs.append(proof)

    # Convert proofs to Base64
    proofs_json_str = json.dumps(proofs)
    proofs_bytes = proofs_json_str.encode('utf-8')
    proofs_base64 = base64.b64encode(proofs_bytes).decode('utf-8')

    print("Base64 encoded proofs array:")
    print(proofs_base64)
    return proofs_base64

