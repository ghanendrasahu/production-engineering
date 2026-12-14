---
topic: 2
title: Caching
category: A
skill: production-engineering
status: stable
---

# 002 — Caching (Cache)

## 1. Nome do tópico e metadados

- **Number:** 2 of 111
- **Title:** Caching
- **Category:** A — Backend Architecture and API Engineering
- **Skill:** `production-engineering` ([SKILL.md](../../../../.agents/skills/production-engineering/SKILL.md))
- **Deep reference:** [backend-architecture.md](../../../../.agents/skills/production-engineering/references/architecture.md)
- **Topic file:** `.agents/skills/production-engineering/topics/002-caching.md`

## 2. O que é

Guardar o resultado de trabalho caro perto dos consumidores para que requisições repetidas sejam servidas de forma barata e rápida, com frescor e política de eviction definidos.

## 3. Por que existe

Ler da origem toda vez é lento e caro demais em escala.

## 4. O problema de engenharia que resolve

Toda leitura que bate no banco ou em um LLM repaga custo e latência completos; dados quentes provocam contenção de lock e CPU; quedas da origem viram quedas para o usuário se não houver fallback em cache.

## 5. Como funciona internamente

Cache-aside (checa o cache → miss → busca na origem → grava com TTL), read-through (o cache busca no miss), write-through (grava cache e origem de forma síncrona), write-back (grava o cache agora, a origem em async — mais rápido, menos durável). Eviction: LRU/LFU, expiração por TTL, invalidação explícita. `stale-while-revalidate` serve o valor velho enquanto revalida em async; locks single-flight evitam cache stampedes (thundering herd) quando uma chave quente expira.

## 6. Arquitetura e princípios de design

Cache do browser → CDN → cache do reverse proxy (Nginx `proxy_cache`) → cache da aplicação (no processo, por exemplo lru_cache) → Redis/Memcached compartilhado → buffer pool do banco → réplicas de leitura. Posicionar mais acima serve mais tráfego com menos custo de origem.

**Princípios de design desta categoria:** ausência de estado por padrão; todo controle é aplicado em uma fronteira (edge/gateway/serviço); configuração em vez de código; recursos limitados em toda parte.

## 7. Quando usar

Carga com muita leitura sobre dados estáveis, computação cara (chamadas de LLM, relatórios, joins), quando a popularidade por chave é conhecida.

## 8. Quando NÃO usar

Dados que exigem consistência forte (saldos, contagens de inventário) sem invalidação; frequência de escrita maior que a de leitura; dataset minúsculo.

**Alternativas:** réplicas de leitura (`#29 Read Replicas`), desnormalização, materialização de views.

## 9. Estratégias de implementação

Redis como cache de aplicação compartilhado; design de chave `service:entity:id:v3` com versão na chave para "invalidação" barata; jitter de TTL (base ± aleatório) para evitar expiração sincronizada; single-flight via `SET NX PX` ou `cachelock`; cache negativo para 404s com TTL curto.

```python
import json, time, hashlib, redis
r = redis.Redis(decode_responses=True)

def get_user(uid: int):
    key = f"user:{uid}:v2"
    hit = r.get(key)
    if hit:
        return json.loads(hit)
    lock = r.set(f"lock:{key}", "1", nx=True, px=2000)
    row = db_fetch(uid)               # origin
    if row is None:
        r.setex(key, 30, "null")      # negative cache
        return None
    r.setex(key, 300 + int(time.time() * 1000) % 60, json.dumps(row))
    if lock:
        r.delete(f"lock:{key}")
    return row
```

## 10. Implementação de nível de produção

**Cenário:** catálogo de produtos: 40k QPS de leitura, 50 QPS de escrita. Cache-aside no Redis, TTL de 5 min + jitter, 97% de hit ratio; a carga no Postgres de origem cai de 40k para ~1.2k QPS. Cache de respostas de LLM sobre SHA-256 do prompt normalizado + modelo + temperature economizou 34% do gasto de tokens em um bot de suporte.

**Para chegar ao nível de produção, combine a implementação da seção 9 com estes itens inegociáveis:**

- Ligue os sinais da seção 19 em dashboards e alertas *antes* do rollout — um controle não medido é decorativo.
- Incorpore o controle ao pipeline, não ao runbook: IaC/CI o aplica em todo deploy; humanos não devem ser a camada de aplicação (`#6 CI/CD`, `#104 Infrastructure as Code`).
- Faça teste de carga e de falha com 2x o tráfego esperado, em staging com volume de dados parecido com produção, antes de declarar concluído (`#26 Query Optimization`, `#91 Latency`).
- Faça o rollout atrás de canary ou flag, com rollback automático no burn do SLO (`#53 Canary Releases`, `#51 Feature Flags`), e documente o caminho de rollback no runbook.
- Verifique explicitamente o caminho de dados dependente: migrations, secrets, certificados e políticas IAM entram na mesma mudança.

## 11. Exemplos de código (inline na seção 9)

Este conceito não tem superfície Python autônoma — seus artefatos são configuração, templates ou etapas de pipeline. Todo material executável está inline na **seção 9 (Estratégias de implementação)** e na **seção 12 (Integração com FastAPI)**, quando aplicável. Não force um exemplo de brinquedo aqui.

## 12. Integração com FastAPI quando relevante

Middleware de cache no nível de resposta que faz hash do path+query e define `Cache-Control: public, max-age=60, stale-while-revalidate=300`, retornando `304 Not Modified` em `If-None-Match` com um ETag armazenado.

## 13. Considerações de sistemas distribuídos

Entre instâncias, este conceito só funciona se o estado do qual depende (limites, locks, caches) for externalizado — Redis, banco ou o edge — nunca apenas na memória do processo.

## 14. Exemplos de aplicação em IA/ML/LLM quando relevante

Cache por correspondência exata sobre hash(model, prompt normalizado, params) e cache semântico (similaridade de embedding ~0.95) cortam 20-40% das chamadas em cargas repetitivas. Escopo de tenant em todas as chaves.

## 15. Considerações de segurança

Escopo de tenant nas chaves de cache; nunca cache secrets ou PII; TTLs curtos.

## 16. Considerações de desempenho

O caminho gateway/LB adiciona ~1-3 ms; caches economizam 10-100x o trabalho da origem; contadores no Redis adicionam um RTT — mantenha-os pequenos no caminho quente.

## 17. Erros comuns

Cachear sem estratégia de invalidação; cachear tudo "por via das dúvidas"; TTLs infinitos sem política de eviction; cachear respostas de erro; usar o cache como fonte da verdade; cache-aside em caminhos de muita escrita onde o custo do miss excede o valor.

## 18. Anti-patterns

Os anti-patterns de campo deste tópico são os mesmos listados na seção 17 — eles se agrupam em quatro formas recorrentes. Revise código e incidentes contra estes **red flags**:

- Um recurso ilimitado (fila, pool, loop de retry, cache, resposta) em algum ponto do caminho — produção favorece formas limitadas em toda parte (`#44 Backpressure`, `#1 Rate Limiting`).
- Um controle de correção sem sua verificação: retries sem idempotência, locks sem TTL/fencing, caches sem plano de invalidação, migrations sem rollback.
- Degradação silenciosa: erros engolidos, caminhos de fallback sem monitoração, `success: true` em falha parcial.
- Um domínio de falha compartilhado introduzido por conveniência — dependência dura, vazamento entre tenants, uma configuração para todos os níveis de criticidade.

Se você encontrar um destes em revisão, pare e corrija antes do merge — ele vai acionar alguém depois.

## 19. Monitoração e observabilidade

**Sinais a emitir:** `cache_hit_ratio`, `cache_misses_total`, `cache_evictions_total`

**Também observe:** RED no nível de serviço (rate/errors/duration), as árvores de dependência acima e abaixo deste controle, e custo (`#88 Cost Optimization`). Correlacione logs, métricas e traces por um `trace_id` compartilhado (`#60 Distributed Tracing`, `#66 Observability`).

## 20. Estratégias de teste

pytest com fakeredis: o caminho de miss chama a origem uma vez e a segunda chamada é hit; jitter de TTL verificado; teste de invalidação após escrita; teste de stampede com uma chave expirando sob 20 requisições asyncio concorrentes e asserção de que a origem foi chamada uma vez.

## 21. Considerações de deployment

Faça o rollout atrás de canary ou flag; observe 5xx + p99; rollback = flip do seletor de tráfego (gateway), não um rebuild.

## 22. Checklist de prontidão para produção

- [ ] Cache-aside + TTL explícito como padrão
- [ ] Versionar chaves para invalidação no deploy
- [ ] Invalidação por tag para listas/agregados
- [ ] Aplicar jitter nos TTLs
- [ ] Monitorar hit ratio e contagem de eviction
- [ ] Definir `maxmemory` e `maxmemory-policy allkeys-lru`
- [ ] Cachear resultados negativos brevemente
- [ ] Observabilidade ligada (métricas acima), dashboards vinculados, runbook de alerta escrito
- [ ] Rollback ou kill-switch verificado < 5 minutos

## 23. Guia de troubleshooting

- **Sintoma:** uma chave quente expira e 5k requisições concorrentes batem na origem (stampede) — mitigue com lock single-flight ou revalidação antecipada; dados velhos servidos após uma escrita — mitigue com write-through ou invalidação por tag; envenenamento de cache por chaves de entrada não validadas; crescimento ilimitado de memória (sem política de maxmemory) expulsando chaves úteis por LRU; dados por usuário sob uma chave compartilhada vazando entre usuários.
  **Verifique:** os modos de falha da seção 5 e os anti-patterns da seção 18; confirme a configuração contra as seções 9/10.
  **Corrija:** aplique a boa prática correspondente na seção 18 e revalide com a seção 20 (testes) e a seção 19 (métricas).

## 24. Leitura adicional e referências autoritativas

- https://learn.microsoft.com/azure/architecture/patterns/cache-aside
- https://redis.io/docs/latest/

**Tópicos relacionados nesta biblioteca:** `#2 Caching` combina com `#50 Cache Invalidation`, `#49 Edge Caching`, `#48 CDN`, `#38 Distributed Locks` (single-flight), `#28 Connection Pooling`, `#44 Backpressure`.
