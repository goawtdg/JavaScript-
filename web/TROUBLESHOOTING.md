# 故障排除指南

## "Failed to fetch" 错误

### 可能的原因

1. **服务器未运行**
   - 检查服务器是否正在运行
   - 查看终端是否有 "Uvicorn running on..." 消息

2. **端口不匹配**
   - 前端使用的API地址与服务器端口不一致
   - 检查浏览器控制台的 `API_BASE` 值

3. **CORS问题**
   - 虽然已配置CORS，但某些浏览器可能仍有问题
   - 检查浏览器控制台的CORS错误

4. **网络连接问题**
   - 防火墙阻止连接
   - 代理设置问题

### 解决方案

#### 1. 检查服务器状态

```bash
# 检查服务器是否运行
netstat -ano | findstr :8000

# 或检查其他端口（8001, 8002等）
netstat -ano | findstr :8002
```

#### 2. 重启服务器

```bash
# 停止当前服务器（Ctrl+C）
# 然后重新启动
cd web
python run.py
```

#### 3. 检查API地址

打开浏览器控制台（F12），查看：
- `API_BASE` 的值
- 网络请求的URL
- 错误详情

#### 4. 测试API端点

在浏览器中直接访问：
- http://localhost:8000/api/samples
- http://localhost:8000/api/samples/1

如果这些URL能正常返回JSON数据，说明API正常。

#### 5. 检查浏览器控制台

打开浏览器开发者工具（F12），查看：
- Console标签：查看JavaScript错误
- Network标签：查看API请求的详细信息
  - 请求URL
  - 响应状态码
  - 响应内容

### 常见错误信息

#### "Failed to fetch"
- **原因**: 无法连接到服务器
- **解决**: 确保服务器正在运行，端口正确

#### "CORS policy"
- **原因**: 跨域请求被阻止
- **解决**: 检查 `web/api.py` 中的CORS配置

#### "404 Not Found"
- **原因**: API路径不正确
- **解决**: 检查API路由配置

#### "500 Internal Server Error"
- **原因**: 服务器内部错误
- **解决**: 查看服务器终端的错误信息

### 调试步骤

1. **打开浏览器控制台**（F12）
2. **查看Console标签**，查找错误信息
3. **查看Network标签**，检查API请求
4. **检查服务器终端**，查看后端错误日志
5. **验证API地址**，确保前端和服务器使用相同的端口

### 快速测试

在浏览器控制台中运行：

```javascript
// 测试API连接
fetch('http://localhost:8000/api/samples/1')
  .then(r => r.json())
  .then(d => console.log('成功:', d))
  .catch(e => console.error('失败:', e));
```

如果这个测试失败，说明是服务器或网络问题。
如果成功，说明是前端代码问题。

