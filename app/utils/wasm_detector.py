"""
WebAssembly 检测模块（优化6）

功能：
1. 检测 WebAssembly 模块实例化
2. 导出内存快照
3. 检测 WASM 函数调用
"""
import re
from typing import Dict, List, Optional, Any
from ..utils.logger import get_logger

logger = get_logger(__name__)


def detect_wasm_usage(js_code: str) -> Dict[str, Any]:
    """
    检测 JavaScript 代码中的 WebAssembly 使用
    
    返回：
    {
        "has_wasm": bool,
        "wasm_instances": List[Dict],  # WASM 实例信息
        "wasm_calls": List[Dict],       # WASM 函数调用
        "memory_exports": List[str],    # 内存导出
    }
    """
    result = {
        "has_wasm": False,
        "wasm_instances": [],
        "wasm_calls": [],
        "memory_exports": [],
    }
    
    # 1. 检测 WebAssembly 实例化
    wasm_patterns = [
        r'WebAssembly\.instantiate\s*\(',
        r'WebAssembly\.instantiateStreaming\s*\(',
        r'new\s+WebAssembly\.Module\s*\(',
        r'WebAssembly\.compile\s*\(',
        r'WebAssembly\.compileStreaming\s*\(',
    ]
    
    for pattern in wasm_patterns:
        matches = re.finditer(pattern, js_code)
        for match in matches:
            result["has_wasm"] = True
            # 提取实例化代码上下文
            start = max(0, match.start() - 200)
            end = min(len(js_code), match.end() + 500)
            context = js_code[start:end]
            
            result["wasm_instances"].append({
                "pattern": pattern,
                "position": match.start(),
                "context": context,
            })
    
    # 2. 检测 WASM 函数调用
    wasm_call_patterns = [
        r'\.exports\.(\w+)\s*\(',
        r'instance\.exports\.(\w+)\s*\(',
        r'wasmModule\.exports\.(\w+)\s*\(',
    ]
    
    for pattern in wasm_call_patterns:
        matches = re.finditer(pattern, js_code)
        for match in matches:
            func_name = match.group(1)
            result["wasm_calls"].append({
                "function": func_name,
                "position": match.start(),
                "code": js_code[max(0, match.start()-100):min(len(js_code), match.end()+200)],
            })
    
    # 3. 检测内存导出
    memory_patterns = [
        r'\.memory',
        r'\.exports\.memory',
        r'instance\.memory',
    ]
    
    for pattern in memory_patterns:
        matches = re.finditer(pattern, js_code)
        for match in matches:
            result["memory_exports"].append({
                "pattern": pattern,
                "position": match.start(),
                "code": js_code[max(0, match.start()-100):min(len(js_code), match.end()+200)],
            })
    
    if result["has_wasm"]:
        logger.info(f"检测到 WebAssembly 使用: {len(result['wasm_instances'])} 个实例, {len(result['wasm_calls'])} 个函数调用")
    
    return result


def generate_wasm_hook_script() -> str:
    """
    生成 WebAssembly Hook 脚本（用于动态检测）
    """
    return """
(function() {
    'use strict';
    
    // Hook WebAssembly.instantiate
    const origInstantiate = WebAssembly.instantiate;
    WebAssembly.instantiate = function(bufferSource, importObject) {
        console.log("WASM_INSTANTIATE", JSON.stringify({
            buffer_size: bufferSource.byteLength || bufferSource.length || 0,
            import_keys: importObject ? Object.keys(importObject) : []
        }));
        
        return origInstantiate.call(this, bufferSource, importObject).then(result => {
            // 导出内存快照
            if (result.instance && result.instance.exports) {
                const exports = result.instance.exports;
                const memory = exports.memory;
                
                if (memory) {
                    try {
                        const memView = new Uint8Array(memory.buffer, 0, Math.min(memory.buffer.byteLength, 1024));
                        console.log("WASM_MEMORY_SNAPSHOT", JSON.stringify({
                            size: memory.buffer.byteLength,
                            preview: Array.from(memView.slice(0, 256))
                        }));
                    } catch (e) {
                        console.log("WASM_MEMORY_SNAPSHOT_ERROR", e.message);
                    }
                }
                
                // 记录导出的函数
                const funcNames = Object.keys(exports).filter(k => typeof exports[k] === 'function');
                console.log("WASM_EXPORTS", JSON.stringify({
                    functions: funcNames,
                    exports: Object.keys(exports)
                }));
            }
            
            return result;
        });
    };
    
    // Hook WebAssembly.instantiateStreaming
    const origInstantiateStreaming = WebAssembly.instantiateStreaming;
    WebAssembly.instantiateStreaming = function(source, importObject) {
        console.log("WASM_INSTANTIATE_STREAMING", JSON.stringify({
            import_keys: importObject ? Object.keys(importObject) : []
        }));
        
        return origInstantiateStreaming.call(this, source, importObject).then(result => {
            if (result.instance && result.instance.exports) {
                const exports = result.instance.exports;
                const funcNames = Object.keys(exports).filter(k => typeof exports[k] === 'function');
                console.log("WASM_EXPORTS_STREAMING", JSON.stringify({
                    functions: funcNames
                }));
            }
            return result;
        });
    };
    
    console.log("[WASM Hook] 已注入 WebAssembly 检测脚本");
})();
"""

