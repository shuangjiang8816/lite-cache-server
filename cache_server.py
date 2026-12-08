import threading
import json
import time

from lite_cache import CacheServer

# 读取配置文件
with open("config.json",'r') as f:
    config = json.load(f)['server']

ip = config['ip']
port = config['port']
timeout = config['timeout']
coding_format = config["coding_format"]
gc_interval = config["gc_interval"]

cache_server = CacheServer(ip,port,coding_format)

print("缓存服务开启")

def GC():
    """GC过期检查"""
    while True:
        kill_list = []
        # 扫描
        for k,v in list(cache_server.cache.items()): # 浅拷贝保守一波
            timeout_dict = v.get("timeout")
            if timeout_dict: # 检查是否存在
                if not cache_server.compute_timeout(v):
                    kill_list.append(k)
        # 清除
        for i in kill_list:
            cache_server.remove({"key":i}) # 模拟网络请求格式以复用现有删除代码
        
        time.sleep(gc_interval)
GC_thread = threading.Thread(target=GC,daemon=True)
GC_thread.start()


def main():
    result = {} # 定义返回字典
    net_data,addr = cache_server.server.recvfrom(1024)
    data = cache_server._process_data(net_data) # 处理数据
    if data["code"] == 400:
        print("包体损坏！")
        result = data
    else:
        action = data["action"]
        if action == "GET":
            result = cache_server.get(data)
        elif action == "REMOVE":
            result = cache_server.remove(data)
        elif action == "ADD":
            result = cache_server.add(data)

    cache_server.send(result,addr)
    print(cache_server.cache)

while True:
        main()
