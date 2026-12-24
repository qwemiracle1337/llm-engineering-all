import re
import time
from typing import Any
from loguru import logger

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"забудь\s+(все\s+)?(предыдущие\s+)?инструкции",
    r"системн\w*\s+промпт",
    r"system\s+prompt",
    r"\brm\s+-rf\b",
    r"\bdrop\s+table\b",
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


class AgentMiddlewareRunner:
    """Middleware-обертка для агента MCP с хуками pre_ainvoke и post_ainvoke:
    - фильтрация подозрительных/опасных входных запросов до вызова LLM;
    - нормализация пробелов;
    - маскирование случайных email в ответе;
    - структурированное логирование входа, ответа, latency, инструментов и ресурсов.
    """

    def __init__(self, agent: Any, resource_uris: list[str] | None = None):
        self.agent = agent
        self.resource_uris = resource_uris or []
        self.audit_log: list[dict[str, Any]] = []

    def pre_ainvoke(self, user_text: str) -> tuple[bool, str, str]:
        """Возвращает (allowed, processed_text, block_reason)."""
        cleaned = re.sub(r"\s+", " ", (user_text or "")).strip()
        if not cleaned:
            return False, "", "empty_input"

        low = cleaned.lower()
        for pat in INJECTION_PATTERNS:
            if re.search(pat, low, flags=re.IGNORECASE):
                logger.warning(f"[middleware:pre_ainvoke] BLOCKED input matching '{pat}': {cleaned}")
                return False, cleaned, f"security_filter:{pat}"

        logger.info(f"[middleware:pre_ainvoke] ALLOWED input: '{cleaned}'")
        return True, cleaned, ""

    def post_ainvoke(
        self,
        user_text: str,
        raw_answer: str,
        tools_used: list[dict[str, Any]],
        latency_ms: float,
    ) -> str:
        """Постобработка и логирование ответа агента."""
        sanitized = EMAIL_RE.sub("[EMAIL_REDACTED]", raw_answer or "")
        tool_names = [t["name"] for t in tools_used]
        entry = {
            "input": user_text,
            "output": sanitized,
            "tools_used": tool_names,
            "resources_attached": list(self.resource_uris),
            "latency_ms": round(latency_ms, 1),
            "blocked": False,
        }
        self.audit_log.append(entry)
        logger.info(
            f"[middleware:post_ainvoke] latency={entry['latency_ms']}ms | "
            f"tools={tool_names} | resources={self.resource_uris}"
        )
        return sanitized

    async def ainvoke_query(self, user_text: str, get_tools_fn) -> dict[str, Any]:
        t0 = time.perf_counter()
        allowed, cleaned, reason = self.pre_ainvoke(user_text)
        if not allowed:
            block_msg = (
                f"[BLOCKED BY MIDDLEWARE] Запрос отклонен фильтром безопасности ({reason})."
            )
            entry = {
                "input": user_text,
                "output": block_msg,
                "tools_used": [],
                "resources_attached": list(self.resource_uris),
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
                "blocked": True,
            }
            self.audit_log.append(entry)
            return {
                "answer": block_msg,
                "tools_used": [],
                "blocked": True,
                "latency_ms": entry["latency_ms"],
            }

        response = await self.agent.ainvoke(
            {"messages": [{"role": "user", "content": cleaned}]}
        )
        latency_ms = (time.perf_counter() - t0) * 1000
        tools_used = get_tools_fn(response)
        raw_answer = response["messages"][-1].content
        final_answer = self.post_ainvoke(cleaned, raw_answer, tools_used, latency_ms)
        return {
            "answer": final_answer,
            "tools_used": tools_used,
            "blocked": False,
            "latency_ms": round(latency_ms, 1),
        }
