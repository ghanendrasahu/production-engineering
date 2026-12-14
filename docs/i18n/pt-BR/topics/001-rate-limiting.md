---
topic: 1
title: Rate Limiting
category: A
skill: production-engineering
status: stable
---

# 001 — Rate Limiting (Limitação de taxa)

## 1. Nome do tópico e metadados

- **Number:** 1 of 111
- **Title:** Rate Limiting
- **Category:** A — Backend Architecture and API Engineering
- **Skill:** `production-engineering` ([SKILL.md](../../../../.agents/skills/production-engineering/SKILL.md))
- **Deep reference:** [backend-architecture.md](../../../../.agents/skills/production-engineering/references/architecture.md)
- **Topic file:** `.agents/skills/production-engineering/topics/001-rate-limiting.md`

## 2. O que é

Um controle que limita quantas requisições um cliente ou operação pode fazer por janela de tempo, rejeitando ou atrasando o tráfego excedente.

## 3. Por que existe

Um único cliente com mau comportamento não pode degradar o serviço para todos os outros.

## 4. O problema de engenharia que resolve

Um cliente com bug, um tenant ruidoso ou um bot pode esgotar conexões de banco e CPU, degradando o serviço para todos e inflando o custo. Endpoints de LLM pioram isso: cada requisição abandonada ainda pode gerar cobrança de tokens.

## 5. Como funciona internamente

Token bucket (reabastecimento a uma taxa constante, com burst até o tamanho do bucket) e sliding-window log/counter (contagem de requisições na janela recente) são os dois modelos dominantes. O leaky bucket suaviza a saída para uma taxa constante. As implementações guardam contadores no Redis com `INCR`+`EXPIRE` atômicos ou um script Lua que faz check-and-decrement de forma atômica; buckets em memória local funcionam por instância, mas subcontam globalmente e derivam ao escalar horizontalmente.

## 6. Arquitetura e princípios de design

Aplicado em três camadas — edge (CDN/WAF), gateway (cotas por tenant, API keys) e middleware de serviço (limites por usuário/por rota). A posição importa: o edge rejeita barato antes de consumir capacidade da origem.

**Princípios de design desta categoria:** ausência de estado por padrão; todo controle é aplicado em uma fronteira (edge/gateway/serviço); configuração em vez de código; recursos limitados em toda parte.

## 7. Quando usar

API pública, endpoints caros, SaaS multi-tenant, controle de custo de LLM/tokens, resposta a abuso.

## 8. Quando NÃO usar

Jobs internos de processo único com concorrência limitada (use backpressure); como única proteção contra DDoS (use edge/CDN).

**Alternativas:** suavização baseada em fila, folga de autoscaling, `#44 Backpressure` dentro do serviço.

## 9. Estratégias de implementação

Token bucket em Lua no Redis; headers de resposta `X-RateLimit-Limit/Remaining/Reset` (de-facto; o draft da IETF padroniza `RateLimit`/`RateLimit-Policy`) e `Retry-After: 37`; retorne HTTP 429 com corpo problem+json. No FastAPI, slowapi (limits) ou uma dependency customizada funcionam; no Nginx, `limit_req_zone`.

```
redis-cli SCRIPT LOAD ... ; EVALSHA <sha> 1 ratelimit:user:42 100 1
```

```python
import time, redis
r = redis.Redis(decode_responses=True)
LUA = """local t=redis.call('HMGET',KEYS[1],'ts','tokens'); local now=tonumber(ARGV[3]); local win=tonumber(ARGV[1]); local rate=tonumber(ARGV[2]); local ts=tonumber(t[1]) or now; local tok=tonumber(t[2]) or rate; local refill=(now-ts)*rate/win; tok=math.min(rate,tok+refill); if tok>=1 then tok=tok-1; redis.call('HMSET',KEYS[1],'ts',now,'tokens',tok); redis.call('EXPIRE',KEYS[1],win*2); return {1,math.floor(tok)} else return {0,math.floor((1-tok)*win/rate)} end"""
allowed, info = r.eval(LUA, 1, "rl:u:42", 60, 60, int(time.time()))
```

## 10. Implementação de nível de produção

**Cenário:** API de 30k QPS com um endpoint público de busca: o WAF no edge limita 500 req/s por IP, o gateway limita 10k/dia por faixa de API key, e um limite por usuário de 60 req/min em `/v1/generate` apoiado no Redis. Clientes zumbis retentando não passam pelo gateway, porque 429 não é retentado às cegas por clientes bem comportados.

**Para chegar ao nível de produção, combine a implementação da seção 9 com estes itens inegociáveis:**

- Ligue os sinais da seção 19 em dashboards e alertas *antes* do rollout — um controle não medido é decorativo.
- Incorpore o controle ao pipeline, não ao runbook: IaC/CI o aplica em todo deploy; humanos não devem ser a camada de aplicação (`#6 CI/CD`, `#104 Infrastructure as Code`).
- Faça teste de carga e de falha com 2x o tráfego esperado, em staging com volume de dados parecido com produção, antes de declarar concluído (`#26 Query Optimization`, `#91 Latency`).
- Faça o rollout atrás de canary ou flag, com rollback automático no burn do SLO (`#53 Canary Releases`, `#51 Feature Flags`), e documente o caminho de rollback no runbook.
- Verifique explicitamente o caminho de dados dependente: migrations, secrets, certificados e políticas IAM entram na mesma mudança.

## 11. Exemplos de código (inline na seção 9)

Este conceito não tem superfície Python autônoma — seus artefatos são configuração, templates ou etapas de pipeline. Todo material executável está inline na **seção 9 (Estratégias de implementação)** e na **seção 12 (Integração com FastAPI)**, quando aplicável. Não force um exemplo de brinquedo aqui.

## 12. Integração com FastAPI quando relevante

```python
from fastapi import FastAPI, Depends, HTTPException, Request

async def rate_limit(request: Request):
    ok, retry_after = check_bucket(request.client.host)
    if not ok:
        raise HTTPException(429, detail="rate limit exceeded", headers={"Retry-After": str(retry_after)})

@app.get("/api/search", dependencies=[Depends(rate_limit)])
async def search(q: str): ...
```

## 13. Considerações de sistemas distribuídos

Entre instâncias, este conceito só funciona se o estado do qual depende (limites, locks, caches) for externalizado — Redis, banco ou o edge — nunca apenas na memória do processo.

## 14. Exemplos de aplicação em IA/ML/LLM quando relevante

Endpoints de LLM custam por chamada em tokens — limite por tenant E por tokens (prompt+max_tokens), não uma requisição por unidade. Derrame com 429 + Retry-After antes de as filas de GPU crescerem.

## 15. Considerações de segurança

Chaveie os contadores por tenant/usuário, não só por IP — evite vazar impressões digitais de comportamento.

## 16. Considerações de desempenho

O caminho gateway/LB adiciona ~1-3 ms; caches economizam 10-100x o trabalho da origem; contadores no Redis adicionam um RTT — mantenha-os pequenos no caminho quente.

## 17. Erros comuns

Contadores de janela fixa (bursts de fronteira nas bordas da janela); contadores no processo em deployment com múltiplas réplicas; limitar a taxa depois que o trabalho caro já rodou; um único limite global para tudo; nenhum corpo no 429; enfileirar silenciosamente em vez de rejeitar.

## 18. Anti-patterns

Os anti-patterns de campo deste tópico são os mesmos listados na seção 17 — eles se agrupam em quatro formas recorrentes. Revise código e incidentes contra estes **red flags**:

- Um recurso ilimitado (fila, pool, loop de retry, cache, resposta) em algum ponto do caminho — produção favorece formas limitadas em toda parte (`#44 Backpressure`, `#1 Rate Limiting`).
- Um controle de correção sem sua verificação: retries sem idempotência, locks sem TTL/fencing, caches sem plano de invalidação, migrations sem rollback.
- Degradação silenciosa: erros engolidos, caminhos de fallback sem monitoração, `success: true` em falha parcial.
- Um domínio de falha compartilhado introduzido por conveniência — dependência dura, vazamento entre tenants, uma configuração para todos os níveis de criticidade.

Se você encontrar um destes em revisão, pare e corrija antes do merge — ele vai acionar alguém depois.

## 19. Monitoração e observabilidade

**Sinais a emitir:** `rate_limit_rejections_total{route,tenant}`; razão de 429; latência de operações no Redis

**Também observe:** RED no nível de serviço (rate/errors/duration), as árvores de dependência acima e abaixo deste controle, e custo (`#88 Cost Optimization`). Correlacione logs, métricas e traces por um `trace_id` compartilhado (`#60 Distributed Tracing`, `#66 Observability`).

## 20. Estratégias de teste

pytest com fakeredis verificando que a requisição N+1 é rejeitada; teste concorrente com 50 threads martelando uma chave; verificar o valor do header `Retry-After`; teste de carga para confirmar que o gateway derrama em vez de a origem cair.

## 21. Considerações de deployment

Faça o rollout atrás de canary ou flag; observe 5xx + p99; rollback = flip do seletor de tráfego (gateway), não um rebuild.

## 22. Checklist de prontidão para produção

- [ ] Retornar `Retry-After` e 429 claros
- [ ] Limites separados por classe de rota (leitura vs escrita)
- [ ] Limitar a taxa na camada mais cedo possível
- [ ] Usar Redis Lua para atomicidade
- [ ] Tornar os limites configuráveis via env
- [ ] Expor o estado do limite em headers
- [ ] Isentar health checks
- [ ] Observabilidade ligada (métricas acima), dashboards vinculados, runbook de alerta escrito
- [ ] Rollback ou kill-switch verificado < 5 minutos

## 23. Guia de troubleshooting

- **Sintoma:** deriva de contador sob clock skew entre múltiplas instâncias do Redis → usuários burlam os limites; chave global compartilhada sem TTL vaza memória; limitar só por IP → redes corporativas atrás de NAT bloqueadas; limitar escritas mas não leituras → o banco ainda morre em tempestades de leitura; retornar 200 com corpo vazio em vez de 429 confunde clientes.
  **Verifique:** os modos de falha da seção 5 e os anti-patterns da seção 18; confirme a configuração contra as seções 9/10.
  **Corrija:** aplique a boa prática correspondente na seção 18 e revalide com a seção 20 (testes) e a seção 19 (métricas).

## 24. Leitura adicional e referências autoritativas

- https://learn.microsoft.com/azure/architecture/patterns/throttling
- https://nginx.org/en/docs/http/ngx_http_limit_req_module.html

**Tópicos relacionados nesta biblioteca:** `#3 Load Balancing`, `#4 Reverse Proxies`, `#5 API Gateways`, `#11 Timeouts`, `#44 Backpressure`, `#75 DDoS Protection`, `#90 Serverless Limits` (cotas de LLM).
