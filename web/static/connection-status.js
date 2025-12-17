// 服务器连接状态监控
let connectionStatus = {
    isConnected: false,
    lastCheck: null,
    checkInterval: null,
};

// 检查服务器连接状态
async function checkConnectionStatus() {
    try {
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 2000);
        
        const response = await fetch(`${window.location.origin}/api/health`, {
            method: 'GET',
            signal: controller.signal,
        });
        
        clearTimeout(timeoutId);
        
        if (response.ok) {
            connectionStatus.isConnected = true;
            connectionStatus.lastCheck = new Date();
            updateConnectionIndicator('connected');
            return true;
        }
    } catch (error) {
        connectionStatus.isConnected = false;
        connectionStatus.lastCheck = new Date();
        updateConnectionIndicator('disconnected');
        return false;
    }
}

// 更新连接状态指示器
function updateConnectionIndicator(status) {
    let indicator = document.getElementById('connection-indicator');
    
    if (!indicator) {
        // 创建状态指示器
        indicator = document.createElement('div');
        indicator.id = 'connection-indicator';
        indicator.style.cssText = `
            position: fixed;
            top: 10px;
            right: 10px;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: bold;
            z-index: 1000;
            transition: all 0.3s;
        `;
        document.body.appendChild(indicator);
    }
    
    if (status === 'connected') {
        indicator.textContent = '🟢 服务器已连接';
        indicator.style.backgroundColor = '#c6f6d5';
        indicator.style.color = '#22543d';
        indicator.style.border = '2px solid #38a169';
    } else {
        indicator.textContent = '🔴 服务器未连接';
        indicator.style.backgroundColor = '#fed7d7';
        indicator.style.color = '#742a2a';
        indicator.style.border = '2px solid #e53e3e';
    }
}

// 启动定期检查
function startConnectionMonitoring() {
    // 立即检查一次
    checkConnectionStatus();
    
    // 每10秒检查一次
    connectionStatus.checkInterval = setInterval(() => {
        checkConnectionStatus();
    }, 10000);
}

// 停止监控
function stopConnectionMonitoring() {
    if (connectionStatus.checkInterval) {
        clearInterval(connectionStatus.checkInterval);
        connectionStatus.checkInterval = null;
    }
}

// 页面加载时启动监控
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', startConnectionMonitoring);
} else {
    startConnectionMonitoring();
}

// 页面卸载时停止监控
window.addEventListener('beforeunload', stopConnectionMonitoring);

