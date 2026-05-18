# learn-agnet

一个最小可运行的大模型调用示例，基于 OpenAI Python SDK 和 Responses API。

## 准备环境

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 配置密钥

复制 `.env.example` 为 `.env`，然后填入你的 API Key：

```powershell
Copy-Item .env.example .env
```

也可以直接在当前终端设置环境变量：

```powershell
$env:OPENAI_API_KEY="你的 API Key"
```

## 运行

```powershell
python -m src.learn_agnet.main "用一句话介绍什么是大语言模型"
```

可以通过 `--model` 指定模型：

```powershell
python -m src.learn_agnet.main --model gpt-5.5 "写一个 Python 学习计划"
```

