# lite cache server
**基于python UDP通信的轻量缓存。A lite cache server over UDP，written in python3.x**

1. 部署：<br>
```bash
git clone https://github.com/shuangjiang8816/lite-cache-server.git
```
- - -
2. 运行 Run:
```bash
cd lite-cache-server
python3 cache_server.py
```
无需任何额外外部库，直接调用python运行即可。(编写版本为python 3.14，推荐使用python3.9+)<br>
No exteral dependencies,only requires python3.x (written in python 3.14, python3.9+ recommended).
- - -
3. 如何在其他程序中调用 How to use it from other program:<br>
例example:
```python
import socket
import json

data = {
    "action":"ADD",
    "key":"xxx@gmail.com",
    "value":"123456",
    "timeout":600, # 这里指缓存过期时间
}

ip = "127.0.0.1"
port = 8192

client = socket.socket(socket.AF_INET,socket.SOCK_DGRAM) # 创建UDP通信
net_package = json.dumps(data).encode('utf-8') # 进行一些编码
client.sendto(net_package,(ip,port)) # 发送一些数据
net_result,addr = client.recvfrom(1024) # 接收一些数据
result = json.loads(net_result.decode('utf-8')) # 解码一些数据
print(result)
```
# 适用场景:
1. 小型服务器，如2H2G服务器，没有充足内存部署redis；<br>
Small servers, such as those with 2 vCPU / 2G RAM, that don't have enough RAM to run Redis;
2. 个人博客或其他小型站点，不想要太复杂的配置。<br>
Personal blogs or small sites that want to avoid complex configuration.
# 注意事项:
1. 本仓库程序形式接近内核而非成型程序；<br>
This project is a minimal cache core, not a production-ready service.

2. **本仓库程序没有任何鉴权，请勿在公网中使用；**<br>
**No authentication is provided; do not expose this service to the public internet.**
3. 注意，采用的通信协议为UDP,可靠性需要自己保证；<br>
The transport is UDP; reliability is the caller's responsibility.
4. 不推荐在大型项目中使用。<br>
It isn't recommend to use in large program.