"""
JavaScript AST 解析器工具

使用 AST 解析器提取函数定义、调用和构建调用图
支持 esprima 和 pyjsparser

改进（2025）：
- 添加预处理功能，修复混淆代码中的破坏性语法
- 实现局部 AST 解析策略，提升成功率
"""
import re
from typing import Dict, List, Optional, Set, Any
from ..utils.logger import get_logger

logger = get_logger(__name__)

# 尝试导入 AST 解析器
_ESPRIMA_AVAILABLE = False
_PYJSPARSER_AVAILABLE = False

try:
    import esprima
    _ESPRIMA_AVAILABLE = True
    logger.debug("esprima 可用")
except ImportError:
    logger.debug("esprima 不可用，尝试其他解析器")

try:
    import pyjsparser
    _PYJSPARSER_AVAILABLE = True
    logger.debug("pyjsparser 可用")
except ImportError:
    logger.debug("pyjsparser 不可用")


def preprocess_js_for_ast(js_code: str) -> str:
    """
    预处理 JavaScript 代码，修复混淆代码中的破坏性语法
    
    处理内容：
    1. \\xNN 转义序列 -> 实际字符
    2. \\uXXXX Unicode 转义 -> 实际字符
    3. 混淆常量替换（!![] -> true, ![] -> false 等）
    4. 其他常见破坏性语法
    
    注意：某些情况下可能改变代码语义，但通常能修复 AST 解析错误
    
    Returns:
        预处理后的代码
    """
    if not js_code:
        return js_code
    
    processed = js_code
    
    try:
        # 1. 处理 \xNN 转义序列（最常见的问题）
        # 注意：只在字符串字面量外处理，避免破坏字符串内容
        # 这里简化处理：替换所有 \xNN（实际应该更智能）
        def replace_hex_escape(match):
            try:
                return chr(int(match.group(1), 16))
            except:
                return match.group(0)  # 如果转换失败，保持原样
        
        # 只在非字符串上下文中替换（简化版：替换所有）
        # 使用原始字符串避免转义问题
        processed = re.sub(r'\\x([0-9a-fA-F]{2})', replace_hex_escape, processed)
        
        # 2. 处理 \uXXXX Unicode 转义
        def replace_unicode_escape(match):
            try:
                return chr(int(match.group(1), 16))
            except:
                return match.group(0)
        
        # 使用原始字符串避免转义问题
        processed = re.sub(r'\\u([0-9a-fA-F]{4})', replace_unicode_escape, processed)
        
        # 3. 替换混淆常量（常见混淆工具使用的模式）
        # 注意：这些替换可能改变代码语义，但通常能修复 AST 解析
        obfuscation_replacements = {
            '!![]': 'true',
            '![]': 'false',
            '[]+[]': '""',
            '+[]': '0',
            '!+[]': 'true',  # !0 = true
            '!!+[]': 'true',  # !!0 = true
            '+!+[]': '1',     # +!0 = 1
            '!+[]+!+[]': '2', # !0+!0 = 1+1 = 2
        }
        
        # 只在表达式上下文中替换（避免在字符串中替换）
        # 简化版：直接替换（实际应该更智能）
        for pattern, replacement in obfuscation_replacements.items():
            # 使用单词边界确保不会误替换
            processed = re.sub(r'\b' + re.escape(pattern) + r'\b', replacement, processed)
        
        logger.debug(f"预处理完成: {len(js_code)} 字符 -> {len(processed)} 字符")
        
    except Exception as e:
        logger.warning(f"预处理过程中出现错误: {e}，返回原始代码")
        return js_code
    
    return processed


def _count_ast_nodes(node: Any, count: int = 0) -> int:
    """统计 AST 节点数量（用于调试）"""
    if isinstance(node, dict):
        count += 1
        for v in node.values():
            if isinstance(v, (dict, list)):
                count = _count_ast_nodes(v, count)
    elif isinstance(node, list):
        for item in node:
            count = _count_ast_nodes(item, count)
    return count


def parse_js_with_ast(js_code: str) -> Optional[Dict]:
    """
    使用 AST 解析器解析 JavaScript 代码
    
    Returns:
        AST 树（字典格式），如果解析失败返回 None
    """
    if not js_code or not js_code.strip():
        return None
    
    # 预处理代码（修复混淆代码中的破坏性语法）
    preprocessed_code = preprocess_js_for_ast(js_code)
    
    # 优先使用 esprima
    if _ESPRIMA_AVAILABLE:
        try:
            import esprima
            # 使用预处理后的代码
            tree = esprima.parseScript(preprocessed_code, loc=True, range=True)
            # esprima 返回的是对象，需要转换为字典
            if hasattr(tree, 'toDict'):
                ast_dict = tree.toDict()
            elif hasattr(tree, '__dict__'):
                ast_dict = _ast_to_dict(tree)
            else:
                ast_dict = tree
            
            # 统计节点数（用于调试）
            node_count = _count_ast_nodes(ast_dict)
            logger.info(f"AST 解析成功: esprima，节点数: {node_count:,}，代码长度: {len(js_code):,} 字符")
            return ast_dict
        except Exception as e:
            error_msg = str(e)
            # 记录更详细的错误信息
            if len(js_code) > 100000:
                logger.warning(f"esprima 解析失败（代码长度: {len(js_code):,} 字符）: {error_msg[:200]}...")
                logger.debug(f"完整错误: {error_msg}")
            else:
                logger.debug(f"esprima 解析失败: {error_msg}，将尝试其他解析器或回退到正则表达式")
    
    # 回退到 pyjsparser
    if _PYJSPARSER_AVAILABLE:
        try:
            import pyjsparser
            parser = pyjsparser.PyJsParser()
            # 使用预处理后的代码
            tree = parser.parse(preprocessed_code)
            # 统计节点数
            node_count = _count_ast_nodes(tree)
            logger.info(f"AST 解析成功: pyjsparser，节点数: {node_count:,}，代码长度: {len(js_code):,} 字符")
            return tree
        except Exception as e:
            error_msg = str(e)
            # 记录更详细的错误信息
            if len(js_code) > 100000:
                logger.warning(f"pyjsparser 解析失败（代码长度: {len(js_code):,} 字符）: {error_msg[:200]}...")
                logger.debug(f"完整错误: {error_msg}")
            else:
                logger.debug(f"pyjsparser 解析失败: {error_msg}，将回退到正则表达式方法")
    
    return None


def _ast_to_dict(node) -> Dict:
    """将 AST 节点转换为字典"""
    if isinstance(node, dict):
        return node
    elif hasattr(node, '__dict__'):
        result = {}
        for key, value in node.__dict__.items():
            if key.startswith('_'):
                continue
            if isinstance(value, list):
                result[key] = [_ast_to_dict(item) for item in value]
            elif hasattr(value, '__dict__') or isinstance(value, dict):
                result[key] = _ast_to_dict(value)
            else:
                result[key] = value
        return result
    else:
        return node


def extract_functions_from_ast(ast_tree: Dict, js_code: str) -> List[Dict]:
    """
    从 AST 树中提取函数定义（增强版，支持混淆代码）
    
    改进：
    1. 支持匿名函数（即使没有名字也提取）
    2. 支持动态函数（new Function, eval）
    3. 支持嵌套在对象/数组中的函数
    4. 支持 IIFE (立即执行函数)
    
    Returns:
        函数定义列表
    """
    functions = []
    anonymous_counter = [0]  # 使用列表来在嵌套函数中修改
    
    def traverse(node: Dict, parent: Optional[Dict] = None):
        """遍历 AST 节点"""
        if not isinstance(node, dict):
            return
        
        node_type = node.get('type', '')
        
        # 函数声明: function name() {}
        if node_type == 'FunctionDeclaration':
            func_id = node.get('id', {})
            if isinstance(func_id, dict):
                func_name = func_id.get('name', '')
            elif isinstance(func_id, str):
                func_name = func_id
            else:
                func_name = ''
            
            # 即使没有名字也提取（可能是匿名函数声明）
            if not func_name:
                anonymous_counter[0] += 1
                func_name = f"_anonymous_{anonymous_counter[0]}"
            
            func_info = _extract_function_info(node, func_name, js_code, 'declaration')
            if func_info:
                functions.append(func_info)
        
        # 函数表达式: const name = function() {} 或 const name = () => {}
        elif node_type == 'VariableDeclarator':
            init = node.get('init')
            if init and isinstance(init, dict):
                init_type = init.get('type', '')
                if init_type in ('FunctionExpression', 'ArrowFunctionExpression'):
                    var_id = node.get('id', {})
                    if isinstance(var_id, dict):
                        func_name = var_id.get('name', '')
                    elif isinstance(var_id, str):
                        func_name = var_id
                    else:
                        func_name = ''
                    
                    # 即使变量名是混淆的（如 _0x1a2b3c），也提取
                    if not func_name:
                        anonymous_counter[0] += 1
                        func_name = f"_anonymous_{anonymous_counter[0]}"
                    
                    func_info = _extract_function_info(init, func_name, js_code, 'expression')
                    if func_info:
                        functions.append(func_info)
        
        # 方法定义: obj.method = function() {}
        elif node_type == 'AssignmentExpression':
            left = node.get('left', {})
            right = node.get('right', {})
            if isinstance(left, dict) and isinstance(right, dict):
                if left.get('type') == 'MemberExpression' and right.get('type') in ('FunctionExpression', 'ArrowFunctionExpression'):
                    # 提取方法名（支持动态属性名）
                    prop = left.get('property', {})
                    if isinstance(prop, dict):
                        if prop.get('type') == 'Identifier':
                            method_name = prop.get('name', '')
                        elif prop.get('type') == 'Literal':
                            method_name = str(prop.get('value', ''))
                        else:
                            method_name = ''
                    elif isinstance(prop, str):
                        method_name = prop
                    else:
                        method_name = ''
                    
                    if not method_name:
                        anonymous_counter[0] += 1
                        method_name = f"_anonymous_method_{anonymous_counter[0]}"
                    
                    func_info = _extract_function_info(right, method_name, js_code, 'method')
                    if func_info:
                        functions.append(func_info)
        
        # 对象方法: { method() {} } 或 { method: function() {} }
        elif node_type == 'MethodDefinition':
            key = node.get('key', {})
            value = node.get('value', {})
            
            if isinstance(key, dict):
                if key.get('type') == 'Identifier':
                    method_name = key.get('name', '')
                elif key.get('type') == 'Literal':
                    method_name = str(key.get('value', ''))
                else:
                    method_name = ''
            elif isinstance(key, str):
                method_name = key
            else:
                method_name = ''
            
            if isinstance(value, dict) and value.get('type') in ('FunctionExpression', 'ArrowFunctionExpression'):
                if not method_name:
                    anonymous_counter[0] += 1
                    method_name = f"_anonymous_method_{anonymous_counter[0]}"
                func_info = _extract_function_info(value, method_name, js_code, 'method')
                if func_info:
                    functions.append(func_info)
        
        # 对象属性中的函数: { prop: function() {} } 或 { prop: () => {} }
        elif node_type == 'Property':
            key = node.get('key', {})
            value = node.get('value', {})
            if isinstance(value, dict) and value.get('type') in ('FunctionExpression', 'ArrowFunctionExpression'):
                if isinstance(key, dict):
                    if key.get('type') == 'Identifier':
                        prop_name = key.get('name', '')
                    elif key.get('type') == 'Literal':
                        prop_name = str(key.get('value', ''))
                    else:
                        prop_name = ''
                elif isinstance(key, str):
                    prop_name = key
                else:
                    prop_name = ''
                
                if not prop_name:
                    anonymous_counter[0] += 1
                    prop_name = f"_anonymous_prop_{anonymous_counter[0]}"
                
                func_info = _extract_function_info(value, prop_name, js_code, 'property')
                if func_info:
                    functions.append(func_info)
        
        # IIFE (立即执行函数): (function() {})() 或 (() => {})()
        elif node_type == 'CallExpression':
            callee = node.get('callee', {})
            if isinstance(callee, dict) and callee.get('type') in ('FunctionExpression', 'ArrowFunctionExpression'):
                anonymous_counter[0] += 1
                iife_name = f"_iife_{anonymous_counter[0]}"
                func_info = _extract_function_info(callee, iife_name, js_code, 'iife')
                if func_info:
                    functions.append(func_info)
        
        # 递归遍历子节点
        for key, value in node.items():
            if key in ('loc', 'range', 'type'):  # 跳过元数据
                continue
            
            if isinstance(value, dict):
                traverse(value, node)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        traverse(item, node)
    
    try:
        # 处理不同的 AST 格式
        body = ast_tree.get('body', [])
        if not body:
            # 可能 body 就是根节点
            body = ast_tree
        
        if isinstance(body, list):
            for node in body:
                if isinstance(node, dict):
                    traverse(node)
        elif isinstance(body, dict):
            traverse(body)
        else:
            # 尝试直接遍历根节点
            traverse(ast_tree)
    except Exception as e:
        logger.warning(f"遍历 AST 失败: {e}")
    
    logger.info(f"从 AST 提取到 {len(functions)} 个函数定义（包括 {anonymous_counter[0]} 个匿名函数）")
    return functions


def extract_calls_from_ast(ast_tree: Dict, js_code: str) -> List[Dict]:
    """
    从 AST 树中提取所有函数调用（CallExpression 和 NewExpression）
    
    Returns:
        函数调用列表，每个调用包含：name, line, column, code
    """
    calls = []
    
    def traverse(node: Dict):
        """遍历 AST 节点提取调用"""
        if not isinstance(node, dict):
            return
        
        node_type = node.get('type', '')
        
        # 函数调用: name() 或 obj.method()
        if node_type == 'CallExpression':
            callee = node.get('callee', {})
            call_name = _resolve_callee_name(callee)
            
            if call_name:
                # 提取位置信息
                loc = node.get('loc', {})
                start = {}
                end = {}
                if isinstance(loc, dict):
                    start = loc.get('start', {})
                    end = loc.get('end', {})
                    if not isinstance(start, dict):
                        start = {}
                    if not isinstance(end, dict):
                        end = {}
                
                line = start.get('line', 0) if start else 0
                column = start.get('column', 0) if start else 0
                
                # 提取代码片段
                range_info = node.get('range', [])
                code = None
                if isinstance(range_info, list) and len(range_info) >= 2:
                    try:
                        code = js_code[range_info[0]:range_info[1]]
                    except (IndexError, TypeError):
                        pass
                
                calls.append({
                    'name': call_name,
                    'line': line,
                    'column': column,
                    'code': code,
                })
        
        # 构造函数调用: new Class()
        elif node_type == 'NewExpression':
            callee = node.get('callee', {})
            call_name = _resolve_callee_name(callee)
            
            if call_name:
                # 提取位置信息
                loc = node.get('loc', {})
                start = {}
                if isinstance(loc, dict):
                    start = loc.get('start', {})
                    if not isinstance(start, dict):
                        start = {}
                
                line = start.get('line', 0) if start else 0
                column = start.get('column', 0) if start else 0
                
                # 提取代码片段
                range_info = node.get('range', [])
                code = None
                if isinstance(range_info, list) and len(range_info) >= 2:
                    try:
                        code = js_code[range_info[0]:range_info[1]]
                    except (IndexError, TypeError):
                        pass
                
                calls.append({
                    'name': f"new {call_name}",
                    'line': line,
                    'column': column,
                    'code': code,
                })
        
        # 递归遍历所有子节点
        for key, value in node.items():
            if key in ('loc', 'range', 'type'):
                continue
            
            if isinstance(value, dict):
                traverse(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        traverse(item)
    
    try:
        # 处理不同的 AST 格式
        body = ast_tree.get('body', [])
        if not body:
            body = ast_tree
        
        if isinstance(body, list):
            for node in body:
                if isinstance(node, dict):
                    traverse(node)
        elif isinstance(body, dict):
            traverse(body)
        else:
            traverse(ast_tree)
    except Exception as e:
        logger.warning(f"提取调用失败: {e}")
    
    return calls


def build_call_graph(functions: List[Dict], calls: List[Dict]) -> Dict[str, Set[str]]:
    """
    构建调用图：{ caller_name -> set(callee_names) }
    
    注意：只能构建"在同一个文件中且函数名能静态解析"的调用关系
    
    Args:
        functions: 函数定义列表（来自 extract_functions_from_ast）
        calls: 函数调用列表（来自 extract_calls_from_ast）
    
    Returns:
        调用图字典 {函数名: set(被调用的函数名列表)}
    """
    call_graph = {f.get('name'): set() for f in functions if f.get('name')}
    
    # 建立函数名到所在行号范围的映射（用于判断调用发生在哪个函数内）
    func_ranges = {}
    for f in functions:
        func_name = f.get('name')
        if not func_name:
            continue
        
        # 尝试从不同字段获取行号范围
        start_line = f.get('start_line', 0)
        end_line = f.get('end_line', 0)
        
        # 如果没有，尝试从 loc 获取
        if not start_line or not end_line:
            loc = f.get('loc', {})
            if isinstance(loc, dict):
                start_loc = loc.get('start', {})
                end_loc = loc.get('end', {})
                if isinstance(start_loc, dict):
                    start_line = start_loc.get('line', 0)
                if isinstance(end_loc, dict):
                    end_line = end_loc.get('line', 0)
        
        if start_line and end_line:
            func_ranges[func_name] = (start_line, end_line)
    
    # 根据行号判断调用发生在哪个函数内
    def find_containing_function(line: int) -> Optional[str]:
        """根据行号找到包含该行的函数"""
        if not line:
            return None
        for name, (start, end) in func_ranges.items():
            if start <= line <= end:
                return name
        return None
    
    # 遍历所有调用，建立调用关系
    for call in calls:
        caller = find_containing_function(call.get('line', 0))
        callee = call.get('name', '')
        
        # 处理 "new ClassName" 格式
        if callee.startswith('new '):
            callee = callee[4:]  # 去掉 "new " 前缀
        
        # 如果调用者和被调用者都在函数列表中，建立调用关系
        if caller and callee:
            # 检查被调用者是否是已知函数（简单匹配，支持完整路径如 obj.method）
            # 如果 callee 是完整路径（如 obj.method），也检查是否匹配 obj.method 或 method
            if callee in call_graph:
                call_graph[caller].add(callee)
            else:
                # 尝试匹配部分路径（如 obj.method 可能匹配 method）
                for func_name in call_graph.keys():
                    if callee.endswith('.' + func_name) or callee == func_name:
                        call_graph[caller].add(func_name)
                        break
    
    return call_graph


def _extract_function_info(node: Dict, func_name: str, js_code: str, func_type: str) -> Optional[Dict]:
    """从 AST 节点提取函数信息"""
    try:
        loc = node.get('loc', {})
        range_info = node.get('range', [])
        
        # 提取行号
        if loc and isinstance(loc, dict):
            start_loc = loc.get('start', {})
            end_loc = loc.get('end', {})
            start_line = start_loc.get('line', 0) if isinstance(start_loc, dict) else 0
            end_line = end_loc.get('line', 0) if isinstance(end_loc, dict) else 0
        else:
            start_line = 0
            end_line = 0
        
        # 提取函数体代码
        body = node.get('body', {})
        func_code = ""
        
        if isinstance(body, dict):
            body_range = body.get('range', [])
            if body_range and isinstance(body_range, list) and len(body_range) >= 2:
                try:
                    func_code = js_code[body_range[0]:body_range[1]]
                except (IndexError, TypeError):
                    pass
        
        # 如果没有 range，尝试使用整个节点的 range
        if not func_code and range_info and isinstance(range_info, list) and len(range_info) >= 2:
            try:
                func_code = js_code[range_info[0]:range_info[1]]
            except (IndexError, TypeError):
                pass
        
        # 提取参数
        params = node.get('params', [])
        param_names = []
        if isinstance(params, list):
            for param in params:
                if isinstance(param, dict):
                    param_id = param.get('id') or param.get('name')
                    if isinstance(param_id, dict):
                        param_names.append(param_id.get('name', ''))
                    elif isinstance(param_id, str):
                        param_names.append(param_id)
                elif isinstance(param, str):
                    param_names.append(param)
        
        return {
            'type': 'function_definition',
            'name': func_name,
            'func_type': func_type,  # declaration, expression, method
            'start_line': start_line,
            'end_line': end_line,
            'code': func_code[:500] if func_code else "",  # 限制长度
            'full_code': func_code,
            'params': param_names,
            'ast_node': node,  # 保存 AST 节点用于后续分析
        }
    except Exception as e:
        logger.warning(f"提取函数信息失败: {func_name}, {e}")
        return None


def _resolve_callee_name(callee: Dict) -> Optional[str]:
    """
    解析被调用者名称，支持 a.b.c、变量等
    
    返回完整路径，如：
    - Identifier: "func" -> "func"
    - MemberExpression: obj.method() -> "obj.method"
    - MemberExpression: a.b.c() -> "a.b.c"
    """
    if not isinstance(callee, dict):
        return None
    
    ctype = callee.get('type', '')
    
    # 简单标识符: name()
    if ctype == 'Identifier':
        return callee.get('name', '')
    
    # 成员表达式: obj.method() 或 a.b.c()
    elif ctype == 'MemberExpression':
        parts = []
        current = callee
        
        # 递归解析 MemberExpression 链
        while current and isinstance(current, dict) and current.get('type') == 'MemberExpression':
            prop = current.get('property', {})
            if isinstance(prop, dict):
                if prop.get('type') == 'Identifier':
                    parts.append(prop.get('name', ''))
                elif prop.get('type') == 'Literal':
                    # obj['method']() 的情况
                    parts.append(str(prop.get('value', '')))
                elif 'name' in prop:
                    parts.append(prop.get('name', ''))
            elif isinstance(prop, str):
                parts.append(prop)
            
            # 继续解析 object 部分
            current = current.get('object', {})
        
        # 处理最后的对象部分（可能是 Identifier 或其他）
        if current and isinstance(current, dict):
            if current.get('type') == 'Identifier':
                parts.append(current.get('name', ''))
            elif current.get('type') == 'MemberExpression':
                # 嵌套的 MemberExpression，递归处理
                nested_name = _resolve_callee_name(current)
                if nested_name:
                    parts.append(nested_name)
        
        # 反转列表并连接（因为是从右到左解析的）
        if parts:
            return '.'.join(reversed(parts))
    
    return None


def _extract_call_name(callee: Dict) -> Optional[str]:
    """
    从调用表达式提取函数名（向后兼容的别名）
    
    注意：此函数只返回属性名，不返回完整路径
    建议使用 _resolve_callee_name 获取完整路径
    """
    full_name = _resolve_callee_name(callee)
    if full_name:
        # 如果是完整路径，只返回最后一部分（向后兼容）
        if '.' in full_name:
            return full_name.split('.')[-1]
        return full_name
    return None


def parse_function_locally(func_code: str, func_name: str = "") -> Optional[Dict]:
    """
    局部 AST 解析：只解析单个函数的代码
    
    优势：
    - 代码量小（通常几千字节），解析成功率高
    - 即使失败也不影响其他函数
    - 符合工业级逆向工具的做法
    
    Args:
        func_code: 函数代码（应该只包含单个函数及其必要上下文）
        func_name: 函数名（用于日志）
    
    Returns:
        AST 树（字典格式），如果解析失败返回 None
    """
    if not func_code or not func_code.strip():
        return None
    
    # 限制函数代码长度（避免过大导致解析失败）
    MAX_FUNC_LENGTH = 50000  # 50KB
    if len(func_code) > MAX_FUNC_LENGTH:
        logger.debug(f"函数代码过长 ({len(func_code):,} 字符)，截断到 {MAX_FUNC_LENGTH:,} 字符")
        func_code = func_code[:MAX_FUNC_LENGTH]
    
    # 预处理
    preprocessed_code = preprocess_js_for_ast(func_code)
    
    # 尝试解析
    if _ESPRIMA_AVAILABLE:
        try:
            import esprima
            tree = esprima.parseScript(preprocessed_code, loc=True, range=True)
            if hasattr(tree, 'toDict'):
                ast_dict = tree.toDict()
            elif hasattr(tree, '__dict__'):
                ast_dict = _ast_to_dict(tree)
            else:
                ast_dict = tree
            logger.debug(f"局部 AST 解析成功: {func_name or 'anonymous'} ({len(func_code):,} 字符)")
            return ast_dict
        except Exception as e:
            logger.debug(f"局部 AST 解析失败: {func_name or 'anonymous'}: {str(e)[:100]}")
    
    # 回退到 pyjsparser
    if _PYJSPARSER_AVAILABLE:
        try:
            import pyjsparser
            parser = pyjsparser.PyJsParser()
            tree = parser.parse(preprocessed_code)
            logger.debug(f"局部 AST 解析成功 (pyjsparser): {func_name or 'anonymous'}")
            return tree
        except Exception as e:
            logger.debug(f"局部 AST 解析失败 (pyjsparser): {func_name or 'anonymous'}: {str(e)[:100]}")
    
    return None


def extract_function_body_precisely(js_code: str, func_info: Dict) -> Optional[str]:
    """
    精准提取函数体代码
    
    根据函数的位置信息（start/end 或 loc），精准提取函数代码
    包含必要的上下文（闭包变量等）
    
    Args:
        js_code: 完整的 JS 代码
        func_info: 函数信息字典，包含 'start', 'end', 'loc' 或 'range' 字段
    
    Returns:
        函数代码字符串，如果提取失败返回 None
    """
    try:
        # 尝试从 range 字段获取位置
        if 'range' in func_info and len(func_info['range']) >= 2:
            start = func_info['range'][0]
            end = func_info['range'][1]
            return js_code[start:end]
        
        # 尝试从 loc 字段计算位置
        if 'loc' in func_info:
            loc = func_info['loc']
            start_loc = loc.get('start', {})
            end_loc = loc.get('end', {})
            
            if 'line' in start_loc and 'line' in end_loc:
                # 需要将行号转换为字符位置（简化版：按行分割）
                lines = js_code.split('\n')
                start_line = start_loc['line'] - 1  # 转换为 0-based
                end_line = end_loc['line'] - 1
                
                if 0 <= start_line < len(lines) and 0 <= end_line < len(lines):
                    # 提取相关行
                    selected_lines = lines[start_line:end_line + 1]
                    # 处理列偏移（简化版：忽略列偏移）
                    return '\n'.join(selected_lines)
        
        # 如果都没有，尝试从代码中提取（使用函数名）
        func_name = func_info.get('name', '')
        if func_name:
            # 使用正则表达式查找函数定义
            pattern = rf'function\s+{re.escape(func_name)}\s*\([^)]*\)\s*\{{'
            match = re.search(pattern, js_code)
            if match:
                # 找到函数开始位置，需要找到匹配的大括号
                start_pos = match.end() - 1  # 大括号位置
                brace_count = 0
                in_string = False
                string_char = None
                
                for i in range(start_pos, len(js_code)):
                    char = js_code[i]
                    
                    # 处理字符串
                    if char in ('"', "'", '`') and (i == 0 or js_code[i-1] != '\\'):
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
                                return js_code[match.start():i+1]
        
        logger.debug(f"无法提取函数体: {func_info.get('name', 'unknown')}")
        return None
        
    except Exception as e:
        logger.debug(f"提取函数体失败: {e}")
        return None


def is_ast_available() -> bool:
    """检查 AST 解析器是否可用"""
    return _ESPRIMA_AVAILABLE or _PYJSPARSER_AVAILABLE
