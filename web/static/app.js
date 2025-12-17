// Web界面前端JavaScript
// 自动使用当前页面的origin作为API地址
const API_BASE = window.location.origin;

// 调试信息
console.log('API_BASE:', API_BASE);
console.log('当前页面URL:', window.location.href);

// 带重试的fetch函数
async function fetchWithRetry(url, options = {}, maxRetries = 3, retryDelay = 1000) {
    for (let i = 0; i < maxRetries; i++) {
        try {
            // 添加超时控制
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 30000); // 30秒超时
            
            const response = await fetch(url, {
                ...options,
                signal: controller.signal,
            });
            
            clearTimeout(timeoutId);
            
            if (!response.ok) {
                throw new Error(`HTTP错误! 状态: ${response.status} ${response.statusText}`);
            }
            
            return response;
        } catch (error) {
            if (error.name === 'AbortError') {
                throw new Error('请求超时（30秒），请检查代码是否过长或服务器是否响应缓慢');
            }
            
            if (i === maxRetries - 1) {
                throw error; // 最后一次重试失败，抛出错误
            }
            
            console.warn(`请求失败，${retryDelay}ms后重试 (${i + 1}/${maxRetries})...`, error);
            await new Promise(resolve => setTimeout(resolve, retryDelay));
            retryDelay *= 2; // 指数退避
        }
    }
}

// 检查服务器连接
async function checkServerConnection() {
    try {
        // 使用健康检查端点，更轻量级
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 3000); // 3秒超时
        
        const response = await fetch(`${API_BASE}/api/health`, {
            method: 'GET',
            signal: controller.signal,
        });
        
        clearTimeout(timeoutId);
        
        if (response.ok) {
            const data = await response.json();
            console.log('✅ 服务器健康检查通过:', data);
            return true;
        }
        return false;
    } catch (error) {
        if (error.name === 'AbortError') {
            console.error('服务器连接超时');
        } else {
            console.error('服务器连接检查失败:', error);
        }
        return false;
    }
}

let currentLevel = null;
let editor = null;

// 初始化代码编辑器
document.addEventListener('DOMContentLoaded', function() {
    const textarea = document.getElementById('codeEditor');
    editor = CodeMirror.fromTextArea(textarea, {
        mode: 'javascript',
        theme: 'monokai',
        lineNumbers: true,
        indentUnit: 2,
        lineWrapping: true,
    });
    
    // 检查服务器连接状态
    checkServerConnection().then(isConnected => {
        if (!isConnected) {
            console.warn('⚠️ 服务器连接检查失败，某些功能可能无法使用');
            const resultsDiv = document.getElementById('results');
            if (resultsDiv) {
                resultsDiv.innerHTML = `
                    <div class="result-section" style="border-left-color: #ffc107;">
                        <h3>⚠️ 服务器连接警告</h3>
                        <p>无法连接到服务器，请确保服务器正在运行。</p>
                        <p>启动服务器: <code>python web/run.py</code></p>
                        <button class="btn btn-primary" onclick="location.reload()" style="margin-top: 10px;">🔄 刷新页面</button>
                    </div>
                `;
            }
        } else {
            console.log('✅ 服务器连接正常');
        }
    });
});

// 加载样例代码
async function loadSample(level) {
    currentLevel = level;
    
    // 显示加载状态
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = '<div class="loading">正在加载样例...</div>';
    
    try {
        const url = `${API_BASE}/api/samples/${level}`;
        console.log('请求URL:', url);
        
        const response = await fetchWithRetry(url, { method: 'GET' });
        const data = await response.json();
        const sample = data.sample;
        
        editor.setValue(sample.code);
        
        // 显示样例信息
        showSampleInfo(sample);
    } catch (error) {
        console.error('加载样例失败:', error);
        const errorMsg = error.message || '未知错误';
        
        resultsDiv.innerHTML = `
            <div class="result-section" style="border-left-color: #e53e3e;">
                <h3>❌ 加载样例失败</h3>
                <p><strong>错误信息:</strong> ${errorMsg}</p>
                <p><strong>可能的原因:</strong></p>
                <ul>
                    <li>服务器未运行或已停止</li>
                    <li>网络连接问题</li>
                    <li>API地址不正确: ${API_BASE}</li>
                </ul>
                <p><strong>解决方案:</strong></p>
                <ol>
                    <li>检查服务器终端，确保看到 "Uvicorn running on..." 消息</li>
                    <li>如果服务器停止，重新运行: <code>python web/run.py</code></li>
                    <li>刷新页面重试</li>
                    <li>查看浏览器控制台（F12）获取更多信息</li>
                </ol>
                <button class="btn btn-primary" onclick="loadSample(${level})" style="margin-top: 10px;">🔄 重试</button>
            </div>
        `;
    }
}

// 显示样例信息
function showSampleInfo(sample) {
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = `
        <div class="result-section">
            <h3>📚 ${sample.name}</h3>
            <p><strong>难度:</strong> ${sample.difficulty}</p>
            <p><strong>描述:</strong> ${sample.description}</p>
            <p><strong>混淆技术:</strong> ${sample.techniques.join(', ')}</p>
        </div>
        <div class="placeholder">
            <p>点击"开始分析"按钮分析代码</p>
        </div>
    `;
}

// 分析代码
async function analyzeCode() {
    const code = editor.getValue();
    if (!code.trim()) {
        alert('请输入JavaScript代码');
        return;
    }
    
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = '<div class="loading">正在分析代码，请稍候...</div>';
    
    try {
        const url = `${API_BASE}/api/analyze`;
        console.log('请求URL:', url);
        console.log('代码长度:', code.length, '字符');
        console.log('关卡:', currentLevel);
        
        const response = await fetchWithRetry(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                code: code,
                level: currentLevel,
            }),
        }, 2, 2000); // 最多重试2次，延迟2秒
        
        const data = await response.json();
        displayResults(data);
    } catch (error) {
        console.error('分析失败:', error);
        const errorMsg = error.message || '未知错误';
        
        resultsDiv.innerHTML = `
            <div class="result-section" style="border-left-color: #e53e3e;">
                <h3>❌ 分析失败</h3>
                <p><strong>错误信息:</strong> ${errorMsg}</p>
                <p><strong>可能的原因:</strong></p>
                <ul>
                    <li>服务器未运行或已停止</li>
                    <li>请求超时（代码过长或服务器响应慢）</li>
                    <li>网络连接问题</li>
                    <li>API地址不正确: ${API_BASE}</li>
                </ul>
                <p><strong>解决方案:</strong></p>
                <ol>
                    <li>检查服务器终端，确保看到 "Uvicorn running on..." 消息</li>
                    <li>如果服务器停止，重新运行: <code>python web/run.py</code></li>
                    <li>如果代码很长，尝试分析较短的代码片段</li>
                    <li>刷新页面后重试</li>
                    <li>查看浏览器控制台（F12）获取更多信息</li>
                </ol>
                <button class="btn btn-primary" onclick="analyzeCode()" style="margin-top: 10px;">🔄 重试分析</button>
            </div>
        `;
    }
}

// 显示分析结果
function displayResults(data) {
    const resultsDiv = document.getElementById('results');
    const bundler = data.bundler_info.bundler;
    const techniques = data.bundler_info.obfuscation_techniques || [];
    const targets = data.obfuscation_targets || [];
    const sampleInfo = data.sample_info;
    
    let html = '';
    
    // 打包工具识别
    html += `
        <div class="result-section">
            <h3>📦 打包工具识别</h3>
            <div class="result-item">
                <strong>检测结果:</strong> 
                <span class="badge ${bundler !== 'unknown' ? 'badge-success' : 'badge-warning'}">${bundler.toUpperCase()}</span>
            </div>
            ${bundler !== 'unknown' ? `<p>置信度: ${(data.bundler_info.confidence * 100).toFixed(1)}%</p>` : ''}
        </div>
    `;
    
    // 混淆技术检测
    html += `
        <div class="result-section">
            <h3>🔍 混淆技术检测</h3>
            ${techniques.length > 0 ? `
                <p>检测到 <strong>${techniques.length}</strong> 种混淆技术:</p>
                <ul>
                    ${techniques.map(tech => `<li><span class="badge badge-info">${tech}</span></li>`).join('')}
                </ul>
            ` : '<p class="badge badge-warning">未检测到明显的混淆技术</p>'}
        </div>
    `;
    
    // 混淆目标定位
    if (targets.length > 0) {
        html += `
            <div class="result-section">
                <h3>🎯 混淆目标定位</h3>
                ${targets.map((target, idx) => `
                    <div class="result-item">
                        <strong>目标 ${idx + 1}:</strong> ${target.type}<br>
                        <strong>变量/函数名:</strong> <code>${target.name}</code><br>
                        ${target.start_line ? `<strong>位置:</strong> 第 ${target.start_line} 行 - 第 ${target.end_line} 行<br>` : ''}
                        ${target.usage_count ? `<strong>使用次数:</strong> ${target.usage_count} 次` : ''}
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    // 标准答案（如果有）
    if (sampleInfo && sampleInfo.answers) {
        const answers = sampleInfo.answers;
        const expectedTechniques = new Set(answers.obfuscation_techniques || []);
        const detectedTechniques = new Set(techniques);
        const isCorrect = expectedTechniques.size === detectedTechniques.size && 
                         [...expectedTechniques].every(t => detectedTechniques.has(t));
        
        html += `
            <div class="answer-section">
                <h4>✅ 标准答案（参考答案）</h4>
                <div class="result-item">
                    <strong>📦 打包工具:</strong> ${answers.bundler || '未知'}<br>
                    <strong>🔍 混淆技术:</strong> ${(answers.obfuscation_techniques || []).join(', ')}<br>
                    ${isCorrect ? '<span class="badge badge-success">✅ 检测结果正确！</span>' : 
                      '<span class="badge badge-warning">⚠️ 检测结果有差异</span>'}
                </div>
                ${answers.string_array_var ? `<p><strong>字符串数组变量:</strong> <code>${answers.string_array_var}</code></p>` : ''}
                ${answers.control_flow_function ? `<p><strong>控制流函数:</strong> <code>${answers.control_flow_function}</code></p>` : ''}
                ${answers.webpack_features ? `<p><strong>Webpack特征:</strong> ${answers.webpack_features.join(', ')}</p>` : ''}
            </div>
        `;
    }
    
    // 详细报告链接
    html += `
        <div class="result-section">
            <h3>📄 详细报告</h3>
            <button class="btn btn-primary" onclick="showFullReport(${JSON.stringify(data).replace(/"/g, '&quot;')})">查看完整报告</button>
        </div>
    `;
    
    resultsDiv.innerHTML = html;
}

// 显示完整报告
function showFullReport(data) {
    const reportWindow = window.open('', '_blank');
    reportWindow.document.write(data.html_report || data.report);
    reportWindow.document.close();
}

// 清空编辑器
function clearEditor() {
    editor.setValue('');
    currentLevel = null;
    document.getElementById('results').innerHTML = `
        <div class="placeholder">
            <p>👈 选择关卡或输入代码，然后点击"开始分析"</p>
        </div>
    `;
}

