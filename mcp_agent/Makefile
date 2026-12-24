# Установка зависимостей
setup:
	uv sync

# Запуск MCP сервера STDIO с Inspector
mcp_stdio:
	npx @modelcontextprotocol/inspector uv run --with fastmcp mcp-server.py

# Запуск MCP сервера Streamable HTTP (в терминале 1), затем make inspector (в терминале 2)
mcp:
	uv run python mcp-server.py

# Запуск MCP Inspector
inspector:
	npx @modelcontextprotocol/inspector

# Запуск агента, который взаимодействует с MCP сервером
agent:
	uv run python main.py
