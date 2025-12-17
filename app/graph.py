"""
教学版图结构

只包含教学相关的节点，移除所有可能有害的功能。
"""

from langgraph.graph import StateGraph, END

from .state import JSReverseState
from .nodes.static_analysis import static_analysis_node_educational
from .nodes.advanced_deobfuscation import advanced_deobfuscation_node_educational as advanced_deobfuscation_node
from .nodes.educational_report import educational_report_node


def build_educational_graph():
    """
    构建教学版图结构
    
    节点流程：
    static_analysis -> advanced_deobfuscation -> educational_report -> END
    
    所有节点都是纯分析节点，不涉及任何自动化执行或真实网站访问。
    """
    graph = StateGraph(JSReverseState)
    
    # 添加教学节点
    graph.add_node("static_analysis", static_analysis_node_educational)
    graph.add_node("advanced_deobfuscation", advanced_deobfuscation_node)
    graph.add_node("educational_report", educational_report_node)
    
    # 设置入口点
    graph.set_entry_point("static_analysis")
    
    # 线性流程
    graph.add_edge("static_analysis", "advanced_deobfuscation")
    graph.add_edge("advanced_deobfuscation", "educational_report")
    graph.add_edge("educational_report", END)
    
    # 编译图（langgraph 1.0+ 需要编译后才能使用）
    return graph.compile()
