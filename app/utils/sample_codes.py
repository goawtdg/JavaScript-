"""
内置教学样例代码模块

提供不同难度的JavaScript混淆样例，用于教学和学习。
所有样例都是自制的，不涉及任何真实网站代码。
"""

# Level 1: 简单字符串数组混淆
LEVEL_1_SAMPLE = """
// Level 1: 简单字符串数组混淆
// 这是最基础的混淆技术，常用于obfuscator.io等工具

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
"""

# Level 2: 字符串数组 + 控制流平坦化
LEVEL_2_SAMPLE = """
// Level 2: 字符串数组 + 控制流平坦化
// 增加了控制流平坦化，使代码更难理解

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
"""

# Level 3: 字符串数组 + 控制流平坦化 + CryptoJS
LEVEL_3_SAMPLE = """
// Level 3: 字符串数组 + 控制流平坦化 + CryptoJS
// 引入了真实的加密库（CryptoJS），这是实际项目中常见的模式

// 假设这里已经引入了 CryptoJS 库
// var CryptoJS = require('crypto-js');

var _0x6b7c = ['sign', 'token', 'encrypt', 'hash', 'md5', 'sha256', 'base64', 'encode', 'param', 'value', 'toString', 'Hex'];

function _0x3d4e(_0x1a2b, _0x2c3d) {
    return _0x6b7c[_0x1a2b] + _0x6b7c[_0x2c3d];
}

function generateSign(params) {
    var _0x1a2b = 0;
    var _0x2c3d = '';
    var _0x3e4f = '';
    
    while (true) {
        switch (_0x1a2b) {
            case 0:
                // 拼接参数
                _0x3e4f = JSON.stringify(params);
                _0x1a2b = 1;
                break;
            case 1:
                // 使用 CryptoJS.MD5 加密
                // _0x2c3d = CryptoJS.MD5(_0x3e4f).toString(CryptoJS.enc.Hex);
                // 教学版本：模拟加密结果
                _0x2c3d = 'md5_hash_result_' + _0x3e4f.length;
                _0x1a2b = 2;
                break;
            case 2:
                return _0x2c3d;
            default:
                return '';
        }
    }
}

console.log(generateSign({key: 'value'}));
"""

# Level 4: 复杂混淆（对象属性混淆 + 十六进制数组）
LEVEL_4_SAMPLE = """
// Level 4: 复杂混淆（对象属性混淆 + 十六进制数组）
// 这是更高级的混淆技术，包含多种混淆手段

var _0x7c8d = ['0x61', '0x62', '0x63', '0x64', '0x65', '0x66', '0x67', '0x68'];

var _0x9e0f = {
    'a': function(_0x1a2b) {
        return String.fromCharCode(parseInt(_0x1a2b, 16));
    },
    'b': function(_0x2c3d) {
        return _0x2c3d.join('');
    },
    'c': function(_0x3e4f) {
        return btoa(_0x3e4f);
    }
};

function generateSign(params) {
    var _0x1a2b = 0;
    var _0x2c3d = [];
    var _0x3e4f = '';
    
    while (true) {
        switch (_0x1a2b) {
            case 0:
                // 将参数转换为字符串
                _0x3e4f = JSON.stringify(params);
                _0x1a2b = 1;
                break;
            case 1:
                // 转换为十六进制数组
                for (var i = 0; i < _0x3e4f.length; i++) {
                    _0x2c3d.push('0x' + _0x3e4f.charCodeAt(i).toString(16));
                }
                _0x1a2b = 2;
                break;
            case 2:
                // 使用对象属性混淆的方式调用函数
                var result = _0x9e0f['b'](_0x2c3d);
                _0x1a2b = 3;
                break;
            case 3:
                // Base64编码
                return _0x9e0f['c'](result);
            default:
                return '';
        }
    }
}

console.log(generateSign({key: 'value'}));
"""

# Level 4 增强版：加入CryptoJS的MD5/SHA256/AES典型用法
LEVEL_4_ENHANCED_SAMPLE = """
// Level 4: CryptoJS典型用法（MD5/SHA256/AES）
// 学习真实项目中CryptoJS的常见使用模式

// 假设这里已经引入了 CryptoJS 库
// var CryptoJS = require('crypto-js');

var _0x8d9e = ['MD5', 'SHA256', 'AES', 'encrypt', 'decrypt', 'toString', 'Hex', 'Base64', 'Utf8', 'key', 'iv'];

// 对象属性混淆表
var _0x9f0a = {
    'a': function(data) {
        // 使用字符串数组访问加密方法名
        return _0x8d9e[0];  // 'MD5'
    },
    'b': function(data) {
        // 模拟 CryptoJS.MD5
        return 'md5_' + data.length;
    },
    'c': function(data) {
        // 模拟 CryptoJS.SHA256
        return 'sha256_' + data.length;
    },
    'd': function(data) {
        // 模拟 CryptoJS.AES
        return 'aes_encrypted_' + data.length;
    }
};

function generateSign(params) {
    var _0x1a2b = 0;
    var _0x2c3d = '';
    var _0x3e4f = JSON.stringify(params);
    
    while (true) {
        switch (_0x1a2b) {
            case 0:
                // 使用字符串数组获取方法名
                var method = _0x9f0a['a'](_0x3e4f);  // 返回 'MD5'
                // 使用 MD5 哈希
                // _0x2c3d = CryptoJS.MD5(_0x3e4f).toString(CryptoJS.enc.Hex);
                _0x2c3d = _0x9f0a['b'](_0x3e4f);
                _0x1a2b = 1;
                break;
            case 1:
                // 使用 SHA256 哈希
                // _0x2c3d = CryptoJS.SHA256(_0x3e4f).toString(CryptoJS.enc.Hex);
                _0x2c3d = _0x9f0a['c'](_0x3e4f);
                _0x1a2b = 2;
                break;
            case 2:
                // 使用 AES 加密
                // var key = CryptoJS.enc.Utf8.parse('your-secret-key');
                // var iv = CryptoJS.enc.Utf8.parse('your-iv-vector');
                // _0x2c3d = CryptoJS.AES.encrypt(_0x3e4f, key, {iv: iv}).toString();
                _0x2c3d = _0x9f0a['d'](_0x3e4f);
                _0x1a2b = 3;
                break;
            case 3:
                return _0x2c3d;
            default:
                return '';
        }
    }
}

console.log(generateSign({key: 'value'}));
"""

# Level 5: 简单WASM调用示例
LEVEL_5_SAMPLE = """
// Level 5: WebAssembly (WASM) 调用示例
// 学习如何识别和使用WebAssembly进行加密计算

// 模拟WASM模块加载和调用
function loadWasmModule() {
    // 实际项目中，WASM模块通常通过 fetch 或 import 加载
    // return WebAssembly.instantiateStreaming(fetch('encrypt.wasm'));
    
    // 教学版本：模拟WASM模块
    return {
        instance: {
            exports: {
                encrypt: function(data) {
                    // 模拟WASM加密函数
                    return 'wasm_encrypted_' + data.length;
                },
                hash: function(data) {
                    // 模拟WASM哈希函数
                    return 'wasm_hash_' + data.length;
                }
            }
        }
    };
}

var wasmModule = loadWasmModule();

function generateSign(params) {
    var data = JSON.stringify(params);
    
    // 调用WASM模块的加密函数
    var encrypted = wasmModule.instance.exports.encrypt(data);
    
    // 调用WASM模块的哈希函数
    var hashed = wasmModule.instance.exports.hash(encrypted);
    
    return hashed;
}

console.log(generateSign({key: 'value'}));
"""

# Level 6: 综合混淆（字符串数组 + 控制流 + 对象混淆 + 加密库）
LEVEL_6_SAMPLE = """
// Level 6: 综合混淆（所有技术的组合）
// 这是最复杂的混淆场景，包含多种混淆技术的组合使用

var _0xa1b2 = ['sign', 'token', 'encrypt', 'hash', 'md5', 'sha256', 'base64', 'encode', 'param', 'value', 'toString', 'Hex', 'key', 'iv'];

var _0xc3d4 = {
    'a': function(_0x1a2b) {
        return _0xa1b2[_0x1a2b];
    },
    'b': function(_0x2c3d) {
        // 模拟 CryptoJS.MD5
        return 'md5_' + _0x2c3d.length;
    },
    'c': function(_0x3e4f) {
        // 模拟 Base64 编码
        return btoa(_0x3e4f);
    },
    'd': function(_0x4f5a) {
        // 模拟字符串拼接
        return _0x4f5a.join('');
    }
};

function generateSign(params) {
    var _0x1a2b = 0;
    var _0x2c3d = '';
    var _0x3e4f = JSON.stringify(params);
    var _0x4f5a = [];
    
    while (true) {
        switch (_0x1a2b) {
            case 0:
                // 使用字符串数组
                _0x2c3d = _0xc3d4['a'](0) + ':' + _0xc3d4['a'](4);
                _0x1a2b = 1;
                break;
            case 1:
                // 使用MD5哈希
                _0x2c3d = _0xc3d4['b'](_0x3e4f);
                _0x1a2b = 2;
                break;
            case 2:
                // 转换为数组
                for (var i = 0; i < _0x2c3d.length; i++) {
                    _0x4f5a.push(_0x2c3d[i]);
                }
                _0x1a2b = 3;
                break;
            case 3:
                // 拼接数组
                _0x2c3d = _0xc3d4['d'](_0x4f5a);
                _0x1a2b = 4;
                break;
            case 4:
                // Base64编码
                return _0xc3d4['c'](_0x2c3d);
            default:
                return '';
        }
    }
}

console.log(generateSign({key: 'value'}));
"""

# Level 7: Webpack打包示例
LEVEL_7_WEBPACK_SAMPLE = """
/******/ (() => { // webpackBootstrap
/******/ 	"use strict";
/******/ 	var __webpack_modules__ = ({
/******/ 		"./src/index.js": ((__unused_webpack_module, __webpack_exports__, __webpack_require__) => {
/******/ 			__webpack_require__.r(__webpack_exports__);
/******/ 			// Level 1 Webpack版本: 简单字符串数组混淆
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

/******/ 		})
/******/ 	});
/******/ 	var __webpack_module_cache__ = {};
/******/ 	function __webpack_require__(moduleId) {
/******/ 		if(__webpack_module_cache__[moduleId]) {
/******/ 			return __webpack_module_cache__[moduleId].exports;
/******/ 		}
/******/ 		var module = __webpack_module_cache__[moduleId] = {
/******/ 			exports: {}
/******/ 		};
/******/ 		__webpack_modules__[moduleId](module, module.exports, __webpack_require__);
/******/ 		return module.exports;
/******/ 	}
/******/ 	__webpack_require__.r = (exports) => {
/******/ 		if(typeof Symbol !== 'undefined' && Symbol.toStringTag) {
/******/ 			Object.defineProperty(exports, Symbol.toStringTag, { value: 'Module' });
/******/ 		}
/******/ 		Object.defineProperty(exports, '__esModule', { value: true });
/******/ 	};
/******/ 	__webpack_require__("./src/index.js");
/******/ })();
"""

# Level 8: Vite打包示例
LEVEL_8_VITE_SAMPLE = """
// Vite打包后的代码（IIFE格式）
(function() {
  'use strict';
  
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
})();
"""

# 样例代码字典
SAMPLE_CODES = {
    1: {
        "name": "简单字符串数组混淆",
        "description": "学习基础的字符串数组混淆技术，了解如何通过数组索引访问字符串",
        "code": LEVEL_1_SAMPLE,
        "techniques": ["string_array"],
        "difficulty": "入门",
        "answers": {
            "bundler": "原生JavaScript（无打包工具）",
            "obfuscation_techniques": ["string_array"],
            "string_array_var": "_0x5f4a",
            "string_array_location": "第3行",
            "decrypt_function": "_0x3d2a",
            "expected_output": "signtoken:md5sha256",
        },
    },
    2: {
        "name": "字符串数组 + 控制流平坦化",
        "description": "在字符串数组基础上增加控制流平坦化，使代码逻辑更难追踪",
        "code": LEVEL_2_SAMPLE,
        "techniques": ["string_array", "control_flow_flattening"],
        "difficulty": "初级",
        "answers": {
            "bundler": "原生JavaScript（无打包工具）",
            "obfuscation_techniques": ["string_array", "control_flow_flattening"],
            "string_array_var": "_0x4a5b",
            "control_flow_function": "generateSign",
            "switch_cases": 3,
            "expected_output": "sign:md5",
        },
    },
    3: {
        "name": "字符串数组 + 控制流平坦化 + CryptoJS",
        "description": "引入真实加密库（CryptoJS），学习如何识别和使用加密库",
        "code": LEVEL_3_SAMPLE,
        "techniques": ["string_array", "control_flow_flattening", "crypto_library"],
        "difficulty": "中级",
        "answers": {
            "bundler": "原生JavaScript（无打包工具）",
            "obfuscation_techniques": ["string_array", "control_flow_flattening", "crypto_library"],
            "string_array_var": "_0x6b7c",
            "control_flow_function": "generateSign",
            "crypto_library": "CryptoJS（模拟）",
            "crypto_method": "MD5",
            "note": "注意：Level 3不包含对象属性混淆，只有Level 4和Level 6包含"
        },
    },
    4: {
        "name": "CryptoJS典型用法（MD5/SHA256/AES）",
        "description": "学习真实项目中CryptoJS的常见使用模式，包括MD5、SHA256和AES加密",
        "code": LEVEL_4_ENHANCED_SAMPLE,
        "techniques": ["string_array", "control_flow_flattening", "crypto_library", "md5", "sha256", "aes"],
        "difficulty": "高级",
        "answers": {
            "bundler": "原生JavaScript（无打包工具）",
            "obfuscation_techniques": ["string_array", "control_flow_flattening", "crypto_library", "object_property_mangling"],
            "crypto_methods": ["MD5", "SHA256", "AES"],
            "control_flow_function": "generateSign",
            "switch_cases": 4,
        },
    },
    5: {
        "name": "WebAssembly (WASM) 调用示例",
        "description": "学习如何识别和使用WebAssembly进行加密计算，了解WASM模块的加载和调用",
        "code": LEVEL_5_SAMPLE,
        "techniques": ["webassembly", "wasm", "crypto_library"],
        "difficulty": "高级",
        "answers": {
            "bundler": "原生JavaScript（无打包工具）",
            "obfuscation_techniques": ["webassembly", "object_property_mangling"],
            "wasm_function": "loadWasmModule",
            "wasm_exports": ["encrypt", "hash"],
            "wasm_call_pattern": "wasmModule.instance.exports.encrypt",
        },
    },
    6: {
        "name": "综合混淆（所有技术组合）",
        "description": "最复杂的混淆场景，包含字符串数组、控制流平坦化、对象属性混淆、加密库等多种技术的组合使用",
        "code": LEVEL_6_SAMPLE,
        "techniques": ["string_array", "control_flow_flattening", "object_property_mangling", "crypto_library", "md5", "base64"],
        "difficulty": "专家",
        "answers": {
            "bundler": "原生JavaScript（无打包工具）",
            "obfuscation_techniques": ["string_array", "control_flow_flattening", "object_property_mangling", "crypto_library"],
            "string_array_var": "_0xa1b2",
            "object_mangling_var": "_0xc3d4",
            "control_flow_function": "generateSign",
            "switch_cases": 5,
            "crypto_methods": ["MD5", "Base64"],
        },
    },
    7: {
        "name": "Webpack打包示例（字符串数组混淆）",
        "description": "学习识别Webpack打包工具的特征，以及打包后的代码结构",
        "code": LEVEL_7_WEBPACK_SAMPLE,
        "techniques": ["string_array"],
        "difficulty": "中级",
        "answers": {
            "bundler": "webpack",
            "obfuscation_techniques": ["string_array"],
            "string_array_var": "_0x5f4a",
            "webpack_features": ["__webpack_require__", "__webpack_modules__", "__webpack_module_cache__"],
            "decrypt_function": "_0x3d2a",
        },
    },
    8: {
        "name": "Vite打包示例（字符串数组 + 控制流平坦化）",
        "description": "学习识别Vite打包工具的特征，以及打包后的代码结构",
        "code": LEVEL_8_VITE_SAMPLE,
        "techniques": ["string_array", "control_flow_flattening"],
        "difficulty": "中级",
        "answers": {
            "bundler": "Vite（或Rollup，Vite生产模式使用Rollup打包）",
            "bundler_detection_note": "Vite在生产模式下使用Rollup打包，输出IIFE格式代码，没有明显的Vite特征标识。可以通过以下特征推断：1) IIFE格式 (function() {...})(); 2) 'use strict' 3) 无模块系统（无__webpack_require__等）",
            "obfuscation_techniques": ["string_array", "control_flow_flattening"],
            "string_array_var": "_0x4a5b",
            "control_flow_function": "generateSign",
            "switch_cases": 3,
            "vite_features": ["IIFE格式", "'use strict'", "无模块系统标识"],
            "detection_difficulty": "困难（Vite打包后特征不明显，需要结合代码结构推断）",
        },
    },
}


def get_sample_code(level: int) -> dict:
    """
    获取指定关卡的教学样例代码
    
    Args:
        level: 关卡等级（1-6）
    
    Returns:
        包含代码和元信息的字典
    """
    if level not in SAMPLE_CODES:
        raise ValueError(f"关卡 {level} 不存在，可用关卡: {list(SAMPLE_CODES.keys())}")
    
    return SAMPLE_CODES[level]


def list_all_samples() -> list:
    """
    列出所有可用的教学样例
    
    Returns:
        所有样例的列表
    """
    return [
        {
            "level": level,
            **info
        }
        for level, info in SAMPLE_CODES.items()
    ]


def get_sample_by_technique(technique: str) -> list:
    """
    根据混淆技术查找相关样例
    
    Args:
        technique: 混淆技术名称
    
    Returns:
        包含该技术的样例列表
    """
    results = []
    for level, info in SAMPLE_CODES.items():
        if technique in info["techniques"]:
            results.append({
                "level": level,
                **info
            })
    return results

