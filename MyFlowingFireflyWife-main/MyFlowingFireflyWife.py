# -*- coding: utf-8 -*-
import sys
import os

# 添加项目本地packages目录到Python路径（如果存在）
_packages_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'packages')
if os.path.exists(_packages_dir):
    sys.path.insert(0, _packages_dir)

# 必须先创建 QApplication，然后才能导入可能创建 QWidget 的模块
from PySide6.QtWidgets import QApplication
app = QApplication(sys.argv)

# 配置日志（在创建 QApplication 之后）
from loguru import logger
log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log")
os.makedirs(log_dir, exist_ok=True)
logger.add(os.path.join(log_dir, "latest.log"), rotation="500 MB")

# 现在可以安全地导入 FireflyWindow 模块
# 直接导入 FireflyWindow.py 模块，避免 __init__.py 的问题
try:
    from src.window.firefly.FireflyWindow import MainWindow
except Exception as e:
    print(f"导入模块失败: {e}")
    import traceback
    traceback.print_exc()
    input("按回车键退出...")
    sys.exit(1)

if __name__ == '__main__':
    try:
        window = MainWindow(app)
        window.show()
        sys.exit(app.exec())
    except Exception as e:
        logger.error(f"启动窗口失败: {e}")
        import traceback
        logger.error(traceback.format_exc())
        print(f"错误: {e}")
        traceback.print_exc()
        input("按回车键退出...")
        sys.exit(1)
