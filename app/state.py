from typing import TypedDict, List, Dict, Annotated, Optional

from typing_extensions import NotRequired


class JSReverseState(TypedDict):
    """Global state shared across LangGraph nodes for a single reverse session."""

    # 输入参数
    har_path: str
    target_url: str
    encrypt_field: str
    # 交互参数
    auto_scroll: NotRequired[bool]
    click_selectors: NotRequired[List[str]]
    wait_after_load: NotRequired[int]
    extra_wait: NotRequired[int]
    interactive: NotRequired[bool]
    # 自动登录参数
    auto_login: NotRequired[bool]
    username: NotRequired[str]
    password: NotRequired[str]
    login_domain: NotRequired[str]

    # 阶段中间结果
    target_request: Dict
    all_js_code: str
    ast_calls: List[Dict]
    fingerprinted_funcs: List[Dict]
    ranked_candidates: List[Dict]
    hook_results: List[Dict]

    final_python_code: str
    final_go_code: NotRequired[str]
    verify_success: bool

    # 请求重要性排序（新增）
    alternative_requests: NotRequired[List[Dict]]  # 备选请求列表
    request_ranking: NotRequired[List[Dict]]  # 请求排名信息
    request_classification: NotRequired[Dict]  # 目标请求分类信息

    # 控制流
    need_human_review: bool
    review_summary: NotRequired[Dict]
    review_reason: NotRequired[str]
    retry_count: Annotated[int, "add"]
    error: Optional[str]
    
    # 阶段报告（新增）
    stage_report: NotRequired[Dict]  # 分阶段报告数据
    task_id: NotRequired[str]  # 任务ID（用于报告）
    
    # 教学相关字段
    sample_level: NotRequired[int]  # 学习关卡等级
    sample_info: NotRequired[Dict]  # 样例信息
    bundler_info: NotRequired[Dict]  # 打包工具信息
    obfuscation_targets: NotRequired[List[Dict]]  # 混淆目标列表
    educational_report: NotRequired[str]  # 教育报告


INITIAL_STATE: JSReverseState = {
    "har_path": "",
    "target_url": "",
    "encrypt_field": "",
    "target_request": {},
    "all_js_code": "",
    "ast_calls": [],
    "fingerprinted_funcs": [],
    "ranked_candidates": [],
    "hook_results": [],
    "final_python_code": "",
    "verify_success": False,
    "need_human_review": False,
    "retry_count": 0,
    "error": None,
    "auto_scroll": False,
    "click_selectors": [],
    "wait_after_load": None,
    "extra_wait": None,
    "interactive": False,
    "auto_login": False,
    "username": "",
    "password": "",
    "login_domain": "",
}


