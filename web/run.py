"""
启动Web服务器
"""
import uvicorn
import sys

def find_free_port(start_port=8000, max_port=8100):
    """查找可用端口"""
    import socket
    for port in range(start_port, max_port):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    return None

if __name__ == "__main__":
    # 尝试使用8000端口，如果被占用则自动查找可用端口
    port = 8000
    try:
        # 检查端口是否可用
        import socket
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', port))
    except OSError:
        # 端口被占用，查找可用端口
        port = find_free_port()
        if port is None:
            print("错误: 无法找到可用端口 (8000-8100)")
            sys.exit(1)
        print(f"警告: 端口8000被占用，使用端口 {port}")
    
    print(f"启动Web服务器: http://localhost:{port}")
    print("按 Ctrl+C 停止服务器")
    
    # 使用导入字符串格式以支持reload
    # 使用127.0.0.1而不是0.0.0.0，避免Windows权限问题
    try:
        uvicorn.run(
            "api:app",
            host="127.0.0.1",  # 使用127.0.0.1避免权限问题
            port=port,
            reload=True,
        )
    except PermissionError:
        print("\n错误: 端口访问被拒绝")
        print("解决方案:")
        print("1. 以管理员身份运行")
        print("2. 或使用其他端口: python web/run.py --port 8001")
        print("3. 或检查防火墙设置")
        sys.exit(1)

