"""
教学版高级去混淆节点

专注于教学目的：识别打包工具、定位混淆技术、生成教学报告。
不涉及AI还原、代码替换等可能有害的操作。
"""
from typing import Dict, List

from ..state import JSReverseState
from ..utils.logger import get_logger
from ..utils.bundler_detector import (
    detect_bundler,
    locate_string_array,
    locate_control_flow_flattening,
    locate_object_property_mangling,
)

logger = get_logger(__name__)


def advanced_deobfuscation_node_educational(state: JSReverseState) -> JSReverseState:
    """
    教学版高级去混淆节点
    
    专注于教学目的：识别打包工具、定位混淆技术、生成教学报告。
    不涉及AI还原、代码替换等可能有害的操作。
    """
    js_code = state.get("all_js_code", "")
    
    if not js_code:
        logger.warning("没有JS代码可分析")
        return state
    
    logger.info("=" * 60)
    logger.info("开始教学版高级去混淆分析")
    logger.info("=" * 60)
    
    # 1. 识别打包工具
    logger.info("步骤1: 识别打包工具...")
    bundler_info = detect_bundler(js_code)
    logger.info(f"检测到打包工具: {bundler_info['bundler']} (置信度: {bundler_info['confidence']:.2f})")
    logger.info(f"混淆技术: {', '.join(bundler_info['obfuscation_techniques'])}")
    
    state["bundler_info"] = bundler_info
    
    # 2. 定位关键混淆部分（教学版，只定位不还原）
    logger.info("步骤2: 定位关键混淆部分...")
    obfuscation_targets = []
    
    # 2.1 字符串数组
    if "string_array" in bundler_info["obfuscation_techniques"]:
        logger.info("定位字符串数组...")
        string_array_info = locate_string_array(js_code)
        if string_array_info:
            # 计算行号
            start_line = js_code[:string_array_info.get("array_start", 0)].count('\n') + 1
            end_line = js_code[:string_array_info.get("array_end", 0)].count('\n') + 1
            
            obfuscation_targets.append({
                "type": "string_array",
                "name": string_array_info["array_var"],
                "code": string_array_info.get("decrypt_function_code", ""),
                "start": string_array_info.get("array_start", 0),
                "end": string_array_info.get("array_end", 0),
                "start_line": start_line,
                "end_line": end_line,
                "usage_count": string_array_info.get("usage_count", 0),
            })
            logger.info(f"  找到字符串数组: {string_array_info['array_var']} (使用 {string_array_info['usage_count']} 次, 第 {start_line}-{end_line} 行)")
    
    # 2.2 控制流平坦化
    if "control_flow_flattening" in bundler_info["obfuscation_techniques"]:
        logger.info("定位控制流平坦化核心...")
        cff_info = locate_control_flow_flattening(js_code)
        if cff_info:
            start_line = js_code[:cff_info.get("start", 0)].count('\n') + 1
            end_line = js_code[:cff_info.get("end", 0)].count('\n') + 1
            
            obfuscation_targets.append({
                "type": "control_flow_flattening",
                "name": cff_info["function_name"],
                "code": cff_info["function_code"],
                "start": cff_info.get("start", 0),
                "end": cff_info.get("end", 0),
                "start_line": start_line,
                "end_line": end_line,
                "switch_count": cff_info.get("switch_count", 0),
                "case_count": cff_info.get("case_count", 0),
            })
            logger.info(f"  找到控制流平坦化函数: {cff_info['function_name']} ({cff_info['switch_count']} 个switch, {cff_info['case_count']} 个case, 第 {start_line}-{end_line} 行)")
    
    # 2.3 对象属性混淆
    if "object_property_mangling" in bundler_info["obfuscation_techniques"]:
        logger.info("定位对象属性混淆表...")
        obj_mangling_info = locate_object_property_mangling(js_code)
        if obj_mangling_info:
            start_line = js_code[:obj_mangling_info.get("start", 0)].count('\n') + 1
            end_line = js_code[:obj_mangling_info.get("end", 0)].count('\n') + 1
            
            obfuscation_targets.append({
                "type": "object_property_mangling",
                "name": obj_mangling_info["object_var"],
                "code": obj_mangling_info["object_code"],
                "start": obj_mangling_info.get("start", 0),
                "end": obj_mangling_info.get("end", 0),
                "start_line": start_line,
                "end_line": end_line,
                "property_count": obj_mangling_info.get("property_count", 0),
            })
            logger.info(f"  找到对象属性混淆表: {obj_mangling_info['object_var']} ({obj_mangling_info['property_count']} 个属性, 第 {start_line}-{end_line} 行)")
    
    state["obfuscation_targets"] = obfuscation_targets
    
    if not obfuscation_targets:
        logger.warning("未找到关键混淆部分")
    
    logger.info("=" * 60)
    logger.info("教学版高级去混淆分析完成")
    logger.info("=" * 60)
    
    return state
