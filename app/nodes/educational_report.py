"""
教育报告生成节点

生成最终的教育风格报告
"""

from ..state import JSReverseState
from ..utils.logger import get_logger
from ..utils.educational_reporter import generate_educational_report

logger = get_logger(__name__)


def educational_report_node(state: JSReverseState) -> JSReverseState:
    """
    生成教育风格的分析报告
    
    这个节点汇总所有分析结果，生成适合教学的报告。
    """
    logger.info("=" * 60)
    logger.info("生成教育报告")
    logger.info("=" * 60)
    
    bundler_info = state.get("bundler_info", {})
    obfuscation_targets = state.get("obfuscation_targets", [])
    sample_info = state.get("sample_info")
    level = state.get("sample_level")
    
    # 生成报告
    report = generate_educational_report(
        bundler_info=bundler_info,
        obfuscation_targets=obfuscation_targets,
        sample_info=sample_info,
        level=level,
    )
    
    # 保存报告到状态
    state["educational_report"] = report
    
    logger.info("教育报告生成完成")
    
    return state

