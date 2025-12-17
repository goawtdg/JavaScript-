// Level 1 Webpack版本: 简单字符串数组混淆
// 使用Webpack打包后的代码

var _0x5f4a = ['sign', 'token', 'encrypt', 'hash', 'md5', 'sha256', 'base64', 'encode'];

function _0x3d2a(_0x1a2b, _0x2c3d) {
    return _0x5f4a[_0x1a2b] + _0x5f4a[_0x2c3d];
}

function generateSign(params) {
    var method = _0x3d2a(0, 1);  // 'sign' + 'token'
    var algorithm = _0x3d2a(4, 5);  // 'md5' + 'sha256'
    return method + ':' + algorithm;
}

console.log(generateSign({}));

