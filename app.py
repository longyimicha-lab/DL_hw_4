from qwen_agent.gui import WebUI
from agent_cli import build_bot


if __name__ == "__main__":
    bot = build_bot()

    print("正在启动 Qwen-Agent 网页界面……")

    WebUI(bot).run(
        server_name="127.0.0.1",
        server_port=7860,
        share=False
    )
