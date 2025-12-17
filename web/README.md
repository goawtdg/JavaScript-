# Web界面使用说明

## 🚀 启动Web界面

### 1. 安装依赖

```bash
pip install fastapi uvicorn[standard]
```

或者使用项目的requirements.txt：

```bash
pip install -r requirements.txt
```

### 2. 启动服务器

**方式1: 从web目录启动（推荐）**
```bash
cd web
python run.py
```

**方式2: 从项目根目录启动**
```bash
python -m uvicorn web.api:app --reload --host 0.0.0.0 --port 8000
```

**方式3: 直接运行api.py**
```bash
cd web
python api.py
```

### 3. 访问Web界面

打开浏览器访问：http://localhost:8000

## 📚 功能说明

### 1. 选择学习关卡
- 点击左侧的关卡按钮加载对应的示例代码
- 支持8个关卡（包括Webpack和Vite打包示例）

### 2. 代码编辑器
- 使用CodeMirror编辑器，支持语法高亮
- 可以直接编辑代码或粘贴自己的代码

### 3. 分析功能
- 点击"开始分析"按钮分析代码
- 实时显示分析结果，包括：
  - 打包工具识别
  - 混淆技术检测
  - 混淆目标定位
  - 标准答案对比

### 4. 查看完整报告
- 点击"查看完整报告"按钮在新窗口查看HTML格式的详细报告

## 🎯 新增关卡说明

### Level 7: Webpack打包示例
- **打包工具**: Webpack
- **特征**: 包含 `__webpack_require__`、`__webpack_modules__` 等Webpack特有标识
- **学习目标**: 识别Webpack打包后的代码结构

### Level 8: Vite打包示例
- **打包工具**: Vite
- **特征**: IIFE格式，无明显打包工具标识
- **学习目标**: 识别Vite打包后的代码结构

## 🔧 API接口

### GET /api/samples
获取所有样例列表

### GET /api/samples/{level}
获取指定关卡样例

### POST /api/analyze
分析JavaScript代码

请求体：
```json
{
  "code": "JavaScript代码",
  "level": 1  // 可选，关卡等级
}
```

响应：
```json
{
  "bundler_info": {...},
  "obfuscation_targets": [...],
  "report": "文本报告",
  "html_report": "HTML报告",
  "sample_info": {...}
}
```

## 📝 注意事项

1. 确保后端API服务正在运行（默认端口8000）
2. 如果遇到CORS问题，检查API的CORS配置
3. 代码编辑器需要网络连接加载CodeMirror库（也可以本地部署）
4. 如果使用reload模式，必须使用导入字符串格式（已修复）
