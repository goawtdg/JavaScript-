// Level 2 Vite版本: 字符串数组 + 控制流平坦化
// 使用Vite打包后的代码

var _0x4a5b = ['sign', 'token', 'encrypt', 'hash', 'md5', 'sha256', 'base64', 'encode', 'param', 'value'];

function _0x2c3d(_0x1a2b, _0x2c3d) {
    return _0x4a5b[_0x1a2b] + _0x4a5b[_0x2c3d];
}

function generateSign(params) {
    var _0x1a2b = 0;
    var _0x2c3d = '';
    
    while (true) {
        switch (_0x1a2b) {
            case 0:
                _0x2c3d = _0x4a5b[0];  // 'sign'
                _0x1a2b = 1;
                break;
            case 1:
                _0x2c3d += ':' + _0x4a5b[4];  // 'md5'
                _0x1a2b = 2;
                break;
            case 2:
                return _0x2c3d;
            default:
                return '';
        }
    }
}

console.log(generateSign({}));

