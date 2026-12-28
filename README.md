# 深度学习第四次作业：本地 Qwen-Agent

## 项目简介

使用 vLLM 部署本地 Qwen3-0.6B，通过 Qwen-Agent 实现计算器工具调用，并提供 Gradio 网页界面。

已验证的流程：用户提出计算任务 → 模型请求调用 calculator → Python 执行计算 → 模型根据工具结果回答。

## 环境要求

- Linux、Python 3.12
- NVIDIA GPU 和兼容的驱动
- 原实验使用 RTX 3090（24GB 显存）
- 两个独立 Python 环境分别运行 vLLM 和 Qwen-Agent

模型权重不包含在仓库中，首次运行需要联网下载。没有 CUDA GPU 的环境无法按本说明启动模型服务。

## 文件说明

- `tools.py`：计算器工具，只允许数字、括号和加减乘除
- `agent_cli.py`：命令行 Agent，输出工具调用记录
- `app.py`：网页界面
- `start_model.sh`：启动 vLLM 服务
- `requirements-*.txt`：主要依赖
- `environment-*.txt`：原实验环境完整版本记录，供排查参考

## 运行方法

### 1. 下载项目并创建环境

```bash
git clone https://github.com/longyimicha-lab/DL_hw_4.git
cd DL_hw_4

python3 -m pip install uv
uv venv --python 3.12 --seed .venv-vllm
uv venv --python 3.12 --seed .venv-agent

uv pip install --python .venv-vllm/bin/python -r requirements-vllm.txt --torch-backend=auto
uv pip install --python .venv-agent/bin/python -r requirements-agent.txt
```

vLLM 环境需要使用与 GPU 驱动兼容的 PyTorch CUDA 构建。原实验为 PyTorch 2.14.0+cu132、vLLM 0.33.0。

### 2. 下载模型

```bash
source .venv-vllm/bin/activate
hf download Qwen/Qwen3-0.6B --local-dir models/Qwen3-0.6B
```

模型地址：https://huggingface.co/Qwen/Qwen3-0.6B

### 3. 终端一：启动模型服务

```bash
bash start_model.sh
```

保持运行。脚本设置了 `VLLM_USE_FLASHINFER_SAMPLER=0`，用于避开原实验环境中的 FlashInfer 采样内核编译错误。

检查服务：

```bash
curl http://127.0.0.1:8000/v1/models
```

### 4. 终端二：测试 Agent

```bash
source .venv-agent/bin/activate
python tools.py
python agent_cli.py
```

在 `用户：` 提示后输入：

```text
请使用 calculator 工具计算 12345*6789+24680，并根据工具结果告诉我答案。
```

正确结果是 `83834885`。终端应出现 `[工具实际执行]`，并输出工具调用、工具结果和最终回答。

输入 `exit` 退出命令行聊天。

### 5. 启动网页

保持终端一的模型服务运行，在终端二执行：

```bash
python app.py
```

浏览器访问 http://127.0.0.1:7860 。远程服务器需要通过 VS Code 或 SSH 转发 7860 端口。

## 说明

本项目不需要商业模型 API Key。Qwen3-0.6B 参数量较小，工具调用并非每次都稳定；应通过实际工具执行记录判断调用是否成功。
