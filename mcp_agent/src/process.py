import sys
from pathlib import Path
from langchain_core.messages import ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langchain_gigachat import GigaChat
from loguru import logger

from src.utils.secrets import GIGACHAT_CREDENTIALS, LLM_PROVIDER, OPENROUTER_API_KEY

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MCP_SERVER_PATH = PROJECT_ROOT / "mcp-server.py"


def get_tools_used(response: dict) -> list[dict]:
    """Извлекает информацию об инструментах, использованных в ответе агента."""
    tools = []
    for m in response["messages"]:
        if isinstance(m, ToolMessage):
            tools.append({
                "name": m.name,
                "result": m.content,
                "tool_call_id": m.tool_call_id,
            })
    return tools


def get_resources_map(resources) -> dict[str, str]:
    """Преобразует список MCP-ресурсов в словарь {uri: text_content}."""
    res_map: dict[str, str] = {}
    for blob in resources:
        uri = str(blob.metadata.get("uri", "unknown"))
        logger.info(f"Ресурс загружен | URI: {uri}, MIME: {blob.mimetype}")
        res_map[uri] = blob.as_string()
    return res_map


def get_resource_content(resources, uri_filter: str = "entry-weather-example://weather-letter") -> str:
    """Извлекает содержимое ресурса по полному URI или его подстроке."""
    res_map = get_resources_map(resources)
    for uri, content in res_map.items():
        if uri_filter in uri:
            return content
    return ""


def client_setup(transport: str = "stdio", http_url: str = "http://127.0.0.1:8000/mcp", include_web_search: bool = False):
    """Создает MultiServerMCPClient для локального MCP-сервера (stdio или streamable-http)."""
    if transport == "streamable-http":
        servers = {
            "main": {
                "transport": "streamable_http",
                "url": http_url,
            }
        }
    else:
        servers = {
            "main": {
                "transport": "stdio",
                "command": sys.executable,
                "args": [str(MCP_SERVER_PATH)],
                "env": {"IS_STDIO": "True"},
            }
        }

    if include_web_search:
        servers["web_search"] = {
            "transport": "stdio",
            "command": "uvx",
            "args": ["duckduckgo-mcp-server"],
        }

    return MultiServerMCPClient(servers)


def model_setup():
    """Инициализирует LLM (по умолчанию GigaChat-2, либо OpenRouter при LLM_PROVIDER=openrouter)."""
    if LLM_PROVIDER != "openrouter" and GIGACHAT_CREDENTIALS:
        logger.info("Используется модель: GigaChat-2")
        return GigaChat(
            credentials=GIGACHAT_CREDENTIALS,
            model="GigaChat-2",
            temperature=0.1,
            verify_ssl_certs=False,
            max_retries=4,
            retry_backoff_factor=1.5,
        )

    logger.info("Используется модель: OpenRouter (nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free)")
    return ChatOpenAI(
        model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
        base_url="https://openrouter.ai/api/v1",
        temperature=0.1,
        api_key=OPENROUTER_API_KEY,
        max_tokens=1000,
        timeout=45,
    )
