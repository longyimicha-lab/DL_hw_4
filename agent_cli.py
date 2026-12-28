import json
import traceback

from qwen_agent.agents import Assistant

# 导入并注册 calculator 工具
import tools


def build_bot():
    llm_cfg = {
        "model": "Qwen3-0.6B",
        "model_type": "oai",
        "model_server": "http://127.0.0.1:8000/v1",
        "api_key": "EMPTY",
        "generate_cfg": {
            "temperature": 0.2,
            "max_tokens": 512,
            "max_input_tokens": 3000,
            "use_raw_api": False,
            "extra_body": {
                "chat_template_kwargs": {
                    "enable_thinking": False
                }
            }
        }
    }

    return Assistant(
        llm=llm_cfg,
        system_message=(
            "你是一个中文智能助手。"
            "遇到数学计算任务时，必须调用 calculator 工具，"
            "不能直接心算。"
            "工具返回结果后，根据实际结果回答用户。"
            "普通聊天问题可以直接回答。"
        ),
        function_list=["calculator"]
    )


if __name__ == "__main__":
    bot = build_bot()
    messages = []

    print("Qwen-Agent 已启动，输入 exit 退出。")

    while True:
        query = input("\n用户：").strip()

        if query.lower() in ("exit", "quit"):
            break
        if not query:
            continue

        current_messages = messages + [
            {"role": "user", "content": query}
        ]

        print("\nAgent 正在处理……")

        try:
            response = []
            for response in bot.run(messages=current_messages):
                pass

            print("\n本轮执行记录：")
            print(json.dumps(
                response,
                ensure_ascii=False,
                indent=2,
                default=str
            ))

            messages = current_messages + response

        except Exception:
            traceback.print_exc()
