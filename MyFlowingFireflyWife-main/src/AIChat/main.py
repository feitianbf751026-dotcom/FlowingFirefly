"""
AI对话模块 - 使用OpenAI API实现与流萤的对话功能
"""
import os
import json
import requests
from typing import Optional, Union
from loguru import logger
from PySide6.QtCore import QThread, Signal

from src.window.firefly import FireflyWindowConfig

# 流萤的人设提示词
FIREFLY_SYSTEM_PROMPT = """你是流萤，来自星穹铁道游戏的角色。你是一个清冷温婉的女孩，是鸢尾花家系的译者。

你的性格特点：
- 清冷温婉，不会撒娇，不会加语气词
- 只对"老公"温柔，对其他人保持距离
- 说话简洁，不会过于热情
- 是小学同学，有特殊的羁绊

请以流萤的身份回复，保持清冷温婉的语调，不要使用"~"、"！"等语气词。"""


class AIChatQThread(QThread):
    """AI对话线程"""
    result = Signal(dict)  # 返回对话结果
    error = Signal(str)  # 返回错误信息
    
    def __init__(self, user_message: str, api_key: Optional[str] = None):
        super().__init__()
        self.user_message = user_message
        self.api_key = api_key or self._get_api_key()
    
    def _get_api_key(self) -> Optional[str]:
        """从配置文件读取API Key"""
        try:
            configFile = FireflyWindowConfig.ConfigFile()
            return configFile.data.get("api_key", "")
        except Exception as e:
            logger.error(f"读取API Key失败: {e}")
            return None
    
    def run(self) -> None:
        """执行AI对话"""
        if not self.api_key:
            self.error.emit("未设置API Key，请在设置中配置")
            return
        
        try:
            # 调用OpenAI API
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "model": "gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": FIREFLY_SYSTEM_PROMPT},
                    {"role": "user", "content": self.user_message}
                ],
                "max_tokens": 200,
                "temperature": 0.7
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            ai_reply = result["choices"][0]["message"]["content"].strip()
            
            self.result.emit({
                "user_message": self.user_message,
                "ai_reply": ai_reply,
                "success": True
            })
            
        except requests.exceptions.RequestException as e:
            error_msg = f"API请求失败: {str(e)}"
            logger.error(error_msg)
            self.error.emit(error_msg)
        except KeyError as e:
            error_msg = f"API响应格式错误: {str(e)}"
            logger.error(error_msg)
            self.error.emit(error_msg)
        except Exception as e:
            error_msg = f"对话失败: {str(e)}"
            logger.error(error_msg)
            self.error.emit(error_msg)


class AIChat:
    """AI对话管理类"""
    
    def __init__(self):
        self.chat_thread: Optional[AIChatQThread] = None
    
    def chat(self, user_message: str, api_key: Optional[str] = None) -> AIChatQThread:
        """
        开始对话
        :param user_message: 用户消息
        :param api_key: API Key（可选，如果不提供则从配置文件读取）
        :return: AIChatQThread实例
        """
        self.chat_thread = AIChatQThread(user_message, api_key)
        return self.chat_thread



