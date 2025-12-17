"""
打包工具识别模块

识别常见的JS打包工具特征：
- Webpack
- Rollup
- Vite
- esbuild
- Rspack
- Parcel
- Turbopack
"""
import re
from typing import Dict, List, Optional, Tuple
from ..utils.logger import get_logger

logger = get_logger(__name__)


def detect_bundler(js_code: str) -> Dict[str, any]:
    """
    检测JS代码使用的打包工具
    
    返回：
    {
        "bundler": "webpack" | "rollup" | "vite" | "esbuild" | "rspack" | "parcel" | "turbopack" | "unknown",
        "confidence": 0.0-1.0,
        "features": {
            "has_module_system": bool,
            "has_chunk_loading": bool,
            "has_hot_reload": bool,
            "has_sourcemap": bool,
            ...
        },
        "obfuscation_techniques": [
            "string_array",
            "control_flow_flattening",
            "object_property_mangling",
            "dead_code",
            ...
        ]
    }
    """
    features = {
        "has_module_system": False,
        "has_chunk_loading": False,
        "has_hot_reload": False,
        "has_sourcemap": False,
        "has_runtime": False,
    }
    
    obfuscation_techniques = []
    
    # 1. Webpack 特征
    webpack_patterns = [
        r'__webpack_require__',
        r'webpackChunkName',
        r'webpackMode',
        r'webpackChunk',
        r'__webpack_modules__',
        r'webpackJsonp',
    ]
    webpack_score = sum(1 for pattern in webpack_patterns if re.search(pattern, js_code))
    
    # 2. Rollup 特征
    rollup_patterns = [
        r'rollup',
        r'__ROLLUP__',
        r'rollup-plugin',
    ]
    rollup_score = sum(1 for pattern in rollup_patterns if re.search(pattern, js_code, re.IGNORECASE))
    
    # 3. Vite 特征
    # Vite在生产模式下使用Rollup打包，输出IIFE格式，特征不明显
    # 但可以通过以下方式检测：
    vite_patterns = [
        r'__vite__',  # Vite运行时标识（开发模式）
        r'vite/client',  # Vite客户端标识
        r'import\.meta\.env',  # Vite环境变量
        r'import\.meta\.hot',  # Vite HMR
    ]
    vite_score = sum(1 for pattern in vite_patterns if re.search(pattern, js_code))
    
    # Vite生产模式特征：IIFE格式 + 'use strict' + 无模块系统
    # 这是一个弱特征，因为其他工具也可能输出IIFE格式
    is_iife_format = re.search(r'\(function\s*\([^)]*\)\s*\{', js_code) or re.search(r'\(function\s*\(\)\s*\{', js_code)
    has_use_strict = re.search(r'["\']use\s+strict["\']', js_code)
    no_module_system = not re.search(r'__webpack_require__|require\(|import\s+|export\s+', js_code)
    
    # 如果符合IIFE + 'use strict' + 无模块系统，可能是Vite或Rollup打包
    if is_iife_format and has_use_strict and no_module_system and vite_score == 0:
        # 这是一个弱特征，不能确定是Vite，但可以作为提示
        # 不增加vite_score，但记录在features中
        features["has_iife_format"] = True
        features["possible_vite_or_rollup"] = True
    
    # 4. esbuild 特征
    esbuild_patterns = [
        r'esbuild',
        r'__esbuild',
    ]
    esbuild_score = sum(1 for pattern in esbuild_patterns if re.search(pattern, js_code, re.IGNORECASE))
    
    # 5. Rspack 特征
    rspack_patterns = [
        r'__rspack__',
        r'rspack',
    ]
    rspack_score = sum(1 for pattern in rspack_patterns if re.search(pattern, js_code, re.IGNORECASE))
    
    # 6. Parcel 特征
    parcel_patterns = [
        r'parcelRequire',
        r'__parcel__',
    ]
    parcel_score = sum(1 for pattern in parcel_patterns if re.search(pattern, js_code, re.IGNORECASE))
    
    # 7. Turbopack 特征
    turbopack_patterns = [
        r'turbopack',
        r'__turbopack__',
    ]
    turbopack_score = sum(1 for pattern in turbopack_patterns if re.search(pattern, js_code, re.IGNORECASE))
    
    # 检测混淆技术
    obfuscation_techniques = detect_obfuscation_techniques(js_code)
    
    # 检测通用特征
    if re.search(r'__webpack_require__|webpackChunk', js_code):
        features["has_module_system"] = True
        features["has_runtime"] = True
    
    if re.search(r'chunk|chunkId|chunkName', js_code, re.IGNORECASE):
        features["has_chunk_loading"] = True
    
    if re.search(r'hot|HMR|module\.hot', js_code, re.IGNORECASE):
        features["has_hot_reload"] = True
    
    if re.search(r'sourcemap|sourceMap|source-map', js_code, re.IGNORECASE):
        features["has_sourcemap"] = True
    
    # 检测IIFE格式（可能是Vite/Rollup打包）
    # Vite生产模式使用Rollup，输出IIFE格式，特征不明显
    is_iife_format = bool(re.search(r'\(function\s*\([^)]*\)\s*\{', js_code) or re.search(r'\(function\s*\(\)\s*\{', js_code))
    has_use_strict = bool(re.search(r'["\']use\s+strict["\']', js_code))
    no_module_system = not bool(re.search(r'__webpack_require__|require\(|import\s+|export\s+', js_code))
    
    # 如果符合IIFE + 'use strict' + 无模块系统，可能是Vite或Rollup
    if is_iife_format and has_use_strict and no_module_system and vite_score == 0 and rollup_score == 0:
        # 这是一个弱特征，不能确定是Vite还是Rollup，但可以作为提示
        # 给vite和rollup各加0.5分（弱特征）
        vite_score += 0.5
        rollup_score += 0.5
        features["has_iife_format"] = True
        features["possible_vite_or_rollup"] = True
    
    # 确定打包工具
    scores = {
        "webpack": webpack_score,
        "rollup": rollup_score,
        "vite": vite_score,
        "esbuild": esbuild_score,
        "rspack": rspack_score,
        "parcel": parcel_score,
        "turbopack": turbopack_score,
    }
    
    max_score = max(scores.values())
    if max_score > 0:
        bundler = max(scores, key=scores.get)
        # 如果是弱特征（0.5分），降低置信度
        if max_score < 1.0:
            confidence = max_score * 0.5  # 弱特征，置信度降低
        else:
            confidence = min(max_score / len(webpack_patterns), 1.0)
    else:
        bundler = "unknown"
        confidence = 0.0
    
    return {
        "bundler": bundler,
        "confidence": confidence,
        "features": features,
        "obfuscation_techniques": obfuscation_techniques,
        "scores": scores,
    }


def detect_obfuscation_techniques(js_code: str) -> List[str]:
    """
    检测混淆技术
    
    返回检测到的混淆技术列表：
    - string_array: 字符串数组混淆
    - control_flow_flattening: 控制流平坦化
    - object_property_mangling: 对象属性混淆
    - dead_code: 死代码注入
    - variable_mangling: 变量名混淆
    - domain_lock: 域名锁定
    """
    techniques = []
    
    # 1. 字符串数组混淆（优化2：支持2024~2025新版obfuscator.io特征）
    # 特征：大数组 + 索引访问 + 解密函数
    # 新版特征：数组名从 _0x 改成了 a0b1c2 这种格式
    string_array_patterns = [
        r'var\s+\w+\s*=\s*\[["\'][^"\']+["\']',  # 字符串数组定义（旧版）
        r'var\s+([a-z0-9]{5,8})\s*=\s*\[([\"\'][^\"\']{10,60}[\"\'],\s*){50,}',  # 新版数组名（a0b1c2格式，至少50个元素）
        r'\[["\'][^"\']+["\']\]\s*\[',  # 数组索引访问
        r'\w{5,8}\s*\[\s*\w+\s*(\+|\|)\s*[\'\"][^\'\"]+[\'\"]\s*\]',  # 异或解密模式
        r'function\s+\w+\s*\([^)]*\)\s*\{[^}]*\[.*\]\[.*\]',  # 解密函数模式
        r'_\d+x[a-f0-9]{4,6}\s*=\s*function\s*\([^)]*\)\s*\{[^}]*?\.shift',  # 经典shift解密
    ]
    if any(re.search(pattern, js_code) for pattern in string_array_patterns):
        # 进一步验证：查找字符串数组（降低阈值以支持教学样例）
        array_matches = re.findall(r'var\s+(\w+)\s*=\s*\[', js_code)
        for var_name in array_matches:
            # 查找该数组的使用（直接访问和间接访问）
            array_usage = re.findall(rf'{var_name}\[.*?\]', js_code)
            # 也检查通过函数间接访问的情况（如 _0xc3d4['a'] 函数内部使用 _0xa1b2[...]）
            # 查找包含该数组变量的函数
            func_pattern = rf'function\s+\w+\s*\([^)]*\)\s*{{[^}}]*{var_name}\['
            indirect_usage = re.findall(func_pattern, js_code, re.DOTALL)
            
            # 降低阈值：教学样例可能只使用1-2次，但只要有数组定义和使用就认为是字符串数组
            total_usage = len(array_usage) + len(indirect_usage)
            if total_usage >= 1:  # 至少使用1次（包括间接访问）
                # 检查数组内容是否包含字符串
                array_def_pattern = rf'var\s+{var_name}\s*=\s*\[([^\]]+)\]'
                array_def_match = re.search(array_def_pattern, js_code)
                if array_def_match:
                    array_content = array_def_match.group(1)
                    # 如果数组包含字符串字面量，认为是字符串数组
                    if re.search(r'["\'][^"\']+["\']', array_content):
                        techniques.append("string_array")
                        break
    
    # 2. 控制流平坦化
    # 特征：switch-case + while循环 + 状态变量
    control_flow_patterns = [
        r'switch\s*\([^)]+\)\s*\{[^}]*case\s+\d+:',  # switch-case
        r'while\s*\([^)]+\)\s*\{[^}]*switch',  # while + switch
        r'var\s+\w+\s*=\s*\d+;.*while.*switch',  # 状态变量 + while + switch
    ]
    # 检查是否有while(true) + switch的组合（这是控制流平坦化的典型特征）
    if re.search(r'while\s*\(\s*true\s*\)', js_code) and re.search(r'switch\s*\(', js_code):
        techniques.append("control_flow_flattening")
    elif any(re.search(pattern, js_code, re.DOTALL) for pattern in control_flow_patterns):
        techniques.append("control_flow_flattening")
    
    # 3. 对象属性混淆
    # 特征：对象字面量 + 短属性名 + 属性访问
    object_mangling_patterns = [
        r'var\s+\w+\s*=\s*\{[^}]{50,}\}',  # 对象字面量（降低阈值）
        r'\w+\[["\']\w{1,3}["\']\]',  # 短属性名访问（如 'a', 'b', 'c'）
        r'\{[^}]*\w{1,3}:\s*[^,}]+\}',  # 对象属性定义
    ]
    # 检查是否有短属性名访问（这是关键特征）
    short_prop_access = re.findall(r'\w+\[["\']\w{1,3}["\']\]', js_code)
    if len(short_prop_access) >= 2:  # 至少2次短属性名访问
        techniques.append("object_property_mangling")
    
    # 4. 死代码注入
    # 特征：大量if(false)或永远不会执行的代码
    dead_code_patterns = [
        r'if\s*\(\s*false\s*\)',
        r'if\s*\(\s*!\s*true\s*\)',
        r'if\s*\(\s*0\s*\)',
    ]
    dead_code_count = sum(len(re.findall(pattern, js_code)) for pattern in dead_code_patterns)
    if dead_code_count > 5:
        techniques.append("dead_code")
    
    # 5. 变量名混淆
    # 特征：大量单字符或双字符变量名
    var_pattern = r'\bvar\s+([a-z_$][a-z0-9_$]{0,2})\b'
    short_vars = re.findall(var_pattern, js_code, re.IGNORECASE)
    if len(short_vars) > 50:  # 超过50个短变量名
        techniques.append("variable_mangling")
    
    # 6. 域名锁定
    # 特征：检查location.hostname或document.domain
    domain_lock_patterns = [
        r'location\.hostname',
        r'document\.domain',
        r'window\.location\.host',
    ]
    if any(re.search(pattern, js_code) for pattern in domain_lock_patterns):
        # 进一步检查是否有白名单检查
        if re.search(r'if\s*\([^)]*hostname[^)]*\)|if\s*\([^)]*domain[^)]*\)', js_code):
            techniques.append("domain_lock")
    
    # 7. 加密库使用（CryptoJS等）
    # 特征：检测加密库相关的关键词或注释
    crypto_library_patterns = [
        r'CryptoJS',  # CryptoJS库
        r'crypto-js',  # crypto-js包名
        r'jsencrypt',  # jsencrypt库
        r'crypto\.js',  # crypto.js文件
        r'CryptoJS\.(MD5|SHA256|SHA1|SHA512|AES|DES|RSA)',  # CryptoJS方法调用
        r'//.*CryptoJS',  # 注释中提到CryptoJS（教学样例）
        r'//.*crypto.*library',  # 注释中提到加密库
    ]
    if any(re.search(pattern, js_code, re.IGNORECASE) for pattern in crypto_library_patterns):
        techniques.append("crypto_library")
    
    return list(set(techniques))  # 去重


def locate_string_array(js_code: str) -> Optional[Dict]:
    """
    定位字符串数组和解密函数
    
    返回：
    {
        "array_var": "变量名",
        "array_start": 起始位置,
        "array_end": 结束位置,
        "decrypt_function": "解密函数名",
        "decrypt_function_code": "解密函数代码",
        "usage_count": 使用次数,
    }
    """
    # 优化：支持教学样例（降低阈值）
    # 模式1：查找所有字符串数组定义（降低元素数量要求）
    array_pattern = r'var\s+(\w+)\s*=\s*\[([^\]]+)\]'
    array_matches = re.finditer(array_pattern, js_code)
    
    for match in array_matches:
        var_name = match.group(1)
        array_content = match.group(2)
        
        # 检查数组内容是否包含字符串字面量（教学样例特征）
        if re.search(r'["\'][^"\']+["\']', array_content):
            # 查找该数组的使用
            usage_count = len(re.findall(rf'{var_name}\[', js_code))
            # 降低阈值：教学样例可能只使用2-3次
            if usage_count >= 2:
                # 查找解密函数（可选，教学样例可能没有专门的解密函数）
                decrypt_pattern = rf'function\s+(\w+)\s*\([^)]*\)\s*{{[^}}]*{var_name}\['
                decrypt_match = re.search(decrypt_pattern, js_code, re.DOTALL)
                
                decrypt_func_name = decrypt_match.group(1) if decrypt_match else "N/A"
                decrypt_func_code = decrypt_match.group(0) if decrypt_match else ""
                
                return {
                    "array_var": var_name,
                    "array_start": match.start(),
                    "array_end": match.end(),
                    "decrypt_function": decrypt_func_name,
                    "decrypt_function_code": decrypt_func_code,
                    "usage_count": usage_count,
                }
    
    # 模式2：异或解密模式
    xor_pattern = r'\w{5,8}\s*\[\s*\w+\s*(\+|\|)\s*[\'\"][^\'\"]+[\'\"]\s*\]'
    if re.search(xor_pattern, js_code):
        # 查找相关的数组定义
        array_pattern = r'var\s+(\w{5,8})\s*=\s*\['
        array_matches = re.finditer(array_pattern, js_code)
        for match in array_matches:
            var_name = match.group(1)
            if len(re.findall(rf'{var_name}\[', js_code)) > 20:  # 使用次数多
                return {
                    "array_var": var_name,
                    "array_start": match.start(),
                    "array_end": match.end(),
                    "decrypt_function": "xor_decrypt",
                    "decrypt_function_code": "",
                    "usage_count": len(re.findall(rf'{var_name}\[', js_code)),
                }
    
    # 模式3：经典shift解密
    shift_pattern = r'_\d+x[a-f0-9]{4,6}\s*=\s*function\s*\([^)]*\)\s*\{[^}]*?\.shift'
    shift_match = re.search(shift_pattern, js_code)
    if shift_match:
        # 查找相关的数组
        array_pattern = r'var\s+(_\d+x[a-f0-9]{4,6})\s*=\s*\['
        array_match = re.search(array_pattern, js_code)
        if array_match:
            var_name = array_match.group(1)
            return {
                "array_var": var_name,
                "array_start": array_match.start(),
                "array_end": array_match.end(),
                "decrypt_function": shift_match.group(0),
                "decrypt_function_code": shift_match.group(0),
                "usage_count": len(re.findall(rf'{var_name}\[', js_code)),
            }
    
    # 如果上面的模式都没匹配到，返回None
    return None


def locate_control_flow_flattening(js_code: str) -> Optional[Dict]:
    """
    定位控制流平坦化核心
    
    返回：
    {
        "function_name": "函数名",
        "function_code": "函数代码",
        "switch_count": switch语句数量,
        "case_count": case语句总数,
    }
    """
    # 查找包含switch-case的函数（降低阈值以支持教学样例）
    # 使用更宽松的模式匹配函数体
    func_pattern = r'function\s+(\w+)\s*\([^)]*\)\s*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}'
    matches = re.finditer(func_pattern, js_code, re.DOTALL)
    
    for match in matches:
        func_name = match.group(1)
        func_body = match.group(2)
        
        # 检查是否有while(true) + switch的组合（这是控制流平坦化的典型特征）
        has_while_true = re.search(r'while\s*\(\s*true\s*\)', func_body)
        has_switch = re.search(r'switch\s*\(', func_body)
        
        if has_while_true and has_switch:
            # 统计switch和case数量
            switch_count = len(re.findall(r'switch\s*\(', func_body))
            case_count = len(re.findall(r'case\s+', func_body))
            
            # 降低阈值：教学样例可能只有1个switch和3个case
            if switch_count >= 1 and case_count >= 2:
                return {
                    "function_name": func_name,
                    "function_code": match.group(0),
                    "switch_count": switch_count,
                    "case_count": case_count,
                    "start": match.start(),
                    "end": match.end(),
                }
    
    return None


def locate_object_property_mangling(js_code: str) -> Optional[Dict]:
    """
    定位对象属性混淆表
    
    返回：
    {
        "object_var": "对象变量名",
        "object_code": "对象代码",
        "property_count": 属性数量,
    }
    """
    # 查找大对象字面量
    object_pattern = r'var\s+(\w+)\s*=\s*(\{[^}]+\})'
    matches = re.finditer(object_pattern, js_code, re.DOTALL)
    
    for match in matches:
        var_name = match.group(1)
        object_content = match.group(2)
        
        # 检查对象大小（属性数量）
        property_count = object_content.count(':')
        
        if property_count > 50:  # 超过50个属性
            return {
                "object_var": var_name,
                "object_code": match.group(0),
                "property_count": property_count,
                "start": match.start(),
                "end": match.end(),
            }
    
    return None

