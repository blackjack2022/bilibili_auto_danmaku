import asyncio
import json
import os
import random
from bilibili_api import live, Credential, Danmaku


class BilibiliDanmakuSender:
    def __init__(self, config_file="config.json"):
        """
        初始化弹幕发送器，从配置文件加载参数
        :param config_file: 配置文件路径
        """
        self.config_file = config_file
        self.config = self._load_config()
        self.credentials = self._init_credentials()
        self.running = False

    def _load_config(self):
        """加载配置文件"""
        if not os.path.exists(self.config_file):
            self._create_default_config()
            raise FileNotFoundError(
                f"配置文件不存在，已创建默认配置文件: {self.config_file}")

        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            raise Exception(f"加载配置文件失败: {e}")

    def _create_default_config(self):
        """创建默认配置文件"""
        default_config = {
            "room_id": 123456,
            "interval_range": [10, 30],
            "messages": [
                "666666",
                "主播太厉害了！",
                "支持一下",
                "这个直播不错",
                "前排围观"
            ],
            "account_pool": [
                {
                    "sessdata": "你的sessdata",
                    "bili_jct": "你的bili_jct",
                    "dedeuserid": "你的用户ID"
                }
            ]
        }

        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(default_config, f, ensure_ascii=False, indent=4)

    def _init_credentials(self):
        """初始化所有账号的凭证"""
        credentials = []
        for account in self.config.get("account_pool", []):
            try:
                cred = Credential(
                    sessdata=account["sessdata"],
                    bili_jct=account["bili_jct"],
                    dedeuserid=account["dedeuserid"]
                )
                credentials.append(cred)
            except Exception as e:
                print(f"初始化账号 {account.get('dedeuserid')} 失败: {e}")
        return credentials

    async def send_danmaku(self, credential, message):
        """发送单条弹幕"""
        try:
            room = live.LiveRoom(self.config.get("room_id"), credential)

            # 创建Danmaku实例，设置弹幕内容和属性
            danmaku = Danmaku(
                text=message
            )

            # 发送弹幕（传递Danmaku实例而非字符串）
            # 发送弹幕（传递Danmaku实例而非字符串）
            result = await room.send_danmaku(danmaku)
            print(f"result {result}")
            print(f"账号 {credential.dedeuserid} 发送弹幕成功: {message}")
            return True
        except Exception as e:
            print(f"账号 {credential.dedeuserid} 发送弹幕失败: {e}")
            return False

    async def account_sender(self, credential):
        """单个账号的弹幕发送循环"""
        while self.running:
            # 随机选择一条消息
            message = random.choice(self.config["messages"])
            # 发送弹幕
            await self.send_danmaku(credential, message)
            # 随机等待一段时间
            sleep_time = random.uniform(*self.config["interval_range"])
            print(
                f"账号 {credential.dedeuserid} 等待 {sleep_time:.2f} 秒后发送下一条弹幕")
            await asyncio.sleep(sleep_time)

    def start(self):
        """开始发送弹幕"""
        self.running = True
        print(
            f"开始向直播间 {self.config['room_id']} 发送弹幕，共 {len(self.credentials)} 个账号")

        # 创建事件循环
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        # 为每个账号创建一个发送任务
        tasks = [self.account_sender(cred) for cred in self.credentials]

        try:
            loop.run_until_complete(asyncio.gather(*tasks))
        except KeyboardInterrupt:
            print("用户中断程序")
        finally:
            loop.close()
            self.running = False
            print("程序已停止")

    def stop(self):
        """停止发送弹幕"""
        self.running = False
        print("正在停止发送弹幕...")


if __name__ == "__main__":
    try:
        # 可以指定配置文件路径，默认使用当前目录下的config.json
        sender = BilibiliDanmakuSender()
        sender.start()
    except KeyboardInterrupt:
        sender.stop()
    except Exception as e:
        print(f"程序出错: {e}")
