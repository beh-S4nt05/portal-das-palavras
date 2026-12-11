# Registro de revisões (sem congelamento)

| Revisão | Descrição | Estado |
|---|---|---|
| v0.9 | Exibição obrigatória de pt-BR | Referência anterior |
| v1.0 | Saldo no cabeçalho e modal para falta de crédito | Referência anterior |
| v1.1 | Contrato OpenAPI e esquemas SQL base | Rascunho técnico |
| v1.2 | Estrutura de módulos e templates backend/frontend, testabilidade e faseamento | **Em revisão** |

## Como tratar uma alteração solicitada
1. Registrar identificador `REV-<ano>-<sequência>`, mudança pedida, motivação e telas/entidades/rotas afetadas.
2. Analisar impacto sobre contratos HTTP, SQL/migrações, testes e licenças.
3. Atualizar documentos e código **localmente**. Manter compatibilidade quando possível.
4. Executar testes de regressão possíveis e anotar o que não foi executado.
5. Devolver para revisão do usuário; **não** presumir aprovação final nem produzir PR.

## Registro preenchível
```text
ID da revisão:
Solicitada em:
Descrição:
Motivo:
Requisitos afetados:
Arquivos/telas/contratos afetados:
Compatibilidade / migração:
Testes previstos:
Resultado:
Estado: proposta | em execução | revisável | aprovada para final
```
