# Backend — Portal das Palavras

**Estado: código implementado e testado localmente, integração produtiva não homologada.**

Tecnologias: Python 3.11+, FastAPI, Pydantic, SQLAlchemy, PostgreSQL (planejado para produção), Alembic, Google ID Token, adaptador Gemini e SumUp hospedado em teste.

## Executar testes sem credenciais

```bash
cd backend
python -m pip install -e . pytest httpx pyyaml
python -m pytest -q tests
```

Os testes simulam provedores de terceiros. **Nenhuma compra ou chamada Gemini real acontece**.

## Banco de dados

Use PostgreSQL em produção com URL definida em variável de ambiente; **não inclua credenciais no Git**.

```bash
export DATABASE_URL='postgresql+psycopg://USUARIO:SENHA@localhost:5432/portal'
cd backend
python -m alembic upgrade head
```

Para ensaios locais independentes, as suítes criam SQLite temporário com a mesma estrutura. Não executar migrações destrutivas. O backend não inicia a criação automática de schema.

## Autenticação

O frontend obtém token de ID Google com Credential Manager. O backend valida assinatura, audience, expiração, issuer e sujeito pelo `google-auth`, utilizando `GOOGLE_CLIENT_ID` do OAuth Client Web apropriado. Sem isso, as rotas protegidas não autorizam ações.

## Inteligência artificial

`PROVIDER_MODE=gemini` exige `GEMINI_API_KEY` somente no backend. O adaptador limita saída, impede reprodução explícita de letras e aplica filtro mínimo em pt-BR. **Não equivale a revisão editorial completa**.

A inspiração diária retorna conteúdo original local sem consumir créditos, independentemente do provedor. A geração adicional exige saldo e é debitada após sucesso validado.

## Pagamentos

`BILLING_MODE` começa `disabled`. O único modo não bloqueado antes da homologação é `sumup_sandbox`, que exige credencial **de teste** e código do comerciante. O Checkout é criado com preço em centavos vindo do servidor. Ao verificar, a API consulta diretamente a SumUp; não confia em confirmação recebida pelo aplicativo. Um pedido creditado não é creditado novamente.

Antes de habilitar produção: integrar reembolsos, reconciliador, proteção antiabuso, filas duráveis, tratamento de concorrência entre workers, identidade recuperável, política de faturamento da loja e testes com SumUp real em sandbox.

## Contratos e rotas

O OpenAPI sincronizado está em `../contracts/openapi.yaml` e possui oito rotas remotas. O frontend usa Retrofit com seus DTOs próprios. Erros possuem `code`, `message` e `request_id`.

## Servidor em desenvolvimento

```bash
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Sem configuração, responderá com erros seguros nas rotas autenticadas. **Não ativar publicamente sem hardening e deploy controlado.**
