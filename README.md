# LLM Engineering — Практические работы

Репозиторий с выполненными практическими заданиями по курсу **LLM Engineering** (пополняется по мере прохождения курса).

## Содержание

### Практика 1. Работа с LLM, Structured Output и Langfuse

#### 1. [`llm_prac1_part1.ipynb`](llm_prac1_part1.ipynb) — Управление LLM и структурированный вывод (13 заданий)
- **Управление генерацией (задания 1–5):**
  - роль `system prompt` и сравнение стилей ответа на нескольких сценариях;
  - сохранность фактов в контексте разной длины (50 / 200 / 500 токенов + стресс-тест до 12 000 токенов) и влияние явных ограничений длины;
  - эксперименты с `temperature` и `max_tokens` на творческом и логическом сценариях;
  - контроль формата вывода (краткий ответ, список, пошаговая инструкция);
  - комбинированный многошаговый диалог с проверкой устойчивости роли, контекста и формата.
- **Structured Output и надёжность (задания 6–13):**
  - вложенные Pydantic-модели и генерация JSON Schema (`response_format`), проверка на конфликтующем вводе;
  - сравнение `strict=True` и `strict=False`;
  - серия прогонов JSON Schema против текстовой инструкции в промпте;
  - классификация с `zero-shot` vs `few-shot` на пограничных кейсах;
  - заполнение схемы на коротком и длинном диалоговом контексте;
  - каскадный fallback (`json_schema` → `json_object` → обычный `chat completion`);
  - сравнение Structured Output в **GigaChat-2**, **Gemini** и **Gemma**;
  - разделение ответственности между JSON Schema, промптом и Python-кодом.

#### 2. [`llm_prac1_part2.ipynb`](llm_prac1_part2.ipynb) — Observability и Evaluation в Langfuse (5 заданий)
- подключение **Langfuse Cloud** и базовый трейсинг запросов (`user_id`, `session_id`, теги, latency, токены);
- версионирование промптов в **Langfuse Prompt Management** (`v1`, `v2`, `v3` с `system`-ролью) и сравнение стабильности;
- A/B-тестирование двух промптов (30 запросов 50/50, теги, оценки 1–5 и статистическая проверка);
- трейсинг экспериментов с `temperature`, `top_p`, `max_tokens` и `system prompt` с анализом распределения задержек;
- собственный evaluation pipeline (кейс техподдержки SaaS): датасет в Langfuse, deterministic-метрики + **LLM-as-a-Judge**, run-level `overall_pass_rate` и разбор неудачного trace.

---

## Запуск локально

Ключи API в репозиторий не коммитятся и подгружаются из файла `.env`:

```env
GEMINI_API_KEY=...
GIGACHAT_CREDENTIALS=...
LANGFUSE_SECRET_KEY=...
LANGFUSE_PUBLIC_KEY=...
LANGFUSE_HOST=https://cloud.langfuse.com
```
