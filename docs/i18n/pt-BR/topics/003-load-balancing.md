---
topic: 3
title: Load Balancing
category: A
skill: production-engineering
status: stable
---

# 003 — Load Balancing (Balanceamento de carga)

## 1. Nome do tópico e metadados

- **Number:** 3 of 111
- **Title:** Load Balancing
- **Category:** A — Backend Architecture and API Engineering
- **Skill:** `production-engineering` ([SKILL.md](../../../../.agents/skills/production-engineering/SKILL.md))
- **Deep reference:** [backend-architecture.md](../../../../.agents/skills/production-engineering/references/architecture.md)
- **Topic file:** `.agents/skills/production-engineering/topics/003-load-balancing.md`

## 2. O que é

Distribuir conexões ou requisições de entrada entre várias instâncias de backend, de modo que nenhuma instância seja sobrecarregada e as instâncias com falha parem de receber tráfego.

## 3. Por que existe

Nenhuma instância isolada absorve todo o tráfego nem esconde a própria falha.

## 4. O problema de engenharia que resolve

Uma única instância limita o throughput e é um single point of failure; carga desigual desperdiça capacidade e causa picos de tail latency mesmo quando as médias parecem boas.

## 5. Como funciona internamente

Algoritmos — round robin (igualitário), weighted round robin (capacidade heterogênea), least-connections (o de menos conexões ativas), IP hash/consistent hashing (stickiness de sessão), random (surpreendentemente competitivo em escala). Balanceadores L4 encaminham fluxos TCP/UDP (rápidos, sem consciência de conteúdo); balanceadores L7 terminam HTTP/gRPC (rotam por path/headers, fazem health-check semântico, injetam headers). Health checks marcam backends como up/down; outlier detection ejeta instâncias instáveis.

## 6. Arquitetura e princípios de design

LB de edge (cloud ELB/NLB) → réplicas da aplicação atrás de um proxy L7 (Nginx/Envoy/Traefik) → instâncias do serviço → banco com seu próprio pool. O path do health check (`/healthz`) informa o LB.

**Princípios de design desta categoria:** ausência de estado por padrão; todo controle é aplicado em uma fronteira (edge/gateway/serviço); configuração em vez de código; recursos limitados em toda parte.

## 7. Quando usar

Mais de uma réplica (sempre em produção), divisão de tráfego blue-green/canary, backends heterogêneos.

## 8. Quando NÃO usar

Instância única de desenvolvimento local; sessões no processo sem externalização (corrija a aplicação, não o LB).

**Alternativas:** load balancing no cliente (gRPC), DNS round-robin, service mesh (Envoy/Istio).

## 9. Estratégias de implementação

Nginx: `upstream { least_conn; server a:8000 max_fails=3 fail_timeout=30s; keepalive 64; }`; Kubernetes `Service` (o kube-proxy em iptables escolhe um backend aleatoriamente; o IPVS usa round-robin por padrão); ALB de nuvem para gRPC/HTTP com target groups e health checks de 30s.

```nginx
upstream api { least_conn;
  server 10.0.1.11:8000 max_fails=3 fail_timeout=30s;
  server 10.0.1.12:8000 max_fails=3 fail_timeout=30s;
  keepalive 64; }
server { location / { proxy_pass http://api; } }
```

## 10. Implementação de nível de produção

**Cenário:** 4 réplicas FastAPI atrás de um ALB, least-connections, health checks de target tracking a cada 10s, 2 falhas consecutivas → deregister. O p99 caiu de 800ms para 180ms após trocar round robin por least-connections porque duas réplicas estavam mais lentas (pausas de GC) e continuavam acumulando conexões.

**Para chegar ao nível de produção, combine a implementação da seção 9 com estes itens inegociáveis:**

- Ligue os sinais da seção 19 em dashboards e alertas *antes* do rollout — um controle não medido é decorativo.
- Incorpore o controle ao pipeline, não ao runbook: IaC/CI o aplica em todo deploy; humanos não devem ser a camada de aplicação (`#6 CI/CD`, `#104 Infrastructure as Code`).
- Faça teste de carga e de falha com 2x o tráfego esperado, em staging com volume de dados parecido com produção, antes de declarar concluído (`#26 Query Optimization`, `#91 Latency`).
- Faça o rollout atrás de canary ou flag, com rollback automático no burn do SLO (`#53 Canary Releases`, `#51 Feature Flags`), e documente o caminho de rollback no runbook.
- Verifique explicitamente o caminho de dados dependente: migrations, secrets, certificados e políticas IAM entram na mesma mudança.

## 11. Exemplos de código (Python)

Nenhum — load balancing é infraestrutura; verifique a partir da aplicação com `httpx.AsyncClient` contra o VIP e observe a reutilização de conexões.

## 12. Integração com FastAPI quando relevante

Rode atrás de `uvicorn --workers N` (por máquina, não substitui o LB) ou gunicorn `-k uvicorn.workers.UvicornWorker`; conte com o LB para o balanceamento entre instâncias; mantenha `/healthz` barato (sem hit no banco) e `/readyz` para checagem de dependências.

## 13. Considerações de sistemas distribuídos

Entre instâncias, este conceito só funciona se o estado do qual depende (limites, locks, caches) for externalizado — Redis, banco ou o edge — nunca apenas na memória do processo.

## 14. Exemplos de aplicação em IA/ML/LLM quando relevante

Frotas de LLM escalam atrás de LBs; stickiness prejudica o batching (vLLM) — least-connections e roteamento L7 são preferíveis; health-check = modelo carregado, não apenas TCP.

## 15. Considerações de segurança

Load balancers são a primeira linha contra DDoS — habilite proteções L3/L4 no edge.

## 16. Considerações de desempenho

O caminho gateway/LB adiciona ~1-3 ms; caches economizam 10-100x o trabalho da origem; contadores no Redis adicionam um RTT — mantenha-os pequenos no caminho quente.

## 17. Erros comuns

Instância única de LB sem redundância; nenhum health check (roteando para nós mortos); least-connections em L4 TCP com semântica de stickiness por cookie mal entendida; health check = query completa no banco; pesos definidos uma vez e esquecidos.

## 18. Anti-patterns

Os anti-patterns de campo deste tópico são os mesmos listados na seção 17 — eles se agrupam em quatro formas recorrentes. Revise código e incidentes contra estes **red flags**:

- Um recurso ilimitado (fila, pool, loop de retry, cache, resposta) em algum ponto do caminho — produção favorece formas limitadas em toda parte (`#44 Backpressure`, `#1 Rate Limiting`).
- Um controle de correção sem sua verificação: retries sem idempotência, locks sem TTL/fencing, caches sem plano de invalidação, migrations sem rollback.
- Degradação silenciosa: erros engolidos, caminhos de fallback sem monitoração, `success: true` em falha parcial.
- Um domínio de falha compartilhado introduzido por conveniência — dependência dura, vazamento entre tenants, uma configuração para todos os níveis de criticidade.

Se você encontrar um destes em revisão, pare e corrija antes do merge — ele vai acionar alguém depois.

## 19. Monitoração e observabilidade

**Sinais a emitir:** `upstream_requests_total`, `backend_health` (LB), `connections_active`

**Também observe:** RED no nível de serviço (rate/errors/duration), as árvores de dependência acima e abaixo deste controle, e custo (`#88 Cost Optimization`). Correlacione logs, métricas e traces por um `trace_id` compartilhado (`#60 Distributed Tracing`, `#66 Observability`).

## 20. Estratégias de teste

Mate uma réplica e confirme que não há 5xx (tempo de remoção pelo health check); teste de carga verificando p95 uniforme entre backends; verifique a reutilização de keepalive com `tcpdump` ou logs de acesso; injeção de falha via toxiproxy para o comportamento de backend instável.

## 21. Considerações de deployment

Faça o rollout atrás de canary ou flag; observe 5xx + p99; rollback = flip do seletor de tráfego (gateway), não um rebuild.

## 22. Checklist de prontidão para produção

- [ ] Least-connections para requisições de longa duração ou custo variável
- [ ] L4 rápido e simples para streams gRPC quando L7 não for necessário
- [ ] Health checks devem testar readiness real (mas não dependências duras)
- [ ] Definir `max_fails`/`fail_timeout`
- [ ] Habilitar keepalive de conexão para os backends
- [ ] Multi-AZ
- [ ] Monitorar taxa de requisições e taxa de erros por backend.
- [ ] Observabilidade ligada (métricas acima), dashboards vinculados, runbook de alerta escrito
- [ ] Rollback ou kill-switch verificado < 5 minutos

## 23. Guia de troubleshooting

- **Sintoma:** sessões sticky via IP hash prendendo usuários a uma réplica moribunda; endpoint de health check que toca o banco → todas as réplicas ficam "down" juntas durante uma instabilidade do banco e o tráfego cai a zero; `keepalive` baixo demais causando esgotamento de TIME_WAIT; configuração de peso desigual após um deploy canary; o próprio LB é um SPOF (use LB multi-AZ).
  **Verifique:** os modos de falha da seção 5 e os anti-patterns da seção 18; confirme a configuração contra as seções 9/10.
  **Corrija:** aplique a boa prática correspondente na seção 18 e revalide com a seção 20 (testes) e a seção 19 (métricas).

## 24. Leitura adicional e referências autoritativas

- https://nginx.org/en/docs/http/ngx_http_upstream_module.html
- https://docs.aws.amazon.com/elasticloadbalancing/

**Tópicos relacionados nesta biblioteca:** `#4 Reverse Proxies`, `#45 Autoscaling`, `#46 Horizontal Scaling`, `#56 Health Checks`, `#85 Failover`, `#9 Service Discovery`.
