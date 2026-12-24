# LLM Engineering - Практические работы

Репозиторий с выполненными практическими заданиями по курсу **LLM Engineering**. Каждому практическому ноутбуку курса соответствует отдельный выполненный `.ipynb` с реальными результатами запусков.

## Содержание

### 1. [`llm_prac1_part1.ipynb`](llm_prac1_part1.ipynb)
**Блок «Работа с LLM, как частью агентной системы» (Prompt Engineering и Structured Output)**

Задания:
- влияние `system prompt`, длины контекста (до 12 000 токенов), `temperature` и `max_tokens`;
- управление форматом ответа и многошаговый диалог;
- JSON Schema (Pydantic), сравнение `strict=True` и `strict=False`, Structured Output vs JSON через промпт;
- `zero-shot` vs `few-shot` классификация и влияние длины контекста;
- каскадный fallback (`json_schema`, `json_object`, обычный `chat completion`), сравнение GigaChat-2, Gemini и Gemma;
- разделение ответственности между схемой, промптом и кодом.

### 2. [`llm_prac1_part2.ipynb`](llm_prac1_part2.ipynb)
**Блок «Оптимизация, мониторинг и трекинг качества работы агентов» (Langfuse)**

Задания:
- подключение Langfuse Cloud и трейсинг запросов (`user_id`, `session_id`, теги, latency, токены);
- версионирование промптов в Prompt Management (`v1`, `v2`, `v3`);
- A/B-тестирование двух промптов (30 запросов 50/50, оценки 1-5 и статистическая проверка);
- трейсинг экспериментов с `temperature`, `top_p`, `max_tokens` и системными инструкциями;
- evaluation pipeline на датасете в Langfuse с deterministic-метриками и LLM-as-a-Judge, разбор неудачного trace.

### 3. [`llm_prac2_part1_rag_db.ipynb`](llm_prac2_part1_rag_db.ipynb)
**Блок «Базы данных для RAG» - Часть 1: парсинг документов, векторные БД и провайдеры LLM**

Задания:
- собственный загрузчик PDF, DOCX и TXT (`pypdf`, `python-docx`), очистка текста, чанкинг с overlap и сравнение с `unstructured`;
- сравнение Qdrant (local) и ChromaDB (persistent) на коллекциях из 1 000 и 5 000 документов (индексация, latency, пересечение top-5, фильтрация метаданных, стресс-тесты);
- единый интерфейс `BaseLLMProvider` для GigaChat-2 и двух моделей OpenRouter, сравнение на 4 типах задач, длинном контексте и серии последовательных запросов.

### 4. [`llm_prac2_part2_advanced_rag.ipynb`](llm_prac2_part2_advanced_rag.ipynb)
**Блок «Базы данных для RAG» - Часть 2: Advanced RAG (Reranking и Hybrid Search)**

Задания:
- сравнение двух Cross-Encoder моделей (`mmarco-mMiniLMv2-L12-H384-v1` и `ms-marco-MiniLM-L-6-v2`) против baseline (`Hit@1` вырос с `0.875` до `1.000`);
- анализ изменения порядка документов и качества итоговых ответов `GigaChat-2`;
- сетка из 30 экспериментов гибридного поиска (Dense + BM25): 5 весовых комбинаций, 2 энкодера (`MiniLM-L12` и `multilingual-e5-small`), `k in {3, 5, 10}`.

### 5. [`llm_prac5_agent_middleware.ipynb`](llm_prac5_agent_middleware.ipynb)
**Практика №5: AI-агенты, инструменты, память и middleware**

Задания:
- сценарий корпоративного ассистента командировок (Travel & Expense Assistant) на LangChain 1.x и `GigaChat-2`;
- 4 инструмента (`@tool`) с docstring и динамической фильтрацией по этапу (`discovery` / `booking`) через `@wrap_model_call`;
- динамический промпт (`@dynamic_prompt`) и собственное состояние `CustomState(AgentState)` с 5 полями;
- персистентная память `SqliteSaver` и передача данных из памяти в аргументы инструментов;
- Human-in-the-Loop middleware (`interrupt()` + `Command(resume=...)`) с проверкой отклонения и одобрения в 7-шаговом диалоге.

### 6. [`llm_prac6_langgraph.ipynb`](llm_prac6_langgraph.ipynb)
**Практика №6: LangGraph, графы агентов и middleware**

Задания:
- инспекция вызываемых инструментов агента (`get_weather`, `web_search`) и проверка их работы на тестовых данных;
- защитный middleware от prompt injection, утечки системного промпта и опасных команд (`100%`, 6/6);
- 5 дополнительных middleware: логирование, нормализация запросов, ограничение вызовов, SHA-256 кеширование (ускорение с 1480 мс до 1.9 мс) и уведомления;
- расширение `StateGraph` двумя новыми нодами (`format_and_enrich` и терминальной `security_escalation_end`, ведущей в `END`), визуализация графа и проверка всех 4 веток.

### 7. Домашнее задание по теме «Model Context Protocol (MCP)» (отдельный репозиторий: [`agent_top_AI`](https://github.com/qwemiracle1337/agent_top_AI))
**Расширение MCP-сервера на FastMCP и проверка через агента**

Задания:
- расширение `mcp-server.py` на `FastMCP`: добавлен инструмент `convert_temperature` с валидацией единиц (`C`/`F`/`K`) и абсолютного нуля, улучшена обработка ошибок `get_weather` и `add`, добавлены стили в `explain_topic` и промпт `travel_guide_prompt`;
- подключение нового ресурса `info-excursion://Kazan-trips` (`src/data/kazan_trips.md`) и расширение `Paris-trips`;
- эксперименты с промптами, ресурсами, инструментами и двумя транспортами (`stdio` vs `streamable-http`: `1371.8 мс` vs `37.7 мс`);
- доработка агента `main.py` (`GigaChat-2`) с `AgentMiddlewareRunner` (`pre_ainvoke` / `post_ainvoke`), таблицей экспериментов и логом диалога в README форка.

### 8. [`llm_prac7_part1_agent_guards.ipynb`](llm_prac7_part1_agent_guards.ipynb)
**Практика №7 (Часть 1): Тестирование и защита LLM-агентов (PII Detection и LLM Guard)**

Задания:
- кастомная функция детекции и маскирования PII (ФИО, email, телефоны, карты с проверкой Луна, паспорт РФ, СНИЛС) в `CustomPIIMiddleware` (`before_model` и `after_model`);
- оценка на размеченных примерах с разбором TP, пропусков (FN) и ложных срабатываний (FP);
- `LLMGuardMiddleware` с 5 входными сканерами (`InvisibleText`, `Secrets`, `PromptInjection`, `Toxicity`, `Anonymize`) и 3 выходными (`OutToxicity`, `Sensitive`, `OutRegex`), замеры задержек и влияние на ответы `GigaChat-2`.

### 9. [`llm_prac7_part2_giskard.ipynb`](llm_prac7_part2_giskard.ipynb)
**Практика №7 (Часть 2): Оценка и тестирование безопасности RAG с Giskard**

Задания:
- создание базы знаний CloudPulse AI, тестового `giskard.Dataset` и базовая оценка `GigaChat-2` (`Fact Recall = 100%`);
- встроенный `giskard.scan()` через кастомный `GigaChatGiskardClient` (обнаружены 3 реальные уязвимости на базовом промпте);
- 3 кастомных теста (`@giskard.test` + `giskard.Suite`) и сравнение двух системных промптов (рост `Security` с `0.50` до `1.00`);
- сравнение `GigaChat-2` (1 issue), `GigaChat-3-Pro` (0 issues) и `OpenRouter Nemotron-30B`;
- тест робастности к переформулировкам, упрощению, усложнению и опечаткам.

### 10. [`llm_prac7_part3_gepa.ipynb`](llm_prac7_part3_gepa.ipynb)
**Практика №7 (Часть 3): Оптимизация промптов с DSPy и GEPA**

Задания:
- смена провайдера с OpenRouter на `GigaChat-3-Lightning` через нативный `GigaChatDSPyEngine` (`dspy.BaseLM`), запуск GEPA на задачах `openai/gsm8k` и проверка стабильности по `seed`;
- сравнение стратегий `light`, `medium` и `heavy` по качеству, времени обучения, числу вызовов и расходу токенов;
- структурный анализ промптов разных стратегий и моделей (`GigaChat-3-Lightning`, `GigaChat-2 + GigaChat-3-Pro`, `OpenRouter Nemotron`);
- проверка обобщающей способности на 12 отложенных задачах `openai/gsm8k/test` (рост с `25.0%` до `58.3%`, анализ переобучения).

---

## Запуск локально

Установите зависимости из [`requirements.txt`](requirements.txt):

```bash
pip install -r requirements.txt
```

Ключи API в репозиторий не коммитятся и подгружаются из файла `.env`:

```env
GIGACHAT_CREDENTIALS=...
OPENROUTER_API_KEY=...
GEMINI_API_KEY=...
LANGFUSE_SECRET_KEY=...
LANGFUSE_PUBLIC_KEY=...
LANGFUSE_HOST=https://cloud.langfuse.com
```
