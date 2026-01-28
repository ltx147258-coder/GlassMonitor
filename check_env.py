#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import platform

def check_environment():
    print("=== 环境验证报告 ===")
    print(f"Python版本: {sys.version}")
    print(f"操作系统: {platform.system()} {platform.release()}")
    print(f"Python路径: {sys.executable}")
    
    # 检查必要模块
    required_modules = ['os', 'sys', 'datetime', 'json']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✓ {module} 模块可用")
        except ImportError:
            missing_modules.append(module)
            print(f"✗ {module} 模块缺失")
    
    if missing_modules:
        print(f"\n警告: {len(missing_modules)} 个模块缺失")
        return False
    else:
        print("\n✓ 基础环境验证通过")
        return True

if __name__ == "__main__":
    check_environment()
    
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import platform
import subprocess

def check_environment():
    print("=== 玻璃期货监控系统 - 环境验证报告 ===")
    print(f"Python版本: {sys.version}")
    print(f"操作系统: {platform.system()} {platform.release()}")
    print(f"Python路径: {sys.executable}")
    
    # 检查必要模块
    required_modules = [
        ('streamlit', '>=1.28.0'),
        ('plotly', '>=5.10.0'),
        ('akshare', '>=0.3.0'),
        ('pandas', '>=2.0.0'),
        ('numpy', '>=1.24.0'),
        ('requests', '>=2.31.0'),
    ]
    
    print("\n=== 依赖模块检查 ===")
    missing_modules = []
    
    for module, version in required_modules:
        try:
            mod = __import__(module)
            print(f"✓ {module} {getattr(mod, '__version__', '未知版本')}")
        except ImportError:
            missing_modules.append(module)
            print(f"✗ {module} 未安装")
    
    # 检查Homebrew
    print("\n=== 系统工具检查 ===")
    try:
        brew_version = subprocess.check_output(['brew', '--version'], 
                                              stderr=subprocess.STDOUT, 
                                              text=True).split('\n')[0]
        print(f"✓ {brew_version}")
    except:
        print("✗ Homebrew 未找到")
    
    # 检查SQLCipher
    try:
        import pysqlcipher3
        print("✓ SQLCipher 已安装")
    except ImportError:
        print("✗ SQLCipher 未安装，请运行: pip install pysqlcipher3")
    
    print("\n=== 总结 ===")
    if missing_modules:
        print(f"❌ 发现 {len(missing_modules)} 个模块缺失: {', '.join(missing_modules)}")
        print("请运行: pip install -r requirements.txt")
        return False
    else:
        print("✅ 所有依赖检查通过")
        return True

if __name__ == "__main__":
    if check_environment():
        sys.exit(0)
    else:
        sys.exit(1)
