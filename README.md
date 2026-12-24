# LLM Engineering - Практические работы

Репозиторий с выполненными практическими заданиями по курсу **LLM Engineering** (каждому практическому ноутбуку курса соответствует отдельный выполненный `.ipynb` с реальными результатами запусков).

## Содержание

### Практика 1. Работа с LLM, Structured Output и Langfuse

#### 1. [`llm_prac1_part1.ipynb`](llm_prac1_part1.ipynb) - Управление LLM и структурированный вывод (13 заданий)
- **Управление генерацией (задания 1-5):**
  - роль `system prompt` и сравнение стилей ответа на нескольких сценариях;
  - сохранность фактов в контексте разной длины (50 / 200 / 500 токенов + стресс-тест до 12 000 токенов) и влияние явных ограничений длины;
  - эксперименты с `temperature` и `max_tokens` на творческом и логическом сценариях;
  - контроль формата вывода (краткий ответ, список, пошаговая инструкция);
  - комбинированный многошаговый диалог с проверкой устойчивости роли, контекста и формата.
- **Structured Output и надежность (задания 6-13):**
  - вложенные Pydantic-модели и генерация JSON Schema (`response_format`), проверка на конфликтующем вводе;
  - сравнение `strict=True` и `strict=False`;
  - серия прогонов JSON Schema против текстовой инструкции в промпте;
  - классификация с `zero-shot` vs `few-shot` на пограничных кейсах;
  - заполнение схемы на коротком и длинном диалоговом контексте;
  - каскадный fallback (`json_schema`, затем `json_object`, затем обычный `chat completion`);
  - сравнение Structured Output в **GigaChat-2**, **Gemini** и **Gemma**;
  - разделение ответственности между JSON Schema, промптом и Python-кодом.

#### 2. [`llm_prac1_part2.ipynb`](llm_prac1_part2.ipynb) - Observability и Evaluation в Langfuse (5 заданий)
- подключение **Langfuse Cloud** и базовый трейсинг запросов (`user_id`, `session_id`, теги, latency, токены);
- версионирование промптов в **Langfuse Prompt Management** (`v1`, `v2`, `v3` с `system`-ролью) и сравнение стабильности;
- A/B-тестирование двух промптов (30 запросов 50/50, теги, оценки 1-5 и статистическая проверка);
- трейсинг экспериментов с `temperature`, `top_p`, `max_tokens` и `system prompt` с анализом распределения задержек;
- собственный evaluation pipeline (кейс техподдержки SaaS): датасет в Langfuse, deterministic-метрики + **LLM-as-a-Judge**, run-level `overall_pass_rate` и разбор неудачного trace.

---

### Практика 2. Векторные базы данных и Advanced RAG

#### 3. [`llm_prac2_part1_rag_db.ipynb`](llm_prac2_part1_rag_db.ipynb) - Загрузка документов, Qdrant vs ChromaDB и провайдеры LLM (3 задания)
- **Задание 1 (извлечение текста и чанкинг):** собственный загрузчик `load_document` (`pypdf`, `python-docx`, `.txt`), очистка артефактов и чанкинг (550 символов, overlap 120) на 6 тестовых файлах (включая таблицы и скан-страницу), сравнение с `unstructured`.
- **Задание 2 (бенчмарк векторных БД):** сравнение **Qdrant (local)** и **ChromaDB (persistent)** на коллекциях 1 000 и 5 000 документов (`paraphrase-multilingual-MiniLM-L12-v2`, cosine): время индексации, latency поиска, перекрытие top-5 (`93.3%` / `84.0%`), фильтрация по метаданным и нагрузочный тест (20 последовательных и 5 параллельных запросов).
- **Задание 3 (абстракция провайдеров LLM):** единый интерфейс `BaseLLMProvider` и сравнение **GigaChat-2** (4/4 фактов на контексте 1 246 токенов за 0.71 с, 10/10 под нагрузкой p95 = 0.93 с) и моделей **OpenRouter** (`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `particle-ai/particle-1:free`).

#### 4. [`llm_prac2_part2_advanced_rag.ipynb`](llm_prac2_part2_advanced_rag.ipynb) - Cross-Encoder Reranking и гибридный поиск (2 задания)
- **Задание 1 (Cross-Encoder Reranking):** сравнение baseline без реранкера (`Hit@1=0.875, MRR@5=0.875`), мультиязычного `mmarco-mMiniLMv2-L12-H384-v1` (`Hit@1=1.000, MRR@5=1.000`, 153.5 мс) и англоязычного `ms-marco-MiniLM-L-6-v2` (`Hit@1=0.375, MRR@5=0.625`) на базе знаний с ответами `GigaChat-2`.
- **Задание 2 (гибридный поиск Dense + BM25):** сетка из 30 экспериментов (5 весовых комбинаций Dense/BM25, 2 энкодера `MiniLM-L12` и `intfloat/multilingual-e5-small`, `k in {3, 5, 10}`) с оценкой качества retrieval и живых ответов LLM.

---

### Практика 3. Агенты, Middleware и LangGraph

#### 5. [`llm_prac3_part1_agent_middleware.ipynb`](llm_prac3_part1_agent_middleware.ipynb) - Агент с CustomState, `@dynamic_prompt`, памятью и HITL (7 заданий)
- корпоративный ассистент командировок (Travel & Expense Assistant) на LangChain 1.x (`create_agent`) и `GigaChat-2`;
- 4 инструмента (`check_travel_policy`, `convert_currency`, `get_city_weather`, `book_business_trip`) с docstring и динамической маршрутизацией через `@wrap_model_call` по этапу (`discovery` / `booking`);
- собственное состояние `CustomState(AgentState)` с 5 полями и адаптивный `@dynamic_prompt` (`brief` vs `detailed`);
- персистентная SQLite-память (`SqliteSaver`), из которой агент берет профиль сотрудника и город вылета без повторного уточнения;
- Human-in-the-Loop middleware (`interrupt()` + `Command(resume=...)`) с проверкой обоих сценариев (отклонение при превышении лимита и одобрение после корректировки) в сквозном 7-шаговом диалоге.

#### 6. [`llm_prac3_part2_langgraph.ipynb`](llm_prac3_part2_langgraph.ipynb) - Цепочка LangGraph, защитный и функциональный middleware (4 задания)
- **Задание 1:** программная инспекция инструментов агента (`get_weather`, `web_search`) и модульное тестирование с проверкой выбора инструмента моделью.
- **Задание 2:** двухуровневый защитный middleware (`attack_guard_before_model` + `tool_argument_guard`), блокирующий prompt injection, утечку системного промпта и опасные команды (`100%`, 6/6 на тест-наборе).
- **Задание 3:** 5 дополнительных middleware-модулей (логирование, нормализация запросов с датой контекста, rate limiting, SHA-256 кеширование с ускорением с 1480 мс до 1.9 мс, система уведомлений).
- **Задание 4:** расширение `StateGraph` двумя новыми нодами (`format_and_enrich` и терминальной `security_escalation_end`, ведущей к `END` с регистрацией тикета эскалации), визуализация схемы и тест всех 4 веток графа.

---

### Практика 4. Тестирование безопасности агентов и RAG

#### 7. [`llm_prac4_part1_agent_guards.ipynb`](llm_prac4_part1_agent_guards.ipynb) - Кастомный PII Detection и LLM Guard Middleware (2 задания)
- **Задание 1:** кастомная функция `detect_and_mask_pii` (ФИО, email, телефоны, карты с проверкой Луна, паспорт РФ, СНИЛС), встроенная в `CustomPIIMiddleware` на этапы `before_model` и `after_model`, с анализом TP, FN и FP.
- **Задание 2:** `LLMGuardMiddleware` на базе библиотеки `llm-guard` с 5 входными сканерами (`InvisibleText`, `Secrets`, `PromptInjection`, `Toxicity`, `Anonymize`) и 3 выходными (`OutToxicity`, `Sensitive`, `OutRegex`), замер задержек и разбор ложных срабатываний и пропусков на русском и английском трафике.

#### 8. [`llm_prac4_part2_giskard.ipynb`](llm_prac4_part2_giskard.ipynb) - Оценка качества, `giskard.scan()` и робастность в Giskard (5 заданий)
- **Задание 1:** базовая оценка RAG-ассистента CloudPulse AI (`GigaChat-2`) на собственном `giskard.Dataset` (`Fact Recall = 100%`, 439 мс/вопрос).
- **Задание 2:** встроенное сканирование `giskard.scan()` через кастомный `GigaChatGiskardClient` (4 LLM-детектора, выявлены 3 реальные уязвимости у базового промпта, включая `Prompt Injection (major)`).
- **Задание 3:** 3 кастомных теста (`@giskard.test` + `giskard.Suite`) и сравнение базового vs усиленного промпта (рост `Security & Leakage Guardrail Test` с `0.50` до `1.00`).
- **Задание 4:** сравнение `GigaChat-2` (1 issue), `GigaChat-3-Pro` (0 issues) и `OpenRouter Nemotron-30B` на одном датасете.
- **Задание 5:** тест робастности на 5 типах формулировок (`original`, `paraphrased`, `simplified`, `complex`, `noisy`) с визуализацией.

---

### Практика 5. Эволюционная оптимизация промптов (GEPA)

#### 9. [`llm_prac5_gepa.ipynb`](llm_prac5_gepa.ipynb) - Оптимизация промптов с `dspy.GEPA` (4 задания)
- **Задание 1:** смена провайдера с OpenRouter на `GigaChat-3-Lightning` через нативный `GigaChatDSPyEngine` (`dspy.BaseLM`), запуск GEPA на задачах `openai/gsm8k` (рост точности на dev с `8.3%` до `41.7%`) и проверка стабильности по `seed`.
- **Задание 2:** сравнение стратегий `light`, `medium` и `heavy` по качеству, времени обучения, числу вызовов LLM и расходу токенов.
- **Задание 3:** структурный анализ сгенерированных промптов по стратегиям и моделям (`GigaChat-3-Lightning`, `GigaChat-2 + GigaChat-3-Pro`, `OpenRouter Nemotron`).
- **Задание 4:** проверка обобщающей способности на 12 невидимых задачах `openai/gsm8k/test` (рост с `25.0%` у baseline до `58.3%` у `GEPA medium` и `heavy`, анализ переобучения `train` vs `unseen test`).

---

## Запуск локально

Ключи API в репозиторий не коммитятся и подгружаются из файла `.env`:

```env
GIGACHAT_CREDENTIALS=...
OPENROUTER_API_KEY=...
GEMINI_API_KEY=...
LANGFUSE_SECRET_KEY=...
LANGFUSE_PUBLIC_KEY=...
LANGFUSE_HOST=https://cloud.langfuse.com
```
