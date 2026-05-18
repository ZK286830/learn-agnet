# learn-agnet

一个最小可运行的大模型调用示例，支持 OpenAI 和 DeepSeek。程序会自动读取项目根目录下的 `.env`。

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

如果只配置 OpenAI，程序默认使用 OpenAI：

```powershell
$env:OPENAI_API_KEY="你的 API Key"
```

如果配置了 DeepSeek API Key，程序会自动使用 DeepSeek，不需要再配置 `OPENAI_API_KEY`：

```powershell
$env:DEEPSEEK_API_KEY="你的 DeepSeek API Key"
```

也可以显式指定 provider：

```powershell
$env:LLM_PROVIDER="deepseek"
```

## 运行

```powershell
python -m src.learn_agnet.main "用一句话介绍什么是大语言模型"
```

如果 `.env` 中配置了 `DEEPSEEK_API_KEY`，上面的命令会自动走 DeepSeek；否则默认走 OpenAI。

可以通过 `--model` 指定模型：

```powershell
python -m src.learn_agnet.main --model gpt-5.5 "写一个 Python 学习计划"
```

## 使用 DeepSeek

DeepSeek 提供 OpenAI 兼容接口，默认配置为：

- `DEEPSEEK_BASE_URL=https://api.deepseek.com`
- `DEEPSEEK_MODEL=deepseek-chat`

运行示例：

```powershell
python -m src.learn_agnet.main --provider deepseek "用一句话介绍 DeepSeek"
```

也可以指定模型：

```powershell
python -m src.learn_agnet.main --provider deepseek --model deepseek-chat "写一个 Python 学习计划"
```
