# -*- coding: utf-8 -*-
"""检查项目依赖包安装状态"""
import sys

print("=" * 50)
print("检查依赖包安装状态")
print("=" * 50)

packages_to_check = [
    ("ordered_set", "ordered-set"),
    ("qfluentwidgets", "PySide6-Fluent-Widgets"),
    ("qframelesswindow", "PySideSix-Frameless-Window"),
    ("zstandard", "zstandard"),
]

missing = []
installed = []

for module_name, package_name in packages_to_check:
    try:
        __import__(module_name)
        installed.append(package_name)
        print(f"✅ {package_name}: 已安装")
    except ImportError:
        missing.append(package_name)
        print(f"❌ {package_name}: 未安装")

print("\n" + "=" * 50)
if missing:
    print(f"\n缺失 {len(missing)} 个包:")
    for pkg in missing:
        print(f"  - {pkg}")
    print("\n安装命令:")
    print(f"pip install {' '.join(missing)}")
else:
    print("\n✅ 所有必需的包都已安装！")
print("=" * 50)



