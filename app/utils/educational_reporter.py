"""
教育风格报告生成器

生成适合教学和学习的分析报告，包含：
- 混淆类型解释
- 原理简述
- 手工还原建议步骤
- 推荐阅读链接
"""

from typing import Dict, List, Optional
from pathlib import Path
from datetime import datetime

from .logger import get_logger

logger = get_logger(__name__)


def generate_educational_report(
    bundler_info: Dict,
    obfuscation_targets: List[Dict],
    sample_info: Optional[Dict] = None,
    level: Optional[int] = None,
) -> str:
    """
    生成教育风格的分析报告
    
    Args:
        bundler_info: 打包工具检测信息
        obfuscation_targets: 混淆目标列表
        sample_info: 样例信息（如果使用内置样例）
        level: 关卡等级
    
    Returns:
        格式化的报告文本
    """
    report_lines = []
    
    # 报告头部
    report_lines.append("=" * 80)
    report_lines.append("JavaScript 混淆技术学习报告")
    report_lines.append("=" * 80)
    report_lines.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    
    # 样例信息（如果使用内置样例）
    if sample_info:
        report_lines.append(f"【学习关卡】Level {level}: {sample_info['name']}")
        report_lines.append(f"难度等级: {sample_info['difficulty']}")
        report_lines.append(f"描述: {sample_info['description']}")
        report_lines.append("")
    
    # 打包工具识别
    report_lines.append("【1. 打包工具识别】")
    report_lines.append("-" * 80)
    bundler = bundler_info.get("bundler", "unknown")
    confidence = bundler_info.get("confidence", 0.0)
    
    if bundler != "unknown":
        report_lines.append(f"检测到打包工具: {bundler.upper()}")
        report_lines.append(f"置信度: {confidence:.1%}")
    else:
        report_lines.append("未检测到明显的打包工具特征")
        report_lines.append("（可能是原生JavaScript或使用了未知的打包工具）")
    
    report_lines.append("")
    
    # 混淆技术检测
    report_lines.append("【2. 混淆技术检测】")
    report_lines.append("-" * 80)
    techniques = bundler_info.get("obfuscation_techniques", [])
    
    if techniques:
        report_lines.append(f"检测到 {len(techniques)} 种混淆技术:")
        for i, tech in enumerate(techniques, 1):
            tech_info = get_technique_info(tech)
            report_lines.append(f"  {i}. {tech_info['name']}")
            report_lines.append(f"     说明: {tech_info['description']}")
            report_lines.append(f"     原理: {tech_info['principle']}")
            report_lines.append("")
    else:
        report_lines.append("未检测到明显的混淆技术")
        report_lines.append("（代码可能是未混淆的，或使用了未知的混淆技术）")
    
    report_lines.append("")
    
    # 混淆目标定位
    if obfuscation_targets:
        report_lines.append("【3. 混淆目标定位】")
        report_lines.append("-" * 80)
        
        for i, target in enumerate(obfuscation_targets, 1):
            target_type = target.get("type", "unknown")
            target_name = target.get("name", "unknown")
            
            report_lines.append(f"目标 {i}: {target_type}")
            report_lines.append(f"  变量/函数名: {target_name}")
            
            if "start" in target and "end" in target:
                start = target["start"]
                end = target["end"]
                # 计算行号（粗略估算）
                start_line = target.get("start_line", "N/A")
                end_line = target.get("end_line", "N/A")
                report_lines.append(f"  位置: 第 {start_line} 行 - 第 {end_line} 行")
            
            if "usage_count" in target:
                report_lines.append(f"  使用次数: {target['usage_count']} 次")
            
            if "switch_count" in target:
                report_lines.append(f"  Switch语句数: {target['switch_count']}")
                report_lines.append(f"  Case语句数: {target['case_count']}")
            
            if "property_count" in target:
                report_lines.append(f"  属性数量: {target['property_count']}")
            
            report_lines.append("")
    
    # 学习建议
    report_lines.append("【4. 学习建议】")
    report_lines.append("-" * 80)
    
    suggestions = generate_learning_suggestions(techniques, obfuscation_targets)
    for i, suggestion in enumerate(suggestions, 1):
        report_lines.append(f"{i}. {suggestion}")
    
    report_lines.append("")
    
    # 手工还原步骤
    report_lines.append("【5. 手工还原建议步骤】")
    report_lines.append("-" * 80)
    
    steps = generate_deobfuscation_steps(techniques, obfuscation_targets)
    for i, step in enumerate(steps, 1):
        report_lines.append(f"步骤 {i}: {step['title']}")
        report_lines.append(f"  {step['description']}")
        if step.get('example'):
            report_lines.append(f"  示例: {step['example']}")
        report_lines.append("")
    
    # 标准答案（如果使用内置样例）
    if sample_info and "answers" in sample_info:
        report_lines.append("【6. 标准答案（参考答案）】")
        report_lines.append("-" * 80)
        answers = sample_info["answers"]
        
        report_lines.append("📦 打包工具:")
        bundler_answer = answers.get('bundler', '未知')
        report_lines.append(f"  答案: {bundler_answer}")
        if "bundler_detection_note" in answers:
            report_lines.append(f"  说明: {answers['bundler_detection_note']}")
        if "detection_difficulty" in answers:
            report_lines.append(f"  检测难度: {answers['detection_difficulty']}")
        report_lines.append("")
        
        report_lines.append("🔍 混淆技术:")
        expected_techniques = answers.get("obfuscation_techniques", [])
        if expected_techniques:
            report_lines.append(f"  答案: {', '.join(expected_techniques)}")
            # 对比检测结果
            detected_techniques = set(techniques)
            expected_techniques_set = set(expected_techniques)
            if detected_techniques == expected_techniques_set:
                report_lines.append("  ✅ 检测结果正确！")
            else:
                missing = expected_techniques_set - detected_techniques
                extra = detected_techniques - expected_techniques_set
                if missing:
                    report_lines.append(f"  ⚠️  未检测到: {', '.join(missing)}")
                if extra:
                    report_lines.append(f"  ⚠️  额外检测到: {', '.join(extra)}")
        report_lines.append("")
        
        # 打包工具对比（如果有检测结果）
        detected_bundler = bundler_info.get("bundler", "unknown")
        expected_bundler = answers.get("bundler", "").lower()
        # 处理Vite/Rollup的情况（Vite生产模式使用Rollup）
        if "vite" in expected_bundler.lower() or "rollup" in expected_bundler.lower():
            if detected_bundler in ["vite", "rollup"]:
                report_lines.append("  ✅ 打包工具检测正确！（Vite生产模式使用Rollup打包，检测到Rollup是正常的）")
            elif detected_bundler == "unknown":
                report_lines.append("  ⚠️  未检测到打包工具（Vite/Rollup打包后特征不明显，这是正常的）")
        elif detected_bundler == expected_bundler.lower() or (expected_bundler == "原生javascript（无打包工具）" and detected_bundler == "unknown"):
            report_lines.append("  ✅ 打包工具检测正确！")
        else:
            report_lines.append(f"  ⚠️  检测结果: {detected_bundler.upper()}，期望: {expected_bundler}")
        report_lines.append("")
        
        # 字符串数组答案
        if "string_array_var" in answers:
            report_lines.append("📝 字符串数组:")
            report_lines.append(f"  变量名: {answers['string_array_var']}")
            if "string_array_location" in answers:
                report_lines.append(f"  位置: {answers['string_array_location']}")
            if "decrypt_function" in answers:
                report_lines.append(f"  解密函数: {answers['decrypt_function']}")
            report_lines.append("")
        
        # 控制流平坦化答案
        if "control_flow_function" in answers:
            report_lines.append("🔄 控制流平坦化:")
            report_lines.append(f"  函数名: {answers['control_flow_function']}")
            if "switch_cases" in answers:
                report_lines.append(f"  Switch Case数量: {answers['switch_cases']}")
            report_lines.append("")
        
        # 加密库答案
        if "crypto_library" in answers or "crypto_methods" in answers:
            report_lines.append("🔐 加密库:")
            if "crypto_library" in answers:
                report_lines.append(f"  库名: {answers['crypto_library']}")
            if "crypto_methods" in answers:
                methods = answers["crypto_methods"]
                if isinstance(methods, list):
                    report_lines.append(f"  加密方法: {', '.join(methods)}")
                else:
                    report_lines.append(f"  加密方法: {methods}")
            report_lines.append("")
        
        # WebAssembly答案
        if "wasm_function" in answers:
            report_lines.append("⚙️  WebAssembly:")
            report_lines.append(f"  加载函数: {answers['wasm_function']}")
            if "wasm_exports" in answers:
                exports = answers["wasm_exports"]
                if isinstance(exports, list):
                    report_lines.append(f"  导出函数: {', '.join(exports)}")
            report_lines.append("")
        
        # 对象属性混淆答案
        if "object_mangling_var" in answers:
            report_lines.append("🔧 对象属性混淆:")
            report_lines.append(f"  对象变量: {answers['object_mangling_var']}")
            report_lines.append("")
        
        report_lines.append("💡 提示: 请对比您的检测结果与标准答案，找出差异并学习改进！")
        report_lines.append("")
    
    # 推荐阅读
    report_lines.append("【7. 推荐阅读资源】")
    report_lines.append("-" * 80)
    
    resources = get_recommended_resources(techniques)
    for resource in resources:
        report_lines.append(f"• {resource['title']}")
        report_lines.append(f"  {resource['url']}")
        report_lines.append(f"  说明: {resource['description']}")
        report_lines.append("")
    
    report_lines.append("=" * 80)
    report_lines.append("报告结束")
    report_lines.append("=" * 80)
    
    return "\n".join(report_lines)


def get_technique_info(technique: str) -> Dict:
    """获取混淆技术的详细信息"""
    techniques_info = {
        "string_array": {
            "name": "字符串数组混淆",
            "description": "将代码中的字符串提取到一个数组中，通过索引访问",
            "principle": "通过将字符串集中存储，然后使用数字索引访问，使代码中的字符串不可读。通常配合解密函数使用。",
        },
        "control_flow_flattening": {
            "name": "控制流平坦化",
            "description": "将正常的控制流（if-else、for循环等）转换为switch-case结构",
            "principle": "使用while循环和switch语句重构代码流程，使代码执行顺序难以追踪。",
        },
        "object_property_mangling": {
            "name": "对象属性混淆",
            "description": "将对象属性名混淆为短字符串或数字",
            "principle": "通过将属性名映射到短字符串，减少代码可读性。",
        },
        "dead_code": {
            "name": "死代码注入",
            "description": "插入永远不会执行的代码，干扰分析",
            "principle": "通过添加if(false)等永远不会执行的代码块，增加代码复杂度。",
        },
        "variable_mangling": {
            "name": "变量名混淆",
            "description": "将变量名替换为短字符串（如a, b, c）",
            "principle": "通过使用无意义的短变量名，降低代码可读性。",
        },
        "domain_lock": {
            "name": "域名锁定",
            "description": "检查代码运行环境，限制在特定域名下执行",
            "principle": "通过检查location.hostname等，确保代码只在指定域名下运行。",
        },
        "crypto_library": {
            "name": "加密库使用",
            "description": "使用标准加密库（如CryptoJS）进行加密操作",
            "principle": "使用成熟的加密库（如CryptoJS、jsencrypt等）实现加密功能。",
        },
    }
    
    return techniques_info.get(technique, {
        "name": technique,
        "description": "未知的混淆技术",
        "principle": "需要进一步研究",
    })


def generate_learning_suggestions(techniques: List[str], targets: List[Dict]) -> List[str]:
    """生成学习建议"""
    suggestions = []
    
    if "string_array" in techniques:
        suggestions.append("学习字符串数组混淆：理解如何通过数组索引访问字符串，尝试手动还原字符串数组")
        suggestions.append("练习：编写脚本批量替换字符串数组的索引访问为原始字符串")
    
    if "control_flow_flattening" in techniques:
        suggestions.append("学习控制流平坦化：理解switch-case结构如何重构代码流程")
        suggestions.append("练习：尝试将平坦化的代码还原为正常的if-else结构")
    
    if "crypto_library" in techniques:
        suggestions.append("学习加密库使用：了解CryptoJS、jsencrypt等常见加密库的API")
        suggestions.append("练习：在浏览器控制台中测试加密库的功能")
    
    if not suggestions:
        suggestions.append("代码可能未混淆或使用了未知技术，建议先学习基础的JavaScript混淆技术")
    
    return suggestions


def generate_deobfuscation_steps(techniques: List[str], targets: List[Dict]) -> List[Dict]:
    """生成手工还原步骤"""
    steps = []
    
    if "string_array" in techniques:
        steps.append({
            "title": "定位并提取字符串数组",
            "description": "找到代码中的字符串数组定义，通常是一个包含大量字符串的大数组",
            "example": "查找类似 var _0x5f4a = ['sign', 'token', ...] 的代码",
        })
        steps.append({
            "title": "定位解密函数",
            "description": "找到使用字符串数组的解密函数，通常包含数组索引访问逻辑",
            "example": "查找类似 function _0x3d2a(_0x1a2b) { return _0x5f4a[_0x1a2b]; } 的函数",
        })
        steps.append({
            "title": "批量替换字符串访问",
            "description": "编写脚本，将所有数组索引访问替换为原始字符串",
            "example": "将 _0x5f4a[0] 替换为 'sign'",
        })
    
    if "control_flow_flattening" in techniques:
        steps.append({
            "title": "定位控制流调度器",
            "description": "找到包含大量switch-case的函数，这通常是控制流平坦化的核心",
            "example": "查找包含 while(true) { switch(...) { case 0: ... } } 的函数",
        })
        steps.append({
            "title": "分析状态转换",
            "description": "理解状态变量如何在不同case之间转换，还原原始的控制流",
            "example": "追踪 _0x1a2b 变量的值变化，理解代码执行顺序",
        })
        steps.append({
            "title": "还原为正常结构",
            "description": "将switch-case结构还原为if-else或for循环等正常结构",
            "example": "将 case 0: ... case 1: ... 还原为 if (...) { ... } else { ... }",
        })
    
    if "crypto_library" in techniques:
        steps.append({
            "title": "识别加密库",
            "description": "查找代码中使用的加密库（如CryptoJS、jsencrypt等）",
            "example": "搜索 CryptoJS.MD5、CryptoJS.SHA256 等关键字",
        })
        steps.append({
            "title": "理解加密流程",
            "description": "分析加密函数的输入参数和输出结果，理解加密流程",
            "example": "追踪 CryptoJS.MD5(data).toString() 的调用链",
        })
    
    if not steps:
        steps.append({
            "title": "基础分析",
            "description": "使用浏览器开发者工具分析代码执行流程",
            "example": "在关键函数处设置断点，观察变量值",
        })
    
    return steps


def get_recommended_resources(techniques: List[str]) -> List[Dict]:
    """获取推荐阅读资源"""
    resources = [
        {
            "title": "javascript-obfuscator GitHub",
            "url": "https://github.com/javascript-obfuscator/javascript-obfuscator",
            "description": "了解JavaScript混淆工具的原理和使用方法",
        },
        {
            "title": "MDN Web Docs - JavaScript",
            "url": "https://developer.mozilla.org/zh-CN/docs/Web/JavaScript",
            "description": "JavaScript基础语法和API参考",
        },
        {
            "title": "CryptoJS 文档",
            "url": "https://cryptojs.gitbook.io/docs/",
            "description": "学习CryptoJS加密库的使用方法",
        },
    ]
    
    if "control_flow_flattening" in techniques:
        resources.append({
            "title": "控制流平坦化技术解析",
            "url": "https://github.com/javascript-obfuscator/javascript-obfuscator",
            "description": "了解控制流平坦化的实现原理",
        })
    
    return resources


def save_report_to_file(report: str, output_path: Optional[Path] = None) -> Path:
    """
    将报告保存到文件
    
    Args:
        report: 报告内容
        output_path: 输出路径（可选）
    
    Returns:
        保存的文件路径
    """
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path("outputs") / "reports" / f"report_{timestamp}.txt"
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    
    logger.info(f"报告已保存到: {output_path}")
    return output_path


def generate_html_report(
    bundler_info: Dict,
    obfuscation_targets: List[Dict],
    sample_info: Optional[Dict] = None,
    level: Optional[int] = None,
) -> str:
    """
    生成HTML格式的教育报告（更美观，支持代码高亮）
    
    Args:
        bundler_info: 打包工具检测信息
        obfuscation_targets: 混淆目标列表
        sample_info: 样例信息（如果使用内置样例）
        level: 关卡等级
    
    Returns:
        HTML格式的报告
    """
    html_parts = []
    
    # HTML头部
    html_parts.append("""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JavaScript混淆技术学习报告</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            margin-bottom: 15px;
            padding-left: 10px;
            border-left: 4px solid #3498db;
        }
        h3 {
            color: #555;
            margin-top: 20px;
            margin-bottom: 10px;
        }
        .info-box {
            background: #e8f4f8;
            border-left: 4px solid #3498db;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }
        .success-box {
            background: #d4edda;
            border-left: 4px solid #28a745;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }
        .warning-box {
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }
        .technique-item {
            background: #f8f9fa;
            padding: 15px;
            margin: 10px 0;
            border-radius: 4px;
            border: 1px solid #dee2e6;
        }
        .technique-item h4 {
            color: #495057;
            margin-bottom: 8px;
        }
        .code-block {
            background: #282c34;
            color: #abb2bf;
            padding: 15px;
            border-radius: 4px;
            overflow-x: auto;
            font-family: 'Consolas', 'Monaco', monospace;
            font-size: 14px;
            margin: 10px 0;
        }
        .step-item {
            background: #f8f9fa;
            padding: 12px;
            margin: 8px 0;
            border-left: 3px solid #6c757d;
            border-radius: 4px;
        }
        .step-item strong {
            color: #495057;
        }
        .resource-link {
            color: #3498db;
            text-decoration: none;
            padding: 8px 12px;
            display: inline-block;
            margin: 5px;
            background: #e8f4f8;
            border-radius: 4px;
            transition: background 0.3s;
        }
        .resource-link:hover {
            background: #d1ecf1;
        }
        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
            margin-left: 10px;
        }
        .badge-primary { background: #3498db; color: white; }
        .badge-success { background: #28a745; color: white; }
        .badge-warning { background: #ffc107; color: #333; }
        .badge-danger { background: #dc3545; color: white; }
        .meta-info {
            color: #6c757d;
            font-size: 14px;
            margin-bottom: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }
        table th, table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #dee2e6;
        }
        table th {
            background: #f8f9fa;
            font-weight: 600;
            color: #495057;
        }
    </style>
</head>
<body>
    <div class="container">""")
    
    # 报告标题
    html_parts.append(f"""
        <h1>📚 JavaScript 混淆技术学习报告</h1>
        <div class="meta-info">
            <strong>生成时间:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    """)
    
    # 样例信息
    if sample_info:
        difficulty_colors = {
            "入门": "badge-success",
            "初级": "badge-primary",
            "中级": "badge-warning",
            "高级": "badge-warning",
            "专家": "badge-danger",
        }
        badge_class = difficulty_colors.get(sample_info.get("difficulty", ""), "badge-primary")
        
        html_parts.append(f"""
        <div class="info-box">
            <h3>🎯 学习关卡</h3>
            <p><strong>Level {level}:</strong> {sample_info['name']}</p>
            <p><strong>难度:</strong> <span class="badge {badge_class}">{sample_info['difficulty']}</span></p>
            <p><strong>描述:</strong> {sample_info['description']}</p>
        </div>
        """)
    
    # 打包工具识别
    html_parts.append("""
        <h2>📦 1. 打包工具识别</h2>
    """)
    bundler = bundler_info.get("bundler", "unknown")
    confidence = bundler_info.get("confidence", 0.0)
    
    if bundler != "unknown":
        html_parts.append(f"""
        <div class="success-box">
            <p><strong>检测到打包工具:</strong> {bundler.upper()}</p>
            <p><strong>置信度:</strong> {confidence:.1%}</p>
        </div>
        """)
    else:
        html_parts.append("""
        <div class="warning-box">
            <p>未检测到明显的打包工具特征</p>
            <p>（可能是原生JavaScript或使用了未知的打包工具）</p>
        </div>
        """)
    
    # 混淆技术检测
    html_parts.append("""
        <h2>🔍 2. 混淆技术检测</h2>
    """)
    techniques = bundler_info.get("obfuscation_techniques", [])
    
    if techniques:
        html_parts.append(f"""
        <p>检测到 <strong>{len(techniques)}</strong> 种混淆技术:</p>
        """)
        for tech in techniques:
            tech_info = get_technique_info(tech)
            html_parts.append(f"""
            <div class="technique-item">
                <h4>🔸 {tech_info['name']}</h4>
                <p><strong>说明:</strong> {tech_info['description']}</p>
                <p><strong>原理:</strong> {tech_info['principle']}</p>
            </div>
            """)
    else:
        html_parts.append("""
        <div class="warning-box">
            <p>未检测到明显的混淆技术</p>
            <p>（代码可能是未混淆的，或使用了未知的混淆技术）</p>
        </div>
        """)
    
    # 混淆目标定位
    if obfuscation_targets:
        html_parts.append("""
            <h2>🎯 3. 混淆目标定位</h2>
        """)
        for i, target in enumerate(obfuscation_targets, 1):
            target_type = target.get("type", "unknown")
            target_name = target.get("name", "unknown")
            
            html_parts.append(f"""
            <div class="technique-item">
                <h4>目标 {i}: {target_type}</h4>
                <p><strong>变量/函数名:</strong> <code>{target_name}</code></p>
            """)
            
            if "start_line" in target and "end_line" in target:
                html_parts.append(f"""
                <p><strong>位置:</strong> 第 {target['start_line']} 行 - 第 {target['end_line']} 行</p>
                """)
            
            if "usage_count" in target:
                html_parts.append(f"""
                <p><strong>使用次数:</strong> {target['usage_count']} 次</p>
                """)
            
            if "switch_count" in target:
                html_parts.append(f"""
                <p><strong>Switch语句数:</strong> {target['switch_count']}</p>
                <p><strong>Case语句数:</strong> {target['case_count']}</p>
                """)
            
            if "property_count" in target:
                html_parts.append(f"""
                <p><strong>属性数量:</strong> {target['property_count']}</p>
                """)
            
            html_parts.append("</div>")
    
    # 学习建议
    html_parts.append("""
        <h2>💡 4. 学习建议</h2>
    """)
    suggestions = generate_learning_suggestions(techniques, obfuscation_targets)
    html_parts.append("<ul>")
    for suggestion in suggestions:
        html_parts.append(f"<li>{suggestion}</li>")
    html_parts.append("</ul>")
    
    # 手工还原步骤
    html_parts.append("""
        <h2>🔧 5. 手工还原建议步骤</h2>
    """)
    steps = generate_deobfuscation_steps(techniques, obfuscation_targets)
    for i, step in enumerate(steps, 1):
        html_parts.append(f"""
        <div class="step-item">
            <strong>步骤 {i}: {step['title']}</strong>
            <p>{step['description']}</p>
        """)
        if step.get('example'):
            html_parts.append(f"""
            <div class="code-block">{step['example']}</div>
            """)
        html_parts.append("</div>")
    
    # 标准答案（如果使用内置样例）
    if sample_info and "answers" in sample_info:
        html_parts.append("""
            <h2>✅ 6. 标准答案（参考答案）</h2>
        """)
        answers = sample_info["answers"]
        
        bundler_answer = answers.get('bundler', '未知')
        bundler_note = answers.get('bundler_detection_note', '')
        detection_difficulty = answers.get('detection_difficulty', '')
        
        html_parts.append(f"""
            <div class="info-box">
                <h4>📦 打包工具</h4>
                <p><strong>答案:</strong> {bundler_answer}</p>
        """)
        if bundler_note:
            html_parts.append(f'<p><strong>说明:</strong> {bundler_note}</p>')
        if detection_difficulty:
            html_parts.append(f'<p><strong>检测难度:</strong> {detection_difficulty}</p>')
        html_parts.append("</div>")
        
        html_parts.append("""
            <div class="info-box">
                <h4>🔍 混淆技术</h4>
        """)
        expected_techniques = answers.get("obfuscation_techniques", [])
        if expected_techniques:
            html_parts.append(f"<p><strong>答案:</strong> {', '.join(expected_techniques)}</p>")
            # 对比检测结果
            detected_techniques = set(techniques)
            expected_techniques_set = set(expected_techniques)
            if detected_techniques == expected_techniques_set:
                html_parts.append('<p class="badge badge-success">✅ 检测结果正确！</p>')
            else:
                missing = expected_techniques_set - detected_techniques
                extra = detected_techniques - expected_techniques_set
                if missing:
                    html_parts.append(f'<p class="badge badge-warning">⚠️ 未检测到: {", ".join(missing)}</p>')
                if extra:
                    html_parts.append(f'<p class="badge badge-warning">⚠️ 额外检测到: {", ".join(extra)}</p>')
        html_parts.append("</div>")
        
        # 详细信息
        details = []
        if "string_array_var" in answers:
            details.append(f"<p><strong>字符串数组变量:</strong> <code>{answers['string_array_var']}</code></p>")
        if "control_flow_function" in answers:
            details.append(f"<p><strong>控制流函数:</strong> <code>{answers['control_flow_function']}</code></p>")
        if "crypto_methods" in answers:
            methods = answers["crypto_methods"]
            if isinstance(methods, list):
                details.append(f"<p><strong>加密方法:</strong> {', '.join(methods)}</p>")
        if "wasm_exports" in answers:
            exports = answers["wasm_exports"]
            if isinstance(exports, list):
                details.append(f"<p><strong>WASM导出:</strong> {', '.join(exports)}</p>")
        
        if details:
            html_parts.append('<div class="info-box">')
            html_parts.append("<h4>📝 详细信息</h4>")
            html_parts.extend(details)
            html_parts.append("</div>")
        
        html_parts.append("""
            <div class="success-box">
                <p><strong>💡 提示:</strong> 请对比您的检测结果与标准答案，找出差异并学习改进！</p>
            </div>
        """)
    
    # 推荐阅读
    html_parts.append("""
        <h2>📖 7. 推荐阅读资源</h2>
    """)
    resources = get_recommended_resources(techniques)
    for resource in resources:
        html_parts.append(f"""
        <div class="info-box">
            <h4>{resource['title']}</h4>
            <p><a href="{resource['url']}" target="_blank" class="resource-link">🔗 {resource['url']}</a></p>
            <p><strong>说明:</strong> {resource['description']}</p>
        </div>
        """)
    
    # HTML尾部
    html_parts.append("""
    </div>
</body>
</html>
    """)
    
    return "\n".join(html_parts)

