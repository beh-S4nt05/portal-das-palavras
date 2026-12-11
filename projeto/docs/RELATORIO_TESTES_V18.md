# Portal das Palavras — Relatório de testes V1.8

**Data:** 24 de novembro de 2026  
**Estado:** validação técnica local; **não é homologação de produção**.

## Resultado consolidado

| Indicador | Resultado verificado |
| --- | --- |
| Testes Pytest | **118 aprovados, 0 falhas, 0 ignorados** na área de trabalho completa |
| Domínio Kotlin/JVM | **24 verificações** executadas dentro de 1 teste Pytest |
| Cobertura de instruções no backend Python | **90% (666/737)** |
| Erros em execução | 0 |
| Avisos | 33 (principalmente recursos SQLite temporários e deprecações de dependências) |
| Migrações | Alembic 0001 aplicado duas vezes em SQLite temporário sem erro |
| Ambiente HTTP | Uvicorn + FastAPI sobre socket **TCP real** em `127.0.0.1` |
| Navegador | Chromium headless, prévia local HTML V1.5 |

**Fontes de evidência:** `relatorios/testes_v18_junit.xml`, `relatorios/cobertura_backend_v18.xml`, `relatorios/execucao_v18.txt`.

**Teste do pacote limpo:** após extrair o ZIP sem a base reservada, a suíte executou com **115 aprovados e 1 ignorado** neste executor (o navegador encontrou a prévia privada fora do ZIP). Em um ambiente sem essa prévia, os testes visuais opcionais também serão ignorados.

## Testes unitários

- Preços exatos: 5 créditos/R$ 4,50, 15/R$ 11,00 e 30/R$ 24,00, sem arredondamento acidental.
- Rejeição de montantes negativos, inválidos e imprecisos.
- DTOs Pydantic: saldos coerentes, temas permitidos, campos obrigatórios, referências e estados da geração.
- Filtro básico de conteúdo em pt-BR, bloqueio de trechos em inglês e tentativas óbvias de inserir código em cartões.
- Validação de identidade com **biblioteca Google simulada** (issuer, subject, formato, recusa de assinatura inválida). Não comprova assinatura real de token Google.
- Kotlin/JVM puro: 66 livros e seus capítulos, 21 cartões editoriais, cinco temas, saldo e validação de referências (**24 assertivas**). Não compila Jetpack Compose nem Room.

## Testes funcionais

- Inspiração diária: primeira visita e reabertura no mesmo dia, renovação em outro dia e débito zero.
- Geração adicional: sucesso, saldo insuficiente, cabeçalho de idempotência ausente/inválido, reaproveitamento de chave com dados diferentes.
- Falha de geração: reembolso automático da **reserva**, sem débito contábil.
- Autorização e isolamento de carteiras e histórico entre identidades de teste.
- Paginação e limites de parâmetros; erros `ApiError` com código estável e mensagem pt-BR.
- Checkout não habilitado recusa operações e não concede créditos.

## Integração

- HTTP FastAPI/TestClient com persistência SQLAlchemy/SQLite real, em arquivo temporário.
- Migração Alembic `0001`, verificação das cinco entidades financeiras, repetição idempotente e `CHECK` contra saldo negativo.
- Recuperação do worker de geração pendente após reiniciar serviço sem novo débito.
- Adaptação Gemini/SumUp com respostas HTTP **simuladas por `httpx.MockTransport`**, sem chamadas externas.
- Compatibilidade das oito rotas declaradas no Retrofit com o OpenAPI versionado.
- Dados locais reservados: 640 Harpa, 581 Cantor, 441 HCC, total 1.662; 172 lacunas de leituras no HCC; letras ainda pendentes de validação.

## E2E — ponta a ponta executado

**1. API real via HTTP/TCP:** Uvicorn iniciado em porta local efêmera, cliente HTTPX real, banco SQLite em arquivo, adaptadores de pagamento e geração simulados.

- Inspiração gratuita → compra de 15 créditos → pedido pendente → confirmação simulada do provedor → crédito de 15 → geração extra → débito de 1 → saldo de 14 → consulta do extrato → reinicialização do acesso ao banco preservando os dados.
- Repetir pedido/geração não gera nova cobrança; terceiros não acessam operação de outra identidade.
- Dez solicitações concorrentes com cinco créditos: cinco aceitas e cinco recusadas; saldo final não negativo. **A sincronização aqui é de processo único, não prova segurança multi-worker PostgreSQL.**

**2. Navegador real (prévia HTML, não APK):** Chromium headless carregando o HTML via `set_content` no próprio navegador.

- Navegação pelas seis telas sem exceção JavaScript.
- Modal de compra com R$ 4,50/R$ 11,00/R$ 24,00 e botão de pagamento não ativo.
- Expansão 7 → 14 → 21 e atualização diária simulada sem debitar créditos.

## Testes ainda bloqueados / não executados

| Alvo | Por que está pendente |
| --- | --- |
| Android real | Android SDK, Gradle Wrapper e emulador/dispositivo não disponíveis neste ambiente |
| E2E Android → backend | Sem APK instrumentado nem credencial Google OAuth de teste |
| PostgreSQL | Somente SQLite temporário executado; concorrência multi-processo e migrações PostgreSQL requerem servidor |
| Google Gemini | Ausência de credenciais; os testes usam mocks e não gastam tokens reais |
| SumUp | Ausência de sandbox autenticada; nenhuma transação ou cobrança real foi feita |
| Conteúdo integral | Bíblia e letras requerem licenciamento/editoria antes de importar/publicar |
| Segurança e escala | Rate limiting, conciliação/reembolso, observabilidade, filas duráveis e testes de carga ainda pendentes |

**Limitação da distribuição:** a base `dados_reservados/` e a prévia privada HTML foram utilizadas **apenas na área de trabalho local**. Esses arquivos são excluídos do pacote compartilhável e não serão enviados ao GitHub. Ao executar os testes fora deste ambiente sem eles, os grupos específicos de catálogo/preview serão ignorados com motivo explícito.

## Conclusão

A **lógica do backend e os fluxos simulados testados foram aprovados** com cobertura de 90%, e a prévia visual passou nos cenários escolhidos. **Não foi possível atestar um E2E integral de produção com APK, Google real e SumUp real.** Os avisos de recursos SQLite e a cobertura restante devem ser resolvidos antes de homologar.

Nenhum merge na `main`, pagamento, chamada à Gemini ou publicação de base sensível foi realizado.
