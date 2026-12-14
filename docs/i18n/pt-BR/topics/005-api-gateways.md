---
topic: 5
title: API Gateways
category: A
skill: production-engineering
status: stable
---

# 005 — API Gateways (Gateways de API)

## 1. Nome do tópico e metadados

- **Number:** 5 of 111
- **Title:** API Gateways
- **Category:** A — Backend Architecture and API Engineering
- **Skill:** `production-engineering` ([SKILL.md](../../../../.agents/skills/production-engineering/SKILL.md))
- **Deep reference:** [backend-architecture.md](../../../../.agents/skills/production-engineering/references/architecture.md)
- **Topic file:** `.agents/skills/production-engineering/topics/005-api-gateways.md`

## 2. O que é

Um ponto de entrada único e gerenciado para APIs de clientes que centraliza preocupações transversais — roteamento, autenticação, autorização, rate limiting, cotas, transformação e observabilidade — e encaminha requisições aos serviços de backend.

## 3. Por que existe

Um único ponto de aplicação para auth, cotas e roteamento é melhor que N cópias feitas à mão.

## 4. O problema de engenharia que resolve

Sem um gateway, cada serviço reimplementa auth, rate limits e logging; os clientes precisam conhecer o endereço de cada serviço; a política de segurança deriva serviço a serviço; a topologia interna vaza para os clientes.

## 5. Como funciona internamente

Aceita todo o tráfego externo em um único hostname, resolve regras de rota (path/method/host) para um upstream, aplica uma cadeia de filtros/middleware (terminação TLS → WAF → authN (JWT/API key/mTLS) → authZ (scopes/RBAC) → rate limit/cota → transformação de requisição (injeção de header, reescrita de path) → encaminhamento), aplica políticas de resposta (CORS, cache, remoção de headers) e emite métricas/traces por rota. Gateways modernos (Kong, Envoy, Tyk, AWS API Gateway, LB de nuvem) rodam como plugins sobre um dataplane compartilhado.

## 6. Arquitetura e princípios de design

Cliente → DNS → CDN → gateway → serviços (ou monólito) → bancos/filas. Chamadas internas serviço-a-serviço normalmente contornam o gateway.

**Princípios de design desta categoria:** ausência de estado por padrão; todo controle é aplicado em uma fronteira (edge/gateway/serviço); configuração em vez de código; recursos limitados em toda parte.

## 7. Quando usar

Múltiplos backends ou clientes, cotas multi-tenant, programa de API pública, serverless.

## 8. Quando NÃO usar

Um monólito modular único com 2 rotas e um consumidor — Nginx já basta; tráfego interno East-West é melhor servido por um mesh.

**Alternativas:** service mesh (Envoy/Istio), LB de nuvem + middleware da aplicação, Nginx com Lua.

## 9. Estratégias de implementação

Kong no Kubernetes (Ingress ou Gateway API) com plugins: `rate-limiting`, `jwt`, `key-auth`, `cors`, `prometheus`, `request-transformer`. Contrato OpenAPI por rota; o CI valida a spec e publica a configuração. AWS API Gateway para serverless: stage variables, usage plans, API keys, integrações com Lambda, domínio customizado.

```yaml
# Kong declarative config (kong.yml) excerpt
services:
- name: users-api
  url: http://users-svc:8000
  routes: [{ name: users, paths: ["/v1/users"], methods: [GET, POST] }]
  plugins:
  - name: rate-limiting
    config: { minute: 100, policy: redis, redis_host: redis }
  - name: jwt
```

## 10. Implementação de nível de produção

**Cenário:** 12 serviços de backend atrás do Kong: um único `kong.yml` no Git, o CI faz lint dele, cotas por rota (free tier 100/dia, pro 100k), verificação de JWT no gateway para que os backends recebam apenas `X-User-Id`/`X-Scopes`, CORS centralizado, `/healthz` contornado. Onboarding de parceiro = adicionar uma API key + usage plan, sem nenhuma mudança de código.

**Para chegar ao nível de produção, combine a implementação da seção 9 com estes itens inegociáveis:**

- Ligue os sinais da seção 19 em dashboards e alertas *antes* do rollout — um controle não medido é decorativo.
- Incorpore o controle ao pipeline, não ao runbook: IaC/CI o aplica em todo deploy; humanos não devem ser a camada de aplicação (`#6 CI/CD`, `#104 Infrastructure as Code`).
- Faça teste de carga e de falha com 2x o tráfego esperado, em staging com volume de dados parecido com produção, antes de declarar concluído (`#26 Query Optimization`, `#91 Latency`).
- Faça o rollout atrás de canary ou flag, com rollback automático no burn do SLO (`#53 Canary Releases`, `#51 Feature Flags`), e documente o caminho de rollback no runbook.
- Verifique explicitamente o caminho de dados dependente: migrations, secrets, certificados e políticas IAM entram na mesma mudança.

## 11. Exemplos de código (Python)

Helper de rota no lado do cliente que busca configuração; mais útil ainda, verificar a identidade injetada pelo gateway: `request.headers["X-User-Id"]` assinado pelo gateway entre o gateway e os serviços.

## 12. Integração com FastAPI quando relevante

```python
from fastapi import FastAPI, Header, HTTPException
import hmac, hashlib
async def verified_user(x_user_id: str = Header(...), x_signature: str = Header(...)):
    # trust only traffic from the gateway (signed, shared secret or mTLS)
    expected = hmac.new(SECRET, x_user_id.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, x_signature):
        raise HTTPException(401, "untrusted caller")
    return int(x_user_id)
```

## 13. Considerações de sistemas distribuídos

Entre instâncias, este conceito só funciona se o estado do qual depende (limites, locks, caches) for externalizado — Redis, banco ou o edge — nunca apenas na memória do processo.

## 14. Exemplos de aplicação em IA/ML/LLM quando relevante

Um gateway de API unificado centraliza cotas por tenant, auth por JWT/API key e contabilização de tokens para todas as rotas de modelo; nunca confie em IDs de tenant escolhidos pelo modelo — aplique do lado do servidor.

## 15. Considerações de segurança

A auth no gateway é necessária, não suficiente — reforce a autorização no serviço.

## 16. Considerações de desempenho

O caminho gateway/LB adiciona ~1-3 ms; caches economizam 10-100x o trabalho da origem; contadores no Redis adicionam um RTT — mantenha-os pequenos no caminho quente.

## 17. Erros comuns

Lógica de negócio no gateway (apenas transformações); nenhuma auth de fallback nos serviços (segurança só no gateway); cota global única; configuração do gateway aplicada a quente em produção sem PR; expor URLs internas de serviços para apps móveis.

## 18. Anti-patterns

Os anti-patterns de campo deste tópico são os mesmos listados na seção 17 — eles se agrupam em quatro formas recorrentes. Revise código e incidentes contra estes **red flags**:

- Um recurso ilimitado (fila, pool, loop de retry, cache, resposta) em algum ponto do caminho — produção favorece formas limitadas em toda parte (`#44 Backpressure`, `#1 Rate Limiting`).
- Um controle de correção sem sua verificação: retries sem idempotência, locks sem TTL/fencing, caches sem plano de invalidação, migrations sem rollback.
- Degradação silenciosa: erros engolidos, caminhos de fallback sem monitoração, `success: true` em falha parcial.
- Um domínio de falha compartilhado introduzido por conveniência — dependência dura, vazamento entre tenants, uma configuração para todos os níveis de criticidade.

Se você encontrar um destes em revisão, pare e corrija antes do merge — ele vai acionar alguém depois.

## 19. Monitoração e observabilidade

**Sinais a emitir:** `gateway_request_total{route,status}`, rejeições de cota por tenant

**Também observe:** RED no nível de serviço (rate/errors/duration), as árvores de dependência acima e abaixo deste controle, e custo (`#88 Cost Optimization`). Correlacione logs, métricas e traces por um `trace_id` compartilhado (`#60 Distributed Tracing`, `#66 Observability`).

## 20. Estratégias de teste

Teste de contrato das rotas no CI; testes de integração contra uma instância de teste do gateway; teste de caos: derrube um upstream → espere 502 apenas na rota dele; teste de carga validando os contadores de cota; verifique a remoção de headers no edge.

## 21. Considerações de deployment

Faça o rollout atrás de canary ou flag; observe 5xx + p99; rollback = flip do seletor de tráfego (gateway), não um rebuild.

## 22. Checklist de prontidão para produção

- [ ] Centralizar authN no gateway, mantendo authZ perto dos dados também
- [ ] Validar e remover headers de entrada
- [ ] Pass-through da idempotency key
- [ ] Circuit breaker por upstream
- [ ] Orçar e medir a CPU do gateway
- [ ] Dashboard por rota (RPS, p95, 5xx)
- [ ] Configuração do gateway no Git com revisão
- [ ] Observabilidade ligada (métricas acima), dashboards vinculados, runbook de alerta escrito
- [ ] Rollback ou kill-switch verificado < 5 minutos

## 23. Guia de troubleshooting

- **Sintoma:** o gateway vira SPOF ou gargalo (payloads, sem keepalive, réplicas insuficientes); queda do gateway bloqueia tudo (é preciso failover de região); vazamento de secret na configuração do gateway; regras de authZ no gateway divergem das checagens no serviço (defense-in-depth continua necessário); o gateway retenta upstreams causando cobrança dupla; bug de transformação de requisição descarta headers silenciosamente (por exemplo, a idempotency key).
  **Verifique:** os modos de falha da seção 5 e os anti-patterns da seção 18; confirme a configuração contra as seções 9/10.
  **Corrija:** aplique a boa prática correspondente na seção 18 e revalide com a seção 20 (testes) e a seção 19 (métricas).

## 24. Leitura adicional e referências autoritativas

- https://gateway-api.sigs.k8s.io/
- https://docs.aws.amazon.com/apigateway/

**Tópicos relacionados nesta biblioteca:** `#1 Rate Limiting`, `#3 Load Balancing`, `#4 Reverse Proxies`, `#67 Secrets Management`, `#69 OAuth`, `#102 API Versioning`, `#76 CORS`.
