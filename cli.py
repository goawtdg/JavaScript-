"""
JavaScript混淆技术学习工具 - CLI入口

专为学生与CTF选手设计的JavaScript混淆技术学习工具
"""

from pathlib import Path
from typing import Optional

import typer

from app.graph import build_educational_graph
from app.state import INITIAL_STATE, JSReverseState
from app.utils.sample_codes import get_sample_code, list_all_samples
from app.utils.educational_reporter import generate_educational_report, save_report_to_file, generate_html_report

app = typer.Typer(help="JavaScript混淆技术学习工具 - 掌握现代前端混淆与反混淆原理")


@app.command()
def study(
    level: int = typer.Option(None, "--level", "-l", help="学习关卡等级 (1-6)"),
    list_levels: bool = typer.Option(False, "--list", "--list-levels", help="列出所有可用的学习关卡"),
    technique: Optional[str] = typer.Option(None, "--technique", "-t", help="根据混淆技术查找相关样例（如：string_array, control_flow_flattening）"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="报告输出路径（可选，支持.txt和.html格式）"),
    html: bool = typer.Option(False, "--html", help="生成HTML格式的报告（更美观）"),
) -> None:
    """
    开始学习JavaScript混淆技术
    
    使用方式：
    1. 列出所有关卡：python cli.py study --list
    2. 学习Level 1：python cli.py study --level 1
    3. 学习Level 2并保存报告：python cli.py study --level 2 --output report.txt
    4. 根据技术查找样例：python cli.py study --technique string_array
    5. 生成HTML报告：python cli.py study --level 3 --html
    """
    from app.utils.sample_codes import get_sample_by_technique
    
    # 根据技术查找样例
    if technique:
        samples = get_sample_by_technique(technique)
        if not samples:
            typer.secho(f"未找到包含技术 '{technique}' 的样例", fg=typer.colors.YELLOW)
            typer.secho("\n可用的技术:", fg=typer.colors.CYAN)
            typer.secho("  - string_array (字符串数组混淆)", fg=typer.colors.WHITE)
            typer.secho("  - control_flow_flattening (控制流平坦化)", fg=typer.colors.WHITE)
            typer.secho("  - crypto_library (加密库使用)", fg=typer.colors.WHITE)
            typer.secho("  - object_property_mangling (对象属性混淆)", fg=typer.colors.WHITE)
            typer.secho("  - webassembly (WebAssembly)", fg=typer.colors.WHITE)
            raise typer.Exit(1)
        
        typer.secho(f"\n找到 {len(samples)} 个包含技术 '{technique}' 的样例:", fg=typer.colors.CYAN)
        typer.secho("=" * 80, fg=typer.colors.WHITE)
        for sample in samples:
            typer.secho(f"\nLevel {sample['level']}: {sample['name']}", fg=typer.colors.GREEN)
            typer.secho(f"  难度: {sample['difficulty']}", fg=typer.colors.YELLOW)
            typer.secho(f"  描述: {sample['description']}", fg=typer.colors.WHITE)
            typer.secho(f"  所有技术: {', '.join(sample['techniques'])}", fg=typer.colors.WHITE)
        return
    
    if list_levels:
        samples = list_all_samples()
        typer.secho("\n可用的学习关卡:", fg=typer.colors.CYAN)
        typer.secho("=" * 80, fg=typer.colors.WHITE)
        for sample in samples:
            typer.secho(f"\nLevel {sample['level']}: {sample['name']}", fg=typer.colors.GREEN)
            typer.secho(f"  难度: {sample['difficulty']}", fg=typer.colors.YELLOW)
            typer.secho(f"  描述: {sample['description']}", fg=typer.colors.WHITE)
            typer.secho(f"  混淆技术: {', '.join(sample['techniques'])}", fg=typer.colors.WHITE)
        return
    
    # 检查是否提供了level参数
    if level is None:
        typer.secho("错误: 请提供 --level 参数或使用 --list 列出所有关卡", fg=typer.colors.RED)
        typer.secho("使用方式: python cli.py study --level 1", fg=typer.colors.YELLOW)
        raise typer.Exit(1)
    
    # 获取样例代码
    try:
        sample_info = get_sample_code(level)
    except ValueError as e:
        typer.secho(f"错误: {e}", fg=typer.colors.RED)
        raise typer.Exit(1)
    
    typer.secho("\n" + "=" * 80, fg=typer.colors.CYAN)
    typer.secho(f"开始学习 Level {level}: {sample_info['name']}", fg=typer.colors.CYAN)
    typer.secho("=" * 80, fg=typer.colors.CYAN)
    typer.secho(f"难度: {sample_info['difficulty']}", fg=typer.colors.YELLOW)
    typer.secho(f"描述: {sample_info['description']}", fg=typer.colors.WHITE)
    typer.secho("")
    
    # 初始化状态
    state: JSReverseState = INITIAL_STATE.copy()
    state["all_js_code"] = sample_info["code"]
    state["sample_level"] = level
    state["sample_info"] = sample_info
    
    # 构建教学图并执行
    try:
        graph = build_educational_graph()
        # langgraph 1.0+ 已经编译，可以直接调用
        final_state = graph.invoke(state)
    except Exception as e:
        typer.secho(f"\n[ERROR] 分析失败: {e}", fg=typer.colors.RED)
        if hasattr(e, "__cause__") and e.__cause__:
            typer.secho(f"   原因: {e.__cause__}", fg=typer.colors.RED)
        raise typer.Exit(1)
    
    # 生成教育报告
    bundler_info = final_state.get("bundler_info", {})
    obfuscation_targets = final_state.get("obfuscation_targets", [])
    
    report = generate_educational_report(
        bundler_info=bundler_info,
        obfuscation_targets=obfuscation_targets,
        sample_info=sample_info,
        level=level,
    )
    
    # 生成报告（HTML或文本）
    if html or (output and str(output).endswith('.html')):
        # 生成HTML报告
        html_report = generate_html_report(
            bundler_info=bundler_info,
            obfuscation_targets=obfuscation_targets,
            sample_info=sample_info,
            level=level,
        )
        
        # 保存HTML报告
        if output:
            if not str(output).endswith('.html'):
                output = output.with_suffix('.html')
            output.write_text(html_report, encoding="utf-8")
            typer.secho(f"\n[SUCCESS] HTML报告已保存到: {output}", fg=typer.colors.GREEN)
            typer.secho(f"   请在浏览器中打开查看: file://{output.absolute()}", fg=typer.colors.CYAN)
        else:
            # 默认保存到outputs/reports目录
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_path = Path("outputs/reports") / f"report_level{level}_{timestamp}.html"
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(html_report, encoding="utf-8")
            typer.secho(f"\n[INFO] HTML报告已自动保存到: {report_path}", fg=typer.colors.CYAN)
            typer.secho(f"   请在浏览器中打开查看: file://{report_path.absolute()}", fg=typer.colors.CYAN)
        
        # 显示文本摘要
        typer.secho("\n" + "=" * 80, fg=typer.colors.CYAN)
        typer.secho("报告摘要:", fg=typer.colors.CYAN)
        typer.secho("=" * 80, fg=typer.colors.WHITE)
        typer.secho(f"检测到打包工具: {bundler_info.get('bundler', 'unknown')}", fg=typer.colors.WHITE)
        typer.secho(f"混淆技术: {', '.join(bundler_info.get('obfuscation_techniques', []))}", fg=typer.colors.WHITE)
        typer.secho(f"定位到 {len(obfuscation_targets)} 个混淆目标", fg=typer.colors.WHITE)
    else:
        # 显示文本报告
        typer.secho("\n" + report, fg=typer.colors.WHITE)
        
        # 保存文本报告（如果指定了输出路径）
        if output:
            save_report_to_file(report, output)
            typer.secho(f"\n[SUCCESS] 报告已保存到: {output}", fg=typer.colors.GREEN)
        else:
            # 默认保存到outputs/reports目录
            report_path = save_report_to_file(report)
            typer.secho(f"\n[INFO] 报告已自动保存到: {report_path}", fg=typer.colors.CYAN)
    
    typer.secho("\n[SUCCESS] 学习完成！", fg=typer.colors.GREEN)


@app.command()
def analyze(
    file: Path = typer.Argument(..., help="要分析的JavaScript文件路径"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="报告输出路径（可选，支持.txt和.html格式）"),
    html: bool = typer.Option(False, "--html", help="生成HTML格式的报告（更美观）"),
) -> None:
    """
    分析用户提供的JavaScript文件（仅用于学习目的）
    
    注意：请确保您拥有该代码的版权或已获得授权。
    本工具仅用于学习JavaScript混淆技术，不应用于任何非法用途。
    
    使用方式：
    python cli.py analyze path/to/your/file.js
    """
    if not file.exists():
        typer.secho(f"错误: 文件不存在: {file}", fg=typer.colors.RED)
        raise typer.Exit(1)
    
    # 显示版权声明
    typer.secho("\n" + "=" * 80, fg=typer.colors.YELLOW)
    typer.secho("⚠️  重要提示", fg=typer.colors.YELLOW)
    typer.secho("=" * 80, fg=typer.colors.YELLOW)
    typer.secho("本工具仅用于学习JavaScript混淆技术，不应用于任何非法用途。", fg=typer.colors.WHITE)
    typer.secho("请确保您拥有该代码的版权或已获得授权。", fg=typer.colors.WHITE)
    typer.secho("=" * 80 + "\n", fg=typer.colors.YELLOW)
    
    # 读取文件
    try:
        js_code = file.read_text(encoding="utf-8")
    except Exception as e:
        typer.secho(f"错误: 无法读取文件: {e}", fg=typer.colors.RED)
        raise typer.Exit(1)
    
    typer.secho(f"正在分析文件: {file}", fg=typer.colors.CYAN)
    typer.secho(f"文件大小: {len(js_code):,} 字符\n", fg=typer.colors.WHITE)
    
    # 初始化状态
    state: JSReverseState = INITIAL_STATE.copy()
    state["all_js_code"] = js_code
    state["sample_level"] = None
    state["sample_info"] = None
    
    # 构建教学图并执行
    try:
        graph = build_educational_graph()
        # langgraph 1.0+ 已经编译，可以直接调用
        final_state = graph.invoke(state)
    except Exception as e:
        typer.secho(f"\n[ERROR] 分析失败: {e}", fg=typer.colors.RED)
        if hasattr(e, "__cause__") and e.__cause__:
            typer.secho(f"   原因: {e.__cause__}", fg=typer.colors.RED)
        raise typer.Exit(1)
    
    # 生成教育报告
    bundler_info = final_state.get("bundler_info", {})
    obfuscation_targets = final_state.get("obfuscation_targets", [])
    
    # 生成报告（HTML或文本）
    if html or (output and str(output).endswith('.html')):
        # 生成HTML报告
        html_report = generate_html_report(
            bundler_info=bundler_info,
            obfuscation_targets=obfuscation_targets,
            sample_info=None,
            level=None,
        )
        
        # 保存HTML报告
        if output:
            if not str(output).endswith('.html'):
                output = output.with_suffix('.html')
            output.write_text(html_report, encoding="utf-8")
            typer.secho(f"\n[SUCCESS] HTML报告已保存到: {output}", fg=typer.colors.GREEN)
            typer.secho(f"   请在浏览器中打开查看: file://{output.absolute()}", fg=typer.colors.CYAN)
        else:
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_path = Path("outputs/reports") / f"report_{timestamp}.html"
            report_path.parent.mkdir(parents=True, exist_ok=True)
            report_path.write_text(html_report, encoding="utf-8")
            typer.secho(f"\n[INFO] HTML报告已自动保存到: {report_path}", fg=typer.colors.CYAN)
            typer.secho(f"   请在浏览器中打开查看: file://{report_path.absolute()}", fg=typer.colors.CYAN)
        
        # 显示文本摘要
        typer.secho("\n" + "=" * 80, fg=typer.colors.CYAN)
        typer.secho("报告摘要:", fg=typer.colors.CYAN)
        typer.secho("=" * 80, fg=typer.colors.WHITE)
        typer.secho(f"检测到打包工具: {bundler_info.get('bundler', 'unknown')}", fg=typer.colors.WHITE)
        typer.secho(f"混淆技术: {', '.join(bundler_info.get('obfuscation_techniques', []))}", fg=typer.colors.WHITE)
        typer.secho(f"定位到 {len(obfuscation_targets)} 个混淆目标", fg=typer.colors.WHITE)
    else:
        # 生成文本报告
        report = generate_educational_report(
            bundler_info=bundler_info,
            obfuscation_targets=obfuscation_targets,
            sample_info=None,
            level=None,
        )
        
        # 显示报告
        typer.secho("\n" + report, fg=typer.colors.WHITE)
        
        # 保存报告
        if output:
            save_report_to_file(report, output)
            typer.secho(f"\n[SUCCESS] 报告已保存到: {output}", fg=typer.colors.GREEN)
        else:
            report_path = save_report_to_file(report)
            typer.secho(f"\n[INFO] 报告已自动保存到: {report_path}", fg=typer.colors.CYAN)
    
    typer.secho("\n[SUCCESS] 分析完成！", fg=typer.colors.GREEN)


if __name__ == "__main__":
    app()
