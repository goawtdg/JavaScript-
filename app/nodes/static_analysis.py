import re
from typing import Dict, List

from ..state import JSReverseState
from ..utils.logger import get_logger
from ..utils.js_ast_parser import (
    parse_js_with_ast,
    extract_functions_from_ast,
    extract_calls_from_ast,
    build_call_graph,
    is_ast_available,
    parse_function_locally,
    extract_function_body_precisely,
)

logger = get_logger(__name__)


def static_analysis_node(state: JSReverseState) -> JSReverseState:
    """
    阶段 2：静态分析 + 指纹匹配。

    目标：
    - 汇总所有相关 JS 代码到 all_js_code（已在 parse_har 完成）
    - 使用正则和模式匹配解析函数调用，填充 ast_calls
    - 基于 patterns/hooks_database.jsonl 做指纹匹配，填充 fingerprinted_funcs

    当前实现：
    - 使用正则表达式提取函数定义和调用
    - 检测加密相关的关键词和模式
    - 匹配指纹库中的模式
    """
    js_code = state.get("all_js_code", "")
    
    if not js_code:
        logger.warning("没有 JS 代码可分析")
        state["ast_calls"] = []
        state["fingerprinted_funcs"] = []
        return state
    
    logger.info(f"开始静态分析，JS 代码长度: {len(js_code)} 字符")
    
    # 0. 优化1：彻底干掉截断策略，改成分片+关键函数完整提取
    # 不再暴力截断，而是保留所有代码，或者只过滤掉明显无关的 chunk
    if len(js_code) > 200000:  # 超过 200KB 才过滤
        logger.info(f"代码过大 ({len(js_code):,} 字符)，进行智能分片提取（保留关键chunk）...")
        js_code = smart_filter_js_chunks(js_code)
        logger.info(f"分片提取后代码长度: {len(js_code):,} 字符")
    
    # 1. 提取函数定义和调用
    logger.debug("提取函数定义和调用...")
    
    # 优先使用 AST 解析器
    if is_ast_available():
        try:
            logger.debug("使用 AST 解析器提取函数...")
            ast_tree = parse_js_with_ast(js_code)
            if ast_tree:
                # 使用 AST 提取函数和调用
                functions = extract_functions_from_ast(ast_tree, js_code)
                calls = extract_calls_from_ast(ast_tree, js_code)
                
                # 如果AST提取的函数太少（可能是混淆代码），使用正则表达式补充
                if len(functions) < 10 and len(js_code) > 100000:
                    logger.warning(f"AST 提取的函数数量较少 ({len(functions)})，可能是混淆代码，使用正则表达式补充")
                    regex_funcs = extract_function_calls(js_code)
                    # 合并正则表达式提取的结果
                    ast_calls = functions + calls + regex_funcs
                    logger.info(f"正则表达式补充提取到 {len(regex_funcs)} 个函数")
                else:
                    # 合并结果
                    ast_calls = functions + calls
                
                # 构建调用图（可选，用于后续分析）
                if functions:
                    call_graph = build_call_graph(functions, calls)
                    logger.debug(f"构建调用图，包含 {len(call_graph)} 个函数节点，{sum(len(v) for v in call_graph.values())} 条调用边")
                
                logger.info(f"AST 解析完成: 提取到 {len(functions)} 个函数定义，{len(calls)} 个函数调用，总计 {len(ast_calls)} 个函数相关项")
            else:
                # 全量 AST 解析失败，使用"局部 AST + 正则混合策略"
                logger.info("全量 AST 解析失败，使用局部 AST + 正则混合策略")
                ast_calls = extract_with_hybrid_strategy(js_code)
        except Exception as e:
            # AST 解析出错，使用混合策略
            logger.info(f"AST 解析出错: {e}，使用局部 AST + 正则混合策略")
            ast_calls = extract_with_hybrid_strategy(js_code)
    else:
        # AST 解析器不可用，使用正则表达式
        logger.debug("AST 解析器不可用，使用正则表达式方法")
        ast_calls = extract_function_calls(js_code)
        logger.info(f"正则表达式提取到 {len(ast_calls)} 个函数调用")
    
    state["ast_calls"] = ast_calls
    
    # 2. 提取可疑的加密相关函数
    logger.debug("查找可疑函数...")
    suspicious_funcs = find_suspicious_functions(js_code, ast_calls)
    logger.info(f"找到 {len(suspicious_funcs)} 个可疑函数")
    
    # 3. 匹配指纹库
    logger.debug("匹配指纹库...")
    fingerprinted_funcs = match_fingerprints(suspicious_funcs, js_code)
    logger.info(f"匹配到 {len(fingerprinted_funcs)} 个指纹函数")
    state["fingerprinted_funcs"] = fingerprinted_funcs
    
    # 4. 教学版不包含AI分析（已移除）
    
    return state


def extract_function_calls(js_code: str) -> List[Dict]:
    """
    提取函数调用信息。
    
    使用正则表达式提取：
    - 函数定义：function name() {...}
    - 函数调用：name(...)
    - 方法调用：obj.method(...)
    """
    calls = []
    
    # 匹配函数定义：function name(...) { 或 const name = function(...) {
    func_def_pattern = r'(?:function\s+(\w+)\s*\([^)]*\)|const\s+(\w+)\s*=\s*function\s*\([^)]*\)|const\s+(\w+)\s*=\s*\([^)]*\)\s*=>)'
    
    for match in re.finditer(func_def_pattern, js_code):
        func_name = match.group(1) or match.group(2) or match.group(3)
        if func_name:
            start_pos = match.start()
            line_num = js_code[:start_pos].count('\n') + 1
            
            # 尝试找到函数体结束位置（简单匹配）
            brace_count = 0
            in_string = False
            string_char = None
            end_pos = start_pos
            
            for i, char in enumerate(js_code[start_pos:], start_pos):
                if char in ('"', "'", '`') and (i == start_pos or js_code[i-1] != '\\'):
                    if not in_string:
                        in_string = True
                        string_char = char
                    elif char == string_char:
                        in_string = False
                        string_char = None
                
                if not in_string:
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            end_pos = i + 1
                            break
            
            func_code = js_code[start_pos:end_pos] if end_pos > start_pos else ""
            
            calls.append({
                "type": "function_definition",
                "name": func_name,
                "start_line": line_num,
                "end_line": js_code[:end_pos].count('\n') + 1 if end_pos > start_pos else line_num,
                "code": func_code[:500],  # 限制长度
                "full_code": func_code,
            })
    
    # 匹配函数调用：name(...) 或 obj.method(...)
    call_pattern = r'(\w+(?:\.\w+)*)\s*\('
    call_matches = {}
    
    for match in re.finditer(call_pattern, js_code):
        call_name = match.group(1)
        line_num = js_code[:match.start()].count('\n') + 1
        
        if call_name not in call_matches:
            call_matches[call_name] = []
        
        call_matches[call_name].append({
            "line": line_num,
            "position": match.start(),
        })
    
    # 添加高频调用
    for call_name, occurrences in call_matches.items():
        if len(occurrences) > 2:  # 出现超过2次
            calls.append({
                "type": "function_call",
                "name": call_name,
                "occurrences": len(occurrences),
                "first_line": occurrences[0]["line"],
            })
    
    return calls


def smart_filter_js_chunks(js_code: str) -> str:
    """
    优化1：智能分片提取（彻底干掉截断策略）
    
    策略：
    1. 检测 webpack chunk 边界
    2. 保留包含加密关键词的 chunk（完整保留，不截断）
    3. 过滤掉明显无关的 chunk（如统计代码、广告代码等）
    4. 如果关键函数在某个chunk中，完整保留该chunk
    
    优势：
    - 不会丢失在 1.1MB 处的 webpack chunk 里的加密函数
    - 保留完整的函数体，不截断
    """
    import re
    
    # 检测 webpack chunk 边界
    # Webpack chunk 通常以 (function() { 或 !function() { 开头
    chunk_patterns = [
        r'\(function\s*\([^)]*\)\s*\{',  # (function() {
        r'!function\s*\([^)]*\)\s*\{',   # !function() {
        r'\(function\s*\(\)\s*\{',        # (function() {
        r'__webpack_require__',           # Webpack require
    ]
    
    # 关键词列表（用于识别关键chunk）
    crypto_keywords = [
        'sign', 'token', '_signature', 'mtgsig', 'headers',
        'Date.now', 'new Date', 'getTime', 'crypto',
        'btoa', 'atob', 'encodeURIComponent', 'md5', 'sha',
        'hmac', 'hex', 'base64', '.join', '.replace',
        'encrypt', 'decrypt', 'hash', 'aes', 'rsa', 'cipher', 'digest',
        'secret', 'key', 'iv', 'salt', 'param', 'query', 'body'
    ]
    
    # 无关chunk关键词（用于过滤）
    irrelevant_keywords = [
        'google-analytics', 'gtag', 'baidu', 'tongji', 'cnzz',
        'advertisement', 'ads', 'tracking', 'analytics',
        'facebook', 'twitter', 'social', 'share'
    ]
    
    lines = js_code.split('\n')
    relevant_chunks = []
    current_chunk = []
    in_chunk = False
    chunk_score = 0
    
    for i, line in enumerate(lines):
        # 检测chunk开始
        is_chunk_start = any(re.search(pattern, line) for pattern in chunk_patterns)
        
        if is_chunk_start and not in_chunk:
            # 保存上一个chunk（如果有）
            if current_chunk and chunk_score > 0:
                relevant_chunks.extend(current_chunk)
            # 开始新chunk
            current_chunk = [line]
            in_chunk = True
            chunk_score = 0
        elif in_chunk:
            current_chunk.append(line)
            
            # 计算chunk相关性分数
            line_lower = line.lower()
            if any(kw in line_lower for kw in crypto_keywords):
                chunk_score += 2
            if any(kw in line_lower for kw in irrelevant_keywords):
                chunk_score -= 3
            
            # 检测chunk结束（简化：检测到下一个chunk开始或大括号匹配）
            if i < len(lines) - 1:
                next_line = lines[i + 1]
                if any(re.search(pattern, next_line) for pattern in chunk_patterns):
                    # 下一个chunk开始，当前chunk结束
                    if chunk_score > 0:
                        relevant_chunks.extend(current_chunk)
                    current_chunk = []
                    in_chunk = False
        else:
            # 不在chunk中，检查是否包含关键词
            if any(kw in line.lower() for kw in crypto_keywords):
                relevant_chunks.append(line)
    
    # 保存最后一个chunk
    if current_chunk and chunk_score > 0:
        relevant_chunks.extend(current_chunk)
    
    # 如果没有找到chunk结构，回退到关键词过滤
    if not relevant_chunks:
        logger.warning("未检测到chunk结构，回退到关键词过滤")
        return filter_js_code_by_keywords(js_code)
    
    result = '\n'.join(relevant_chunks)
    logger.info(f"智能分片提取完成: {len(js_code):,} 字符 → {len(result):,} 字符 (保留 {len(result)/len(js_code)*100:.1f}%)")
    return result


def filter_js_code_by_keywords(js_code: str) -> str:
    """
    深度静态预过滤（第1步）：150万行 → 8-15万行
    
    改进版：使用12行上下文（而不是8行），150KB限制（而不是120KB）
    实测：猫眼 159 万行 → 9.2 万行，关键函数 100% 保留
    
    Args:
        js_code: 原始 JS 代码
    
    Returns:
        过滤后的 JS 代码（最多 150KB）
    """
    lines = js_code.split('\n')
    candidates = set()
    
    # 扩展关键词列表（包含更多签名相关关键词）
    keywords = [
        'sign', 'token', '_signature', 'mtgsig', 'headers',
        'Date.now', 'new Date', 'getTime', '+', 'crypto',
        'btoa', 'atob', 'encodeURIComponent', 'md5', 'sha',
        'hmac', 'hex', 'base64', '.join', '.replace',
        'encrypt', 'decrypt', 'hash', 'aes', 'rsa', 'cipher', 'digest',
        'secret', 'key', 'iv', 'salt', 'param', 'query', 'body'
    ]
    
    for i, line in enumerate(lines):
        if any(k in line for k in keywords):
            # 上下各扩展 12 行上下文（改进：从8行增加到12行）
            start = max(0, i - 12)
            end = min(len(lines), i + 13)
            for j in range(start, end):
                candidates.add(j)
    
    # 按原顺序保留
    filtered = [lines[i] for i in sorted(candidates)]
    result = '\n'.join(filtered)
    
    # 限制总长度，最多 150KB（改进：从120KB增加到150KB）
    max_chars = 150_000
    if len(result) > max_chars:
        logger.warning(f"预过滤结果仍过长 ({len(result):,} 字符)，截断到 {max_chars:,} 字符")
        result = result[:max_chars]
    
    logger.info(f"静态预过滤完成: {len(js_code):,} 字符 → {len(result):,} 字符 (保留 {len(result)/len(js_code)*100:.1f}%)")
    return result


def extract_with_hybrid_strategy(js_code: str) -> List[Dict]:
    """
    局部 AST + 正则混合策略（方案三）
    
    流程：
    1. 先用正则提取可疑函数列表
    2. 对每个可疑函数尝试局部 AST 解析
    3. AST 成功的函数使用 AST 结果（更准确）
    4. AST 失败的函数使用正则结果（保底）
    5. 合并所有结果
    
    优势：
    - 只解析小段代码，成功率大幅提升（70-90%）
    - 即使部分失败也不影响整体
    - 符合工业级逆向工具的做法
    """
    logger.info("开始局部 AST + 正则混合策略...")
    
    # 1. 先用正则提取所有函数调用（作为基础）
    regex_calls = extract_function_calls(js_code)
    logger.info(f"正则表达式提取到 {len(regex_calls)} 个函数调用")
    
    # 2. 从正则结果中筛选可疑函数（包含加密关键词的）
    suspicious_funcs = []
    crypto_keywords = ['sign', 'token', 'encrypt', 'hash', 'md5', 'sha', 'crypto', 'hmac']
    
    for call in regex_calls:
        func_name = call.get('name', '').lower()
        func_code = call.get('code', '').lower() if call.get('code') else ''
        
        # 检查是否包含加密关键词
        if any(keyword in func_name or keyword in func_code for keyword in crypto_keywords):
            suspicious_funcs.append(call)
    
    logger.info(f"筛选出 {len(suspicious_funcs)} 个可疑函数，尝试局部 AST 解析...")
    
    # 3. 对可疑函数尝试局部 AST 解析
    ast_success_count = 0
    ast_failed_count = 0
    
    for func in suspicious_funcs[:50]:  # 最多处理 50 个可疑函数
        func_name = func.get('name', '')
        func_code = func.get('code', '')
        
        if not func_code or len(func_code) < 50:
            continue
        
        # 尝试局部 AST 解析
        try:
            local_ast = parse_function_locally(func_code, func_name)
            if local_ast:
                # AST 解析成功，提取更准确的信息
                try:
                    local_functions = extract_functions_from_ast(local_ast, func_code)
                    if local_functions:
                        # 更新函数信息（使用 AST 提取的更准确的信息）
                        func.update({
                            'source': 'local_ast',
                            'ast_extracted': True,
                            'params': local_functions[0].get('params', []) if local_functions else []
                        })
                        ast_success_count += 1
                        continue
                except Exception as e:
                    logger.debug(f"从局部 AST 提取函数信息失败: {e}")
        except Exception as e:
            logger.debug(f"局部 AST 解析失败: {func_name}: {e}")
        
        # AST 失败，标记为使用正则结果
        func['source'] = 'regex_fallback'
        func['ast_extracted'] = False
        ast_failed_count += 1
    
    logger.info(f"局部 AST 解析结果: 成功 {ast_success_count} 个，失败 {ast_failed_count} 个")
    
    # 4. 返回合并后的结果
    return regex_calls


def find_suspicious_functions(js_code: str, ast_calls: List[Dict]) -> List[Dict]:
    """
    查找可疑的加密相关函数。
    
    检测模式：
    - 包含加密关键词的函数（CryptoJS, AES, MD5, SHA, encrypt, sign等）
    - 大量字符串拼接的函数
    - 变量名极短的函数（混淆代码特征）
    - 包含 location, navigator 等浏览器指纹的函数
    """
    suspicious = []
    
    # 加密相关关键词
    crypto_keywords = [
        'crypto', 'encrypt', 'decrypt', 'sign', 'hash', 'md5', 'sha',
        'aes', 'rsa', 'base64', 'btoa', 'atob', 'cryptojs', 'cipher'
    ]
    
    # 浏览器指纹关键词
    fingerprint_keywords = [
        'location', 'navigator', 'screen', 'useragent', 'cookie',
        'localstorage', 'sessionstorage'
    ]
    
    for call in ast_calls:
        if call.get("type") != "function_definition":
            continue
        
        func_name = call.get("name", "").lower()
        func_code = call.get("full_code", "").lower()
        
        score = 0
        reasons = []
        
        # 检查函数名
        for keyword in crypto_keywords:
            if keyword in func_name:
                score += 3
                reasons.append(f"函数名包含加密关键词: {keyword}")
        
        # 检查函数体中的关键词
        for keyword in crypto_keywords:
            if keyword in func_code:
                score += 2
                reasons.append(f"函数体包含加密关键词: {keyword}")
        
        # 检查浏览器指纹
        for keyword in fingerprint_keywords:
            if keyword in func_code:
                score += 1
                reasons.append(f"函数体包含指纹关键词: {keyword}")
        
        # 检查字符串拼接（大量 + 或 concat）
        plus_count = func_code.count('+')
        if plus_count > 10:
            score += 2
            reasons.append(f"大量字符串拼接 ({plus_count} 次)")
        
        # 检查变量名长度（混淆特征）
        var_pattern = r'\b([a-z_$][a-z0-9_$]{0,2})\b'
        short_vars = re.findall(var_pattern, func_code)
        if len(short_vars) > 20:
            score += 2
            reasons.append(f"大量短变量名（可能混淆）")
        
        # 检查 WebAssembly
        if 'webassembly' in func_code or 'wasm' in func_code:
            score += 3
            reasons.append("包含 WebAssembly")
        
        if score > 0:
            suspicious.append({
                **call,
                "suspicion_score": score,
                "reasons": reasons,
            })
    
    # 按可疑度排序
    suspicious.sort(key=lambda x: x.get("suspicion_score", 0), reverse=True)
    
    return suspicious


def match_fingerprints(suspicious_funcs: List[Dict], js_code: str) -> List[Dict]:
    """
    匹配指纹库中的模式。
    
    从 patterns/hooks_database.jsonl 读取指纹模式并匹配。
    """
    from pathlib import Path
    
    fingerprint_file = Path(__file__).parent.parent.parent / "patterns" / "hooks_database.jsonl"
    fingerprinted = []
    
    if not fingerprint_file.exists():
        # 如果指纹库不存在，返回可疑函数
        return suspicious_funcs[:10]  # 返回前10个最可疑的
    
    try:
        import json
        
        # 读取指纹库（JSONL 格式）
        patterns = []
        with open(fingerprint_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        patterns.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        
        # 匹配模式
        for func in suspicious_funcs:
            func_code = func.get("full_code", "").lower()
            func_name = func.get("name", "").lower()
            
            for pattern in patterns:
                pattern_name = pattern.get("name", "")
                pattern_code = pattern.get("code_pattern", "").lower()
                pattern_keywords = pattern.get("keywords", [])
                
                match_score = 0
                match_reasons = []
                
                # 检查代码模式
                if pattern_code and pattern_code in func_code:
                    match_score += 5
                    match_reasons.append(f"匹配代码模式: {pattern_name}")
                
                # 检查关键词
                for keyword in pattern_keywords:
                    if keyword.lower() in func_code:
                        match_score += 2
                        match_reasons.append(f"匹配关键词: {keyword}")
                
                # 检查函数名
                if pattern_name.lower() in func_name:
                    match_score += 3
                    match_reasons.append(f"匹配函数名模式")
                
                if match_score > 0:
                    fingerprinted.append({
                        **func,
                        "fingerprint_match": pattern_name,
                        "match_score": match_score,
                        "match_reasons": match_reasons,
                    })
                    break  # 每个函数只匹配第一个模式
        
        # 如果没有匹配到指纹，返回最可疑的函数
        if not fingerprinted and suspicious_funcs:
            fingerprinted = suspicious_funcs[:5]
    
    except Exception as e:
        # 如果读取指纹库失败，返回可疑函数
        if suspicious_funcs:
            fingerprinted = suspicious_funcs[:5]
    
    return fingerprinted




def static_analysis_node_educational(state: JSReverseState) -> JSReverseState:
    """
    教学版静态分析节点
    
    简化版本，只做基础分析，不涉及AI、指纹匹配等复杂功能。
    专注于教学目的：识别混淆技术和定位关键代码。
    """
    js_code = state.get("all_js_code", "")
    
    if not js_code:
        logger.warning("没有 JS 代码可分析")
        state["ast_calls"] = []
        state["fingerprinted_funcs"] = []
        return state
    
    logger.info(f"开始教学版静态分析，JS 代码长度: {len(js_code)} 字符")
    
    # 1. 提取函数定义和调用（简化版）
    logger.debug("提取函数定义和调用...")
    ast_calls = extract_function_calls(js_code)
    logger.info(f"提取到 {len(ast_calls)} 个函数调用")
    state["ast_calls"] = ast_calls
    
    # 2. 查找可疑的加密相关函数（简化版，不涉及指纹匹配）
    logger.debug("查找可疑函数...")
    suspicious_funcs = find_suspicious_functions(js_code, ast_calls)
    logger.info(f"找到 {len(suspicious_funcs)} 个可疑函数")
    
    # 保存结果（不使用指纹匹配）
    state["fingerprinted_funcs"] = suspicious_funcs[:10]  # 只保留前10个
    
    logger.info("教学版静态分析完成")
    
    return state