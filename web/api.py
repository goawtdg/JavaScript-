"""
Web界面后端API
使用FastAPI提供RESTful API
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, Dict, List
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.graph import build_educational_graph
from app.state import INITIAL_STATE, JSReverseState
from app.utils.sample_codes import get_sample_code, list_all_samples
from app.utils.educational_reporter import generate_educational_report, generate_html_report

app = FastAPI(title="JavaScript混淆技术学习工具", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
static_path = Path(__file__).parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


@app.get("/", response_class=FileResponse)
async def index():
    """返回Web界面首页"""
    index_path = static_path / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Web界面文件未找到"}


class AnalyzeRequest(BaseModel):
    """分析请求模型"""
    code: str
    level: Optional[int] = None


class AnalyzeResponse(BaseModel):
    """分析响应模型"""
    bundler_info: Dict
    obfuscation_targets: List[Dict]
    report: str
    html_report: Optional[str] = None
    sample_info: Optional[Dict] = None


@app.get("/")
async def root():
    """根路径，返回API信息"""
    return {
        "name": "JavaScript混淆技术学习工具",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "/api/samples": "获取所有样例列表",
            "/api/samples/{level}": "获取指定关卡样例",
            "/api/analyze": "分析JavaScript代码",
            "/api/health": "健康检查",
        }
    }


@app.get("/api/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "timestamp": __import__("datetime").datetime.now().isoformat(),
    }


@app.get("/api/samples")
async def get_samples():
    """获取所有样例列表"""
    samples = list_all_samples()
    return {"samples": samples}


@app.get("/api/samples/{level}")
async def get_sample(level: int):
    """获取指定关卡样例"""
    try:
        sample = get_sample_code(level)
        return {"sample": sample}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_code(request: AnalyzeRequest):
    """分析JavaScript代码"""
    try:
        # 初始化状态
        state: JSReverseState = INITIAL_STATE.copy()
        state["all_js_code"] = request.code
        state["sample_level"] = request.level
        
        # 获取样例信息（如果提供了level）
        if request.level:
            try:
                state["sample_info"] = get_sample_code(request.level)
            except ValueError:
                state["sample_info"] = None
        else:
            state["sample_info"] = None
        
        # 构建教学图并执行
        graph = build_educational_graph()
        final_state = graph.invoke(state)
        
        # 获取结果
        bundler_info = final_state.get("bundler_info", {})
        obfuscation_targets = final_state.get("obfuscation_targets", [])
        sample_info = final_state.get("sample_info")
        
        # 生成报告
        report = generate_educational_report(
            bundler_info=bundler_info,
            obfuscation_targets=obfuscation_targets,
            sample_info=sample_info,
            level=request.level,
        )
        
        # 生成HTML报告
        html_report = generate_html_report(
            bundler_info=bundler_info,
            obfuscation_targets=obfuscation_targets,
            sample_info=sample_info,
            level=request.level,
        )
        
        return AnalyzeResponse(
            bundler_info=bundler_info,
            obfuscation_targets=obfuscation_targets,
            report=report,
            html_report=html_report,
            sample_info=sample_info,
        )
    except ValueError as e:
        # 处理样例不存在的情况
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        # 记录详细错误信息
        import traceback
        error_detail = f"{str(e)}\n\n{traceback.format_exc()}"
        print(f"分析错误: {error_detail}")
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    import socket
    
    # 查找可用端口
    def find_free_port(start_port=8000, max_port=8100):
        for port in range(start_port, max_port):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('localhost', port))
                    return port
            except OSError:
                continue
        return None
    
    port = 8000
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', port))
    except OSError:
        port = find_free_port()
        if port is None:
            print("错误: 无法找到可用端口 (8000-8100)")
            exit(1)
        print(f"警告: 端口8000被占用，使用端口 {port}")
    
    print(f"启动Web服务器: http://localhost:{port}")
    # 使用导入字符串格式以支持reload
    # 使用127.0.0.1而不是0.0.0.0，避免Windows权限问题
    try:
        uvicorn.run("api:app", host="127.0.0.1", port=port, reload=True)
    except PermissionError:
        print("\n错误: 端口访问被拒绝")
        print("解决方案:")
        print("1. 以管理员身份运行")
        print("2. 或使用其他端口")
        print("3. 或检查防火墙设置")
        exit(1)

