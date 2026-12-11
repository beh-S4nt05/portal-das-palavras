# Decisões vigentes — revisão aberta

**Estado:** provisório até revisão final do proprietário. Alterações posteriores deste documento prevalecem sobre README e especificações mais antigos.

| Código | Decisão atual | Pode revisar? |
|---|---|---|
| PROD-01 | Nome: Portal das Palavras | Sim |
| PROD-02 | Seis telas: Início, Bíblia, Hinários, Leitura, Favoritos e Anotações | Sim |
| UI-01 | Cores verde-petróleo, verde-sálvia, papel; tema **claro inicial**; escolha posterior de tema | Sim |
| UI-02 | Língua visível integralmente pt-BR, inclusive conselhos e LLM | Sim |
| UI-03 | Na lista bíblica não mostrar a quantidade de capítulos junto ao nome do livro | Sim |
| UI-04 | Livro → grade de capítulos → grade de versículos → leitura contínua por capítulos/livros | Sim |
| UI-05 | Saldo discreto sob ícones superiores; modal de créditos **apenas ao solicitar extra sem saldo** | Sim |
| CONTENT-01 | Cartões bíblicos 7 → 14 → 21; três cartões de hinos apenas na Home | Sim |
| CONTENT-02 | Catálogo XML atualmente pré-empacotado: Harpa 639 números distintos, Cantor 580 e HCC 613 | Sim |
| CONTENT-03 | Hino: número, título, letra licenciada e referências autorais; sem áudio/partitura/reflexão na página | Sim |
| DATA-01 | Anotações locais: salvamento ao concluir edição ou sair, histórico de revisões, exportação | Sim |
| DATA-02 | Room/SQLite para dados locais; PostgreSQL para recursos financeiros no backend | Sim |
| GEN-01 | Nova inspiração diária grátis, independentemente do saldo; offline usa acervo local | Sim |
| GEN-02 | Geração extra sob demanda: 1 crédito **após resultado válido**; novas compras dependem de validação remota | Sim |
| GEN-03 | LLMs com quotas controladas pelo servidor; nenhum segredo no APK; validação pt-BR | Sim |
| PAY-01 | Preço unitário de referência: R$ 0,75; pacotes com preços fixos: 5 créditos = R$ 4,50; 15 = R$ 11,00; 30 = R$ 24,00. Não recalcular pacotes pelo preço unitário. | Sim |
| PAY-02 | SumUp Empresarial pretendida como principal, PayPal como alternativa; integração e cobranças reais pendentes. | Sim |
| REL-01 | Não enviar para GitHub até final; depois sequência de commits e PRs por fase | Sim |

## A confirmar antes da produção
Condições comerciais e tarifas dos pacotes, credenciais e homologação SumUp, recuperação de créditos entre dispositivos, autenticação, política de privacidade, fontes dos textos, direitos de letras, versão mínima Android, provedor LLM e regras antiabuso. Não há decisão irrevogável.
