---
topic: 4
title: Reverse Proxies
category: A
skill: production-engineering
status: stable
---

# 004 — Reverse Proxies (Proxies reversos)

## 1. Nome do tópico e metadados

- **Number:** 4 of 111
- **Title:** Reverse Proxies
- **Category:** A — Backend Architecture and API Engineering
- **Skill:** `production-engineering` ([SKILL.md](../../../../.agents/skills/production-engineering/SKILL.md))
- **Deep reference:** [backend-architecture.md](../../../../.agents/skills/production-engineering/references/architecture.md)
- **Topic file:** `.agents/skills/production-engineering/topics/004-reverse-proxies.md`

## 2. O que é

Um servidor posicionado à frente das origens da aplicação que aceita requisições de clientes, executa deveres transversais (terminação de TLS, roteamento, cache, compressão, security headers) e encaminha para a origem.

## 3. Por que existe

As origens precisam de uma porta de entrada protegida e terminadora de TLS que roteie e proteja.

## 4. O problema de engenharia que resolve

As aplicações não deveriam implementar terminação de TLS, regras de WAF, compressão e roteamento por conta própria; as origens precisam de proteção contra exposição direta e de uma identidade pública estável.

## 5. Como funciona internamente

Termina TLS (handshake, cadeia de certificados, virtual hosting por SNI, HTTP/2 h2 ou HTTP/3 QUIC), reescreve headers (Host, X-Forwarded-For), roteia por path/host/header para upstreams, opcionalmente cacheia respostas (chave de cache compartilhada), aplica limites (tamanho do corpo do cliente, rate limit), faz buffer (para clientes lentos, o proxy buffering poupa a origem de segurar conexões).

## 6. Arquitetura e princípios de design

Cliente → CDN/edge → reverse proxy (Nginx/Traefik/Envoy/HAProxy) → aplicação upstream → banco. Muitas vezes o mesmo processo é tanto LB quanto terminador de TLS.

**Princípios de design desta categoria:** ausência de estado por padrão; todo controle é aplicado em uma fronteira (edge/gateway/serviço); configuração em vez de código; recursos limitados em toda parte.

## 7. Quando usar

Qualquer deployment de produção (praticamente sempre), terminação de TLS, offload de arquivos estáticos, cache, WAF.

## 8. Quando NÃO usar

Comunicação interna serviço-a-serviço puramente L4 (um mesh com mTLS pode ser melhor).

**Alternativas:** LB de nuvem (ALB/NLB), Traefik (nativo em K8s), Envoy, edge de CDN.

## 9. Estratégias de implementação

Nginx: `proxy_pass`, `proxy_set_header X-Forwarded-Proto $scheme`, `proxy_cache_path`, `gzip on`, `server_tokens off`, TLS via certbot (Let's Encrypt) ou cert manager da nuvem; apenas TLS 1.2/1.3; HSTS; OCSP stapling.

```nginx
server { listen 443 ssl http2; server_name app.example.com;
  ssl_certificate /etc/letsencrypt/live/app/fullchain.pem;
  ssl_certificate_key /etc/letsencrypt/live/app/privkey.pem;
  add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
  location / { proxy_pass http://upstream; proxy_set_header Host $host;
               proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for; } }
```

## 10. Implementação de nível de produção

**Cenário:** Nginx termina TLS, faz gzip, serve `/static` diretamente (expires 1 year), faz proxy de `/api` para 4 réplicas FastAPI com `proxy_cache` em `/api/products` (TTL de 10s, 94% de hit), corpo máximo de cliente de 10MB. O custo do handshake TLS é amortizado pelo keepalive; a latência p50 de assets estáticos cai de 40ms para 8ms.

**Para chegar ao nível de produção, combine a implementação da seção 9 com estes itens inegociáveis:**

- Ligue os sinais da seção 19 em dashboards e alertas *antes* do rollout — um controle não medido é decorativo.
- Incorpore o controle ao pipeline, não ao runbook: IaC/CI o aplica em todo deploy; humanos não devem ser a camada de aplicação (`#6 CI/CD`, `#104 Infrastructure as Code`).
- Faça teste de carga e de falha com 2x o tráfego esperado, em staging com volume de dados parecido com produção, antes de declarar concluído (`#26 Query Optimization`, `#91 Latency`).
- Faça o rollout atrás de canary ou flag, com rollback automático no burn do SLO (`#53 Canary Releases`, `#51 Feature Flags`), e documente o caminho de rollback no runbook.
- Verifique explicitamente o caminho de dados dependente: migrations, secrets, certificados e políticas IAM entram na mesma mudança.

## 11. Exemplos de código (Python)

N/A (infraestrutura); verifique o comportamento da aplicação atrás do proxy confiando em `X-Forwarded-Proto/For` apenas de um proxy conhecido — `TrustedHostMiddleware` do FastAPI/Starlette + `forwarded_allow_ips` no uvicorn.

## 12. Integração com FastAPI quando relevante

```python
# uvicorn --proxy-headers --forwarded-allow-ips '*' app:app
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware
app.add_middleware(ProxyHeadersMiddleware, trusted_hosts="10.0.0.0/8")
```

## 13. Considerações de sistemas distribuídos

Entre instâncias, este conceito só funciona se o estado do qual depende (limites, locks, caches) for externalizado — Redis, banco ou o edge — nunca apenas na memória do processo.

## 14. Exemplos de aplicação em IA/ML/LLM quando relevante

Termine TLS no edge; transmita SSE de LLM com `proxy_buffering off` / `X-Accel-Buffering: no` — um proxy que faz buffer destrói a UX token a token.

## 15. Considerações de segurança

O proxy esconde versões/cookies; o TLS termina aqui — endureça antes que a aplicação confie nos headers.

## 16. Considerações de desempenho

O caminho gateway/LB adiciona ~1-3 ms; caches economizam 10-100x o trabalho da origem; contadores no Redis adicionam um RTT — mantenha-os pequenos no caminho quente.

## 17. Erros comuns

Passar TLS direto sem inspeção (às vezes correto, mas você perde roteamento); confiar em headers de proxy sem validação; proxy como single point of failure sem HA; servir aplicações dinâmicas com cache ligado por padrão; buffering mal configurado quebrando streaming.

## 18. Anti-patterns

Os anti-patterns de campo deste tópico são os mesmos listados na seção 17 — eles se agrupam em quatro formas recorrentes. Revise código e incidentes contra estes **red flags**:

- Um recurso ilimitado (fila, pool, loop de retry, cache, resposta) em algum ponto do caminho — produção favorece formas limitadas em toda parte (`#44 Backpressure`, `#1 Rate Limiting`).
- Um controle de correção sem sua verificação: retries sem idempotência, locks sem TTL/fencing, caches sem plano de invalidação, migrations sem rollback.
- Degradação silenciosa: erros engolidos, caminhos de fallback sem monitoração, `success: true` em falha parcial.
- Um domínio de falha compartilhado introduzido por conveniência — dependência dura, vazamento entre tenants, uma configuração para todos os níveis de criticidade.

Se você encontrar um destes em revisão, pare e corrija antes do merge — ele vai acionar alguém depois.

## 19. Monitoração e observabilidade

**Sinais a emitir:** `proxy_upstream_time_seconds`, taxa de 5xx, falhas de handshake TLS

**Também observe:** RED no nível de serviço (rate/errors/duration), as árvores de dependência acima e abaixo deste controle, e custo (`#88 Cost Optimization`). Correlacione logs, métricas e traces por um `trace_id` compartilhado (`#60 Distributed Tracing`, `#66 Observability`).

## 20. Estratégias de teste

`curl -I https://app` para verificar HSTS/headers; teste de 413 com corpo grande demais; teste de streaming confirmando que os tokens fluem (SSE/LLM); teste de alerta de expiração de certificado; teste matando o upstream para confirmar comportamento 502/504 e recuperação.

## 21. Considerações de deployment

Faça o rollout atrás de canary ou flag; observe 5xx + p99; rollback = flip do seletor de tráfego (gateway), não um rebuild.

## 22. Checklist de prontidão para produção

- [ ] Terminar TLS no proxy com automação de certificados (certbot/ACME) ou LB de nuvem
- [ ] Esconder versões (`server_tokens off`)
- [ ] Adicionar security headers (CSP, HSTS, X-Content-Type-Options)
- [ ] HTTP/2 ou HTTP/3
- [ ] `proxy_read_timeout` ≥ o maior deadline interno da aplicação
- [ ] `proxy_buffering off` para streaming
- [ ] Monitorar expiração do certificado.
- [ ] Observabilidade ligada (métricas acima), dashboards vinculados, runbook de alerta escrito
- [ ] Rollback ou kill-switch verificado < 5 minutos

## 23. Guia de troubleshooting

- **Sintoma:** o proxy faz buffer de uma resposta em streaming e quebra o streaming de tokens do SSE/LLM (é preciso definir `proxy_buffering off` / `X-Accel-Buffering: no`); `X-Forwarded-For` confiado de qualquer lugar → spoofing de IP para rate limits/auditoria; expiração do certificado TLS não monitorada → queda total; `client_max_body_size` rejeitando uploads legítimos (413); timeout do upstream menor que o timeout interno da aplicação → 504 enquanto a aplicação conclui o trabalho.
  **Verifique:** os modos de falha da seção 5 e os anti-patterns da seção 18; confirme a configuração contra as seções 9/10.
  **Corrija:** aplique a boa prática correspondente na seção 18 e revalide com a seção 20 (testes) e a seção 19 (métricas).

## 24. Leitura adicional e referências autoritativas

- https://nginx.org/en/docs/http/ngx_http_proxy_module.html

**Tópicos relacionados nesta biblioteca:** `#3 Load Balancing`, `#48 CDN`, `#49 Edge Caching`, `#71 TLS`, `#74 WAF`, `#22 WebSockets` (headers de upgrade do proxy), `#24 Server-Sent Events`.
