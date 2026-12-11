# Matriz frontend ↔ backend e persistência local

**Contrato canônico:** `../contracts/openapi.yaml`. Base `/v1`, JSON, TLS e Bearer para rotas remotas.

| Evento/tela | Chamada | Resultado no Android | Efeito financeiro |
|---|---|---|---|
| Home em novo dia | `POST /v1/daily/refresh` | exibir carta do dia / usar acervo offline | custo **0**, sempre |
| Saldo sob os ícones | `GET /v1/wallet` | `N créditos`; se offline, saldo cache não autoriza geração | nenhum |
| Gerar reflexão extra | `POST /v1/generations/extra` + `Idempotency-Key` | `202 PENDING` e acompanhar; `409 INSUFFICIENT_CREDITS` abre modal | reserva e débito só após sucesso |
| Consultar geração | `GET /v1/generations/{generation_id}` | `PENDING`, `SUCCEEDED` ou `FAILED` | erro: sem débito |
| Mostrar pacotes | `GET /v1/purchases/packages` | modal contextual; preço pelo SDK de loja | nenhum |
| Confirmar compra | `POST /v1/purchases/verify` + `Idempotency-Key` | consultar estado / atualizar saldo confirmado | concede uma vez, após validar recibo |
| Consultar histórico | `GET /v1/wallet/transactions` | painel secundário de informações | nenhum |
| Notas e favoritos | **sem HTTP** | CRUD em Room + backup/versões local | nenhum |
| Livros/hinos | **sem HTTP obrigatório** | leitura de base local | nenhum |

## Resposta de erro padronizada
```json
{"code":"INSUFFICIENT_CREDITS","message":"Você não possui créditos suficientes.","request_id":"req-exemplo"}
```
A interface mapeia `code` para mensagens em pt-BR; não deve apresentar erros crus de APIs nem textos ingleses.

## Regras de evolução
- Alteração que remova campo ou mude semântica da API exige plano de versão/migração.
- Cliente **nunca** envia saldo final, preço ou titular da carteira no payload.
- `Idempotency-Key` única por intenção; retentativas com a mesma chave não duplicam cobrança.
- Código HTTP não substitui o campo de estado da operação assíncrona.
- Dados de notas não são enviados ao backend por padrão.
