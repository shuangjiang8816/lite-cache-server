import socket
import json

# 读取配置文件
with open("config.json",'r') as f:
    config = json.load(f)

ip = config['listen']['ip']
port = config['listen']['port']
max_wait = config['listen']['max_wait']
coding_format = config["coding_format"]

client = socket.socket(socket.AF_INET,socket.SOCK_DGRAM) # 创建UDP对象
client.bind((ip,port+1))
server_ip = (ip,port)

# 默认有效期600秒
timeout = 600

while True:
    action = input("请选择目标行为:\n1.GET\n2.ADD\n3.REMOVE")
    key = input("请输入键:")
    if action == "1":
        result = {"action":"GET","key":key}
        result = json.dumps(result).encode(coding_format)
        client.sendto(result,server_ip)
    elif action == "2":
        value = input("请输入值:")
        result = {"action":"ADD","key":key,"value":value,"timeout":timeout}
        result = json.dumps(result).encode(coding_format)
        client.sendto(result,server_ip)
    elif action == "3":
        result = {"action":"REMOVE","key":key}
        result = json.dumps(result).encode(coding_format)
        client.sendto(result,server_ip)

    net_data,addr = client.recvfrom(1024)
    data = json.loads(net_data.decode(coding_format))
    print(f"\n接收返回结果:{data}")