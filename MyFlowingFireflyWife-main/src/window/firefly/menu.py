from PySide6.QtWidgets import QMenu
from PySide6.QtGui import QAction, QIcon
# 完全延迟导入ManagementWindow，避免导入时创建QWidget
# 不在模块级别导入任何可能创建QWidget的模块


class Menu:
    def __init__(self, parent=None) -> None:
        self.parent = parent
        self._live2d_window = None  # 缓存Live2D窗口实例
        self._management_window = None  # 缓存管理窗口实例
        
    def contextMenuEvent(self, e):
        # 立即保存位置，避免事件对象被删除
        pos = e.globalPos()
        # 使用QTimer延迟创建菜单，确保QApplication已完全初始化
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, lambda: self._createAndShowMenu(pos))
    
    def _createAndShowMenu(self, pos):
        """延迟创建并显示菜单"""
        self.menu = QMenu(self.parent)
        
        # 创建游动动作
        self.freeWalkingAction = QAction("游动", self.menu)
        self.freeWalkingAction.triggered.connect(
            lambda: self.parent.setFreeWalking()
        )
        
        # 创建喂食动作
        self.feedingAction = QAction("喂食", self.menu)
        self.feedingAction.triggered.connect(
            lambda: self.parent.actionEventQThread.eatEvent()
        )
        
        # 创建睡觉动作
        self.sleepAction = QAction("睡觉", self.menu)
        self.sleepAction.triggered.connect(
            lambda: self.parent.actionEventQThread.sleepEvent()
        )
        
        # 创建Live2D动作
        self.live2dAction = QAction("Live2D", self.menu)
        self.live2dAction.triggered.connect(self._showLive2D)
        
        # 创建唱歌动作（播放语音）
        self.singAction = QAction("唱歌", self.menu)
        self.singAction.triggered.connect(self._playVoice)
        
        # 创建对话动作
        self.chatAction = QAction("对话", self.menu)
        self.chatAction.triggered.connect(self._showChatDialog)
        
        # 创建退出动作
        self.exitAction = QAction("退出", self.menu)
        self.exitAction.triggered.connect(
            lambda: self.parent.close()
        )
        
        self.menu.addActions([
            self.freeWalkingAction,
            self.sleepAction,
            self.feedingAction,
            self.live2dAction,
            self.singAction,
            self.chatAction
        ])
        self.menu.addSeparator()
        self.menu.addAction(self.exitAction)

        self.menu.exec(pos)
    
    def _showLive2D(self):
        """显示Live2D窗口"""
        try:
            # 延迟导入Live2D模块，避免导入时创建QWidget
            from PySide6.QtCore import QTimer
            QTimer.singleShot(0, self._createLive2DWindow)
        except Exception as e:
            from loguru import logger
            logger.error(f"打开Live2D窗口失败: {e}")
    
    def _createLive2DWindow(self):
        """创建Live2D窗口"""
        try:
            # 确保QApplication存在
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                return
            
            # 动态导入Live2D模块
            import importlib
            live2d_module = importlib.import_module('src.window.web.live2d.Live2dEngineView')
            Live2dWindow = live2d_module.MainWindow
            
            # 检查是否已有窗口实例
            if not hasattr(self, '_live2d_window') or self._live2d_window is None or not self._live2d_window.isVisible():
                # 隐藏主窗口
                if self.parent:
                    self.parent.hide()
                
                # 创建Live2D窗口，传入主窗口引用以便关闭时恢复
                self._live2d_window = Live2dWindow(firefly_window=self.parent)
                self._live2d_window.show()
            else:
                self._live2d_window.raise_()
                self._live2d_window.activateWindow()
        except Exception as e:
            from loguru import logger
            logger.error(f"打开Live2D窗口失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
    
    def _playVoice(self):
        """播放语音/唱歌"""
        try:
            # 触发播放语音功能
            if hasattr(self.parent, 'playFireflyVoice'):
                # 可以播放一个随机的语音，或者特定的语音
                # 这里播放一个通用语音
                self.parent.playFireflyVoice("VoiceOnStart")
        except Exception as e:
            from loguru import logger
            logger.error(f"播放语音失败: {e}")
    
    def _showChatDialog(self):
        """显示对话输入对话框"""
        try:
            from PySide6.QtWidgets import QInputDialog
            from PySide6.QtCore import QTimer
            
            # 延迟创建对话框，确保QApplication已完全初始化
            QTimer.singleShot(0, self._createChatDialog)
        except Exception as e:
            from loguru import logger
            logger.error(f"打开对话对话框失败: {e}")
    
    def _createChatDialog(self):
        """创建对话输入对话框"""
        try:
            from PySide6.QtWidgets import QInputDialog, QMessageBox
            from PySide6.QtCore import QTimer
            
            # 创建输入对话框
            text, ok = QInputDialog.getText(
                self.parent,
                "与流萤对话",
                "你想对流萤说什么？",
                text=""
            )
            
            if ok and text.strip():
                # 开始AI对话
                self._startAIChat(text.strip())
        except Exception as e:
            from loguru import logger
            logger.error(f"创建对话对话框失败: {e}")
    
    def _startAIChat(self, user_message: str):
        """开始AI对话"""
        try:
            # 动态导入AI对话模块
            import importlib
            ai_chat_module = importlib.import_module('src.AIChat.main')
            AIChat = ai_chat_module.AIChat
            
            # 创建AI对话实例
            ai_chat = AIChat()
            chat_thread = ai_chat.chat(user_message)
            
            # 连接信号
            chat_thread.result.connect(lambda result: self._showChatResult(result))
            chat_thread.error.connect(lambda error: self._showChatError(error))
            
            # 启动对话线程
            chat_thread.start()
            
            # 显示等待提示
            from PySide6.QtWidgets import QMessageBox
            msg = QMessageBox(self.parent)
            msg.setWindowTitle("对话中")
            msg.setText("流萤正在思考...")
            msg.setStandardButtons(QMessageBox.NoButton)
            msg.show()
            
            # 保存消息框引用，以便后续关闭
            self._waiting_msg = msg
            
        except Exception as e:
            from loguru import logger
            logger.error(f"启动AI对话失败: {e}")
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self.parent, "错误", f"启动对话失败: {e}")
    
    def _showChatResult(self, result: dict):
        """显示对话结果"""
        try:
            # 关闭等待提示
            if hasattr(self, '_waiting_msg'):
                self._waiting_msg.close()
                del self._waiting_msg
            
            # 使用弹窗显示对话结果
            from src.window.message.interface import PopupInterface
            from src.window.message.interface import DEF_IMG
            
            # 显示流萤的回复
            popup = PopupInterface(
                result.get('ai_reply', ''),
                DEF_IMG
            )
            popup.show()
            
        except Exception as e:
            from loguru import logger
            logger.error(f"显示对话结果失败: {e}")
    
    def _showChatError(self, error: str):
        """显示对话错误"""
        try:
            # 关闭等待提示
            if hasattr(self, '_waiting_msg'):
                self._waiting_msg.close()
                del self._waiting_msg
            
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self.parent, "对话失败", error)
        except Exception as e:
            from loguru import logger
            logger.error(f"显示对话错误失败: {e}")
    
    def _showManagementWindow(self):
        """延迟导入并显示管理窗口"""
        # 确保QApplication已存在
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            from loguru import logger
            logger.error("QApplication不存在，无法打开管理窗口")
            return
        
        # 处理所有待处理的事件，确保QApplication完全初始化
        app.processEvents()
        
        # 使用更长的延迟，确保QApplication已完全初始化
        from PySide6.QtCore import QTimer
        QTimer.singleShot(50, self._createManagementWindow)
    
    def _createManagementWindow(self):
        """创建管理窗口"""
        try:
            # 确保QApplication完全准备好
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            if app is None:
                from loguru import logger
                logger.error("QApplication不存在，无法打开管理窗口")
                return
            
            # 处理所有待处理的事件，确保QApplication完全初始化
            app.processEvents()
            
            # 完全延迟导入，避免在模块导入时创建QWidget
            # 使用importlib动态导入，确保在QApplication存在后才导入
            import importlib
            management_module = importlib.import_module('src.window.management.ManagementWindow')
            ManagementWindow = management_module.MainWindow
            
            # 检查是否已有窗口实例
            if self._management_window is None or not hasattr(self._management_window, 'isVisible') or not self._management_window.isVisible():
                # 再次处理事件，确保导入后的所有初始化都完成
                app.processEvents()
                self._management_window = ManagementWindow(self.parent)
                # 再次处理事件，确保窗口创建完成
                app.processEvents()
                self._management_window.show()
            else:
                # 如果窗口已存在，则激活它
                self._management_window.raise_()
                self._management_window.activateWindow()
        except Exception as e:
            from loguru import logger
            logger.error(f"打开管理窗口失败: {e}")
            import traceback
            logger.error(traceback.format_exc())
