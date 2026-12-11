# Auditoria corretiva e implementação local — V2.4

**Escopo:** execução local isolada, sem conta Google, SumUp, Android SDK nem publicação no GitHub. A conformidade de produção continua bloqueada.

## Correções técnicas aplicadas

| Falha anterior | Alteração | Evidência |
| --- | --- | --- |
| Gemini chamado duas vezes para uma mesma geração | Claim atômico SQL `PENDING → PROCESSING` antes da chamada, com validação de estado no fechamento | Teste multithread com duas instâncias independentes: 1 chamada simulada, 1 débito |
| Tarefa interrompida podia reter reserva | Recuperação de `PROCESSING` após timeout, com estado `FAILED` e liberação de saldo sem chamar Gemini novamente | Teste de operação interrompida |
| Rate limiting inexistente | Janela por identidade baseada em operações persistidas: máximo 20 novas gerações/min e 10 checkouts/min; repetição com mesma chave não consome nova cota | Testes de limite e idempotência |
| Referências bíblicas inexistentes eram aceitas | Tabela de 66 livros, 1.189 capítulos e 31.102 contagens de versículos, validada pelo Pydantic | Entrada `ZZZ`, `PSA 23:7` e `GEN 1:32` recusadas |
| Reflexões inteiramente em inglês aceitáveis | Filtro lexical PT-BR, rejeição de termos estrangeiros dominantes e HTML executável | Casos de inglês novo reprovados, conteúdo PT-BR original aceito |
| Importação lia arquivo inteiro antes do limite | Leitor de blocos com limite de bytes *durante* a leitura, UTF-8 estrito | Kotlin/JVM: 4 cenários aprovados |
| Editor de notas sem recuperação de rascunhos | Backup privado de rascunhos, gravações serializadas com `Mutex` e exclusão condicional do backup só após persistência | Revisão estática; teste Android instrumentado ainda obrigatório |
| Migração `0001` derivava o esquema ORM atual | Migração `0001` congelada e `0002` aditiva para controle de execução | Alembic SQLite executado repetidamente sem erro |
| Modelo Gemini não confirmado era hardcoded | Modelo e chave exigidos por configuração quando o provedor está habilitado | Testes de Settings falham de forma segura |
| Ausência de worker CLI | Worker com fila persistida em banco, opção `--once` e recuperação de interrupções | Testes de processamento e reabertura |

## Limitações e risco residual

- A fila em tabela SQL é **funcional em teste local**, mas não constitui infraestrutura de processamento distribuído homologada; há necessidade de PostgreSQL real, monitoramento e supervisor de processo.
- A validação linguística é heurística; requer curadoria editorial antes de distribuir reflexões pagas.
- A versificação foi derivada de metadados KJV; conferir diferenças da tradução bíblica brasileira escolhida.
- As anotações têm backup de rascunhos e operações serializadas, porém **sem execução/compilação Android** nesta sessão; comportamento diante de encerramento abrupto precisa de instrumentados.
- A aplicação não contém toda a Bíblia nem as letras integrais dos hinários. Os dados dependem de autorização/licença e importação.
- Autenticação Google real, geração Gemini paga e SumUp sandbox não foram chamados. **Não habilitar faturamento de produção.**
- Nenhum teste de vazamento de segredos históricos, pentest de servidor implantado ou análise CVE online foi executado.
- O scanner encontra padrões conhecidos e nomes bloqueados, mas não certifica ausência de todas as vulnerabilidades.
- Em produção adicionar WAF/edge rate limiting para autenticação e requisições sem identidade, observabilidade, proteção de domínio e revisão de políticas Google Play.

## Fontes de metadados
Contagens numéricas de capítulos/versículos: [bkuhl/bible-verse-counts-per-chapter](https://github.com/bkuhl/bible-verse-counts-per-chapter/blob/master/bible.json); números não são texto bíblico. Conferir a versificação escolhida.
