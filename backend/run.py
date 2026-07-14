import uvicorn
import os

# 在最早期设置 NO_PROXY，确保 localhost 和国内API不走VPN代理
# 这样浏览器→后端的请求、后端→阿里云API的请求都不会被代理拦截
no_proxy = os.environ.get('NO_PROXY', '')
no_proxy_hosts = [h.strip() for h in no_proxy.split(',') if h.strip()]
required_hosts = [
    'localhost',
    '127.0.0.1',
    '0.0.0.0',
    'dashscope.aliyuncs.com',
    '*.aliyuncs.com',
]
for host in required_hosts:
    if host not in no_proxy_hosts:
        no_proxy_hosts.append(host)

os.environ['NO_PROXY'] = ','.join(no_proxy_hosts)
os.environ['no_proxy'] = os.environ['NO_PROXY']
print(f"[INFO] NO_PROXY = {os.environ['NO_PROXY']}")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True   
    )
