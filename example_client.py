import json
from lite_cache import CacheClient

# 读取配置文件
with open("config.json",'r') as f:
    config = json.load(f)['client']

ip = config['ip']
port = config['port']
timeout = config['timeout']
cache_timeout = config['cache_timeout']
coding_format = config["coding_format"]


cache_client = CacheClient(ip,port,timeout,cache_timeout,coding_format)

# 默认有效期600秒
timeout = 600

while True:
    result = {}
    action = input("请选择目标行为:\n1.GET\n2.ADD\n3.REMOVE")
    key = input("请输入键:")
    if action == "1":
        result = cache_client.send_get(key)
    elif action == "2":
        value = input("请输入值:")
        result = cache_client.send_add(key,value)
    elif action == "3":
        result = cache_client.send_remove(key)
    
    print(f"\n接收返回结果:{result}")