import os.path
import sys
import json
from PySide6.QtWidgets import QMainWindow, QApplication, QMenu
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, Signal, QUrl
from PySide6.QtGui import QAction  # 正确的导入位置
from src.window.web.live2d import Live2dHttpServer


def readConfig() -> dict:
    """
    读取live2d的配置
    @return: dict
    """
    path = os.path.join(
        os.getcwd(),
        'data', 'config',
        'live2d.config.json')
    with open(path, 'r', encoding='utf-8') as f:
        return json.loads(f.read())


class CustomWebEngineView(QWebEngineView):
    # 定义一个信号，可以传递需要的数据
    pageLoaded = Signal(str)
    """
    自定义 QWebEngineView 类，添加右键菜单和窗口移动事件。
    """

    def __init__(self, parent=None):
        super(CustomWebEngineView, self).__init__(parent)
        # 全局变量，保存模型名称
        self.model_name = 'firefly'

        self.rightClickMenu = QMenu(self)
        # 刷新页面的 QAction
        self.refreshAction = QAction("刷新", self)
        self.refreshAction.triggered.connect(self.reload)

        # 切换模型链接 - 二级菜单
        self.modelMenu = QMenu("切换模型", self)
        self.fireflyAction = QAction("流萤", self)
        self.fireflyAction.triggered.connect(lambda: self.loadModel('firefly'))
        self.chunAction = QAction("椿", self)
        self.chunAction.triggered.connect(lambda: self.loadModel('chun'))
        self.modelMenu.addAction(self.fireflyAction)
        self.modelMenu.addAction(self.chunAction)
        self.rightClickMenu.addMenu(self.modelMenu)

        # 隐藏窗口的 QAction
        self.hideAction = QAction("退出", self)
        self.hideAction.triggered.connect(self.parent().close)
        # 添加右键菜单
        self.rightClickMenu.addAction(self.refreshAction)
        self.rightClickMenu.addAction(self.hideAction)

    def loadModel(self, model_name: str) -> None:
        """
        切换模型链接。
        :param model_name: 模型名称。
        """
        self.model_name = model_name
        url = f'http://127.0.0.1:8687/{model_name}'
        self.load(QUrl(url))
        # 通知主窗口调整大小
        if self.parent():
            self.parent().adjustWindowSize(model_name)

    # 当页面加载完成时，发出信号
    def loadFinished(self, result):
        if result:
            if self.model_name == 'chun':
                self.pageLoaded.emit('chun-reload')
            else:
                self.pageLoaded.emit(self.model_name)  # 发射信号，并传递模型名称

    def contextMenuEvent(self, event):
        """
        处理上下文菜单事件，显示自定义的右键菜单（在鼠标位置显示，保持原有设计）。

        @param event: 鼠标事件对象。
        """
        # 在鼠标位置显示右键菜单（保持原有设计）
        self.rightClickMenu.exec(event.globalPos())

    def closeEvent(self, event):
        """
        重写关闭窗口事件
        @param event:
        @return: None
        """
        event.accept()


# 全局服务器线程实例（单例模式）
_server_thread = None

class MainWindow(QMainWindow):
    """
    主窗口类，负责创建和管理Live2D查看器的界面和交互。
    """

    def __init__(self, firefly_window=None):
        super().__init__()
        self.firefly_window = firefly_window  # 保存流萤窗口引用
        self.live2dConfigDict = readConfig()
        self.model_name = self.live2dConfigDict['current-model']
        
        # 使用全局服务器线程（单例模式，避免重复启动）
        global _server_thread
        if _server_thread is None or not _server_thread.isRunning():
            _server_thread = Live2dHttpServer.FlaskThread(8687)
            _server_thread.started.connect(self.startedConnection)
            _server_thread.start()
        self.server_thread = _server_thread

        self.browser = CustomWebEngineView(self)
        # 设置自定义的 QWebEngineView
        self.browser.setMouseTracking(True)  # 开启鼠标跟踪
        self.browser.page().setBackgroundColor(Qt.transparent)  # 设置浏览器背景透明
        # 通过CSS隐藏滚动条（在页面加载后注入）
        self.browser.pageLoaded.connect(self._hideScrollBars)
        self.browser.pageLoaded.connect(self.adjustWindowSize)  # 连接信号
        self.setCentralWidget(self.browser)

        url = f'http://127.0.0.1:8687/{self.model_name}'
        # 设置HTML文件的路径
        self.browser.load(QUrl(url))

        self.setWindowTitle('Live2D Viewer')
        # 设置初始窗口大小（根据模型设置合适的大小）
        self.adjustWindowSize(self.model_name)

        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        # 设置窗口属性，包括无边框和始终置顶
        self.setAttribute(Qt.WA_TranslucentBackground)
        # 设置窗口背景透明
        self.browser.setAttribute(Qt.WA_TranslucentBackground)
        # 设置浏览器背景透明

        # 将窗口移动到屏幕中心
        self._moveToCenter()
    
    def _hideScrollBars(self, model_name: str):
        """通过JavaScript隐藏滚动条"""
        script = """
        var style = document.createElement('style');
        style.innerHTML = 'body, html, #app { overflow: hidden !important; }';
        document.head.appendChild(style);
        """
        self.browser.page().runJavaScript(script)
    
    def _moveToCenter(self):
        """将窗口移动到屏幕中心（稍微向上偏移）"""
        geometry = QApplication.primaryScreen().geometry()
        # 获取屏幕的几何信息
        screen_width = geometry.width()
        screen_height = geometry.height()
        # 计算窗口居中位置，向上偏移50像素
        x = (screen_width - self.width()) // 2
        y = (screen_height - self.height()) // 2 - 50
        self.move(x, y)

    def adjustWindowSize(self, model_name: str):
        """
        根据模型名称调整窗口大小。
        统一使用流萤模型的宽度（500像素）。
        """
        # 统一宽度为500像素（流萤模型的宽度）
        width = 500
        if model_name == 'firefly':
            # 流萤模型：500x700
            height = 700
        elif model_name == 'chun' or model_name == 'chun-reload':
            # 椿模型：使用与流萤相同的宽度500，高度900以完整显示
            height = 900
        else:
            # 默认使用流萤模型的大小
            height = 700
        
        # 设置固定大小，确保宽度始终为500
        self.setFixedSize(width, height)
        # 调整大小后重新居中
        self._moveToCenter()

    def closeEvent(self, event):
        """
        窗口关闭事件处理，关闭HTTP服务器线程，并恢复流萤窗口。
        @param event: 窗口事件对象。
        """
        # 不关闭服务器线程，因为可能还有其他窗口在使用
        # 只有在所有窗口都关闭时才关闭服务器（这里简化处理，保持服务器运行）
        
        # 恢复显示流萤窗口
        if self.firefly_window:
            self.firefly_window.show()
            self.firefly_window.raise_()
            self.firefly_window.activateWindow()
        
        return super().closeEvent(event)

    @staticmethod
    def startedConnection():
        """
        处理HTTP服务器连接启动事件。
        """
        print('startedConnection')


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
