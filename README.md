# Portal das Palavras

> **Leitura bíblica, hinários, reflexões cristãs, favoritos e anotações em um aplicativo Android.**  
> **Documento mestre de produto e engenharia — consolidado em 25/11/2026.**  
> **Situação:** base de desenvolvimento em revisão; **não homologada para distribuição ou cobranças reais**.

[![Idioma](https://img.shields.io/badge/idioma-pt--BR-557c64)](#1-vis%C3%A3o-do-produto) [![Plataforma](https://img.shields.io/badge/plataforma-Android-557c64)](#5-arquitetura-e-tecnologias) [![Estado](https://img.shields.io/badge/estado-em%20homologa%C3%A7%C3%A3o-informational)](#2-estado-real-da-implementa%C3%A7%C3%A3o)

**Repositório:** https://github.com/beh-S4nt05/portal-das-palavras  
**Responsável pelo projeto:** mantenedor do repositório.  
**Escopo principal:** mural de inspiração cristã. Bíblia, hinários, leitura, favoritos e anotações complementam o mural; o produto **não** é um reprodutor de áudio musical.

Este README reúne os requisitos solicitados, as decisões adotadas, a arquitetura já estruturada, o estado **comprovado ou ainda não comprovado** das implementações, o plano de testes e as tarefas que Antigravity e Codex devem concluir. É documentação de escopo e de execução: **uma função descrita aqui não deve ser interpretada automaticamente como pronta ou testada no APK**.

## Índice

1. [Visão do produto](#1-visão-do-produto)
2. [Estado real da implementação](#2-estado-real-da-implementação)
3. [Telas e experiência do usuário](#3-telas-e-experiência-do-usuário)
4. [Regras de negócio e fluxos](#4-regras-de-negócio-e-fluxos)
5. [Arquitetura e tecnologias](#5-arquitetura-e-tecnologias)
6. [Contratos HTTP, persistência e integrações](#6-contratos-http-persistência-e-integrações)
7. [Conteúdo, direitos autorais e privacidade](#7-conteúdo-direitos-autorais-e-privacidade)
8. [Segurança e vulnerabilidades em aberto](#8-segurança-e-vulnerabilidades-em-aberto)
9. [Testes e homologação](#9-testes-e-homologação)
10. [Orquestração Antigravity + Codex](#10-orquestração-antigravity--codex)
11. [Ambiente de execução](#11-ambiente-de-execução)
12. [Plano de desenvolvimento e GitHub](#12-plano-de-desenvolvimento-e-github)
13. [Critérios de aceite e pendências](#13-critérios-de-aceite-e-pendências)
14. [Documentos complementares](#14-documentos-complementares)

---

## 1. Visão do produto

O **Portal das Palavras** é um aplicativo Android nativo para consulta e reflexão cristã. Deve oferecer uma experiência tranquila, leve, acessível, intuitiva, segura e **100% em português brasileiro**, inclusive menus, mensagens de erro, textos produzidos por IA e estados sem conexão.

**Princípios que orientam o produto:**

- O mural de inspiração é a funcionalidade principal; a Bíblia e os hinários são recursos de consulta integrados à experiência.
- A **inspiração diária gratuita** não depende da compra de créditos e deve funcionar mesmo quando o saldo é zero; offline, utiliza conteúdo local.
- O usuário controla seus favoritos, suas anotações e a seleção do tema visual; os dados privados não são enviados à IA por padrão.
- O modelo Gemini é um **serviço de geração de conteúdo**, não uma dependência para abrir o aplicativo ou ler material já armazenado.
- Os créditos têm contabilização centralizada e transacional no backend. O Android não pode conceder saldo nem decidir a aprovação de um pagamento.
- Nenhum acervo protegido, segredo, preview ou dado pessoal deve ser publicado automaticamente no GitHub.
- Toda mudança deve preservar a arquitetura e ser acompanhada por testes, rastreabilidade e revisão humana final.

### Público e idiomas

Interface e conteúdo editorial **pt-BR**. Não exibir conselhos externos em inglês: rejeitar, traduzir gratuitamente quando juridicamente e tecnicamente adequado ou substituir por mensagem local em pt-BR, sem debitar créditos por resultado inválido. Manter controles de qualidade editorial; uma verificação linguística automática não garante fidelidade bíblica ou teológica.

### Identidade visual

Paleta de **verde-petróleo, verde-sálvia e tons claros de papel**, com tipografia legível, espaçamentos consistentes e visual contemplativo. O aplicativo inicia em **tema claro**, podendo oferecer tema escuro e, futuramente, acompanhamento do tema do sistema. Desenvolver logotipo, ícone adaptativo e tela de abertura próprios; validar sua renderização em diferentes densidades e tamanhos de tela. Evitar sobreposições e adaptar layouts a celulares e tablets.

## 2. Estado real da implementação

Este projeto passou pelas fases V1.7–V2.5.2 de desenvolvimento local e preparação de agentes. A base entregue contém código Kotlin/Compose, FastAPI, migrações, scripts e testes. **Não existe evidência nesta entrega de um APK compilado e homologado em emulador Android nem de pagamentos reais aprovados.**

| Subsistema | O que já existe no código/base | O que falta comprovar ou concluir |
|---|---|---|
| Estrutura | Android por módulos, backend, contratos, banco, ferramentas e testes | Compilação integral e CI executada no ambiente de destino |
| Mural | Cartões, temas e lógica local 7 → 14 → 21 | Verificação funcional/visual em APK e persistência real do estado |
| Bíblia | Metadados de 66 livros e navegação/leituras programadas | Fonte bíblica integral autorizada, importação e leitura offline real em dispositivo |
| Hinários | Índices previstos para 1.662 hinos, leitor e importação local JSON | **A maioria das letras não está preenchida**; auditar versões e direitos |
| Favoritos e notas | Repositórios Room, histórico, rascunhos e exportação no código | Instrumentados e testes de perda/recuperação em Android |
| Geração | Gemini por adaptador no servidor, claim/worker, limites e débito idempotente de backend | Validar chave/modelo real, custos, recuperação no cliente e observabilidade |
| Créditos e compras | Pacotes, ledger e checkout/consulta previstos no backend | Corrigir reconciliação de estorno, validar SumUp em sandbox e políticas da loja |
| Segurança | Autenticação Google prevista, HTTPS, controles antiabuso, revisão estática | Testes externos, dependências/CVEs, troca de conta e ambientes reais |
| Documentação | OpenAPI, planejamento, termos, scripts de transferência | Revalidar igualdade OpenAPI no ambiente local e DTOs Android |
| Orquestração | Prompts e ponte experimental Codex CLI | Executar e autenticar CLI no Linux; não confundir com controle da janela da extensão |

**Evidências anteriores, não garantias do workspace atual:** a entrega local V2.5.1 relatou **153 testes Python aprovados, 6 ignorados** e **4 verificações Kotlin/JVM**, com **88% de cobertura Python** na rodada instrumentada V2.4. No computador do mantenedor, o Antigravity relatou **129 aprovados, 7 ignorados, 1 falha de OpenAPI e 1 erro de coleta por Python 3.10**. Ambos os resultados devem ser reconciliados com ambientes e dependências padronizados; não declarar a suíte verde até a nova execução completa.

As capturas anteriores são da **prévia HTML no Chromium**, e não do aplicativo Android nativo. O HTML não deve substituir um APK no processo de homologação nem ser publicado por engano.

## 3. Telas e experiência do usuário

O produto tem **seis telas funcionais no escopo**, porém **cinco destinos principais de navegação**; **Leitura** é contextual. A tela **Termos e Direitos Autorais** é adicional/contextual, **não uma sétima aba fixa**.

### 3.1 Início — mural de inspiração

- Apresentar **7 cartões bíblicos/inspiracionais** inicialmente, com temas: **Esperança, Gratidão, Coragem, Paz e Descanso, Perseverança**.
- A ação **Gerar novos** aumenta o conjunto de cartões bíblicos de **7 → 14 → 21**, sem cobrar créditos pela progressão local já aprovada.
- Exibir **3 cartões editoriais de hinos fixos na Home**, um de cada hinário. Contagem total dos cartões: **10 → 17 → 24**.
- Os três cartões de hinos na Home são destaques editoriais, não geradores de áudio ou de reflexões específicas sobre o hino.
- Permitir consultar, compartilhar quando juridicamente permitido e favoritar conteúdo. Não inventar citações, autores nem referências bíblicas.
- Atualizar gratuitamente a inspiração diária ao reabrir em uma nova data civil local; não consumir crédito, inclusive com saldo zero.
- Exibir conteúdo offline em estados sem conectividade. Indicar claramente quando um recurso adicional depende de rede.
- Manter o **saldo de créditos discretamente abaixo dos ícones de sair e de três pontos**, sem criar uma tela de carteira chamativa.
- Mostrar o modal de compra **somente ao tentar solicitar uma geração adicional sem créditos**; não mostrar um modal de compra por rotina nem na simples abertura do aplicativo.

### 3.2 Bíblia — navegação e leitura contínua

- Escopo canônico atual: **66 livros**, 1.189 capítulos, com referência e versificação conforme a edição legalmente adotada.
- Lista de livros **sem número de capítulos ao lado do nome**.
- Fluxo: **livros → capítulos → versículos → leitura**; ao escolher um livro, esconder a lista de livros e mostrar seus capítulos; permitir voltar entre níveis.
- Ao tocar um capítulo, mostrar seletor de versículos; a leitura deve começar no **versículo escolhido**.
- Rolagem contínua entre capítulos, com **separador discreto**. Ao chegar ao fim de um capítulo, continuar pelo seguinte, e depois pelo próximo livro, sem interromper a experiência.
- Favoritar referências/versículos; manter títulos, numeração e estado de carregamento corretos.
- A leitura integral offline exige uma **versão portuguesa redistribuível**. A base numérica de capítulos/versículos não equivale a texto bíblico completo e pode divergir em versificação entre edições.
- Disponibilizar ajuste de tamanho da fonte, tratamento de capítulos vazios e recuperação de posição de leitura.

### 3.3 Hinários — catálogo completo com letras

| Hinário | Hinos indexados | Observação |
|---|---:|---|
| **Harpa Cristã** | **640** | Numeração oficial |
| **Cantor Cristão** | **581** | Numeração oficial |
| **Hinário para o Culto Cristão (HCC)** | **441** | Preservar lacunas da numeração: outros 172 itens são leituras, não hinos |
| **Total** | **1.662** | Catálogo pretendido; **não** são 1.662 letras já preenchidas |

- Buscar e filtrar por hinário, **número ou título**; exibir todos os registros do índice aprovado.
- Ao abrir um hino, apresentar **número, título, letra integral quando disponível/licenciada, estrofes, quebras de linha e créditos verificados** (autor, tradutor, adaptador etc.).
- Dar suporte a textos longos com rolagem e fonte confortável; permitir favoritar.
- **Não** adicionar reprodução de áudio, partituras, cifras ou arranjos à página dos hinos; o foco são **letras**.
- Permitir **importação local de letras JSON pelo seletor Android**, em armazenamento privado, com validação de tamanho, UTF-8, duplicidade, número e correspondência do catálogo. Importações locais **não** devem ser enviadas ao backend ou ao Gemini.
- O código já suporta o carregamento, mas **a maior parte do acervo textual continua pendente**. Não substituir letras ausentes por textos fabricados nem afirmar acervo completo.
- Diferenciar letras que podem ser **distribuídas no APK/servidor** de arquivos particulares importados pelo usuário; nenhuma importação privada concede automaticamente licença de redistribuição.

### 3.4 Leitura — tela contextual

- Exibir o texto bíblico na referência selecionada ou o hino escolhido, em uma superfície de leitura sem distrações.
- Diferenciar visualmente referência/capítulo e estrofes. Respeitar quebra de linha, orientação de tela, tamanho de fonte e tema.
- Permitir voltar ao livro/capítulo/hinário de origem sem perder o contexto.
- Não depender da geração de IA para ler conteúdo já existente no aparelho.

### 3.5 Favoritos

- Salvar e remover favoritos de passagens, hinos e conteúdos contemplados pelo domínio.
- Funcionar localmente com **Room/SQLite**; evitar duplicatas e estados inconsistentes.
- Mostrar lista vazia e mensagens de erro em pt-BR; abrir o item referenciado corretamente.
- Não presumir sincronização automática em nuvem: esse comportamento ainda depende de decisão e implementação específicas.

### 3.6 Anotações

- Criar, editar, consultar e excluir logicamente anotações no dispositivo, usando **Room/SQLite**.
- **Autossalvar** ao terminar edição, alternar anotação, trocar de tela ou sair do editor, sem exigir um botão manual de salvar.
- Preservar **histórico/versionamento de edições** e recuperação de rascunho; jamais sobrescrever uma versão anterior sem registro.
- Exportar anotações para arquivo local via seletor do sistema; não enviar notas privadas à IA por padrão.
- Validar criação rápida, alteração sucessiva, rotação, queda do processo, alternância rápida e restauração após reinício.
- A existência da implementação no `ViewModel` **não prova** integridade em um aparelho: testes instrumentados ainda são obrigatórios.

### 3.7 Termos de Uso e Direitos Autorais

- Tela contextual acessível por **Mais opções (três pontos)** e por aviso em **Hinários**; retornar à tela anterior sem criar uma nova aba principal.
- Apresentar linguagem clara sobre dados locais, créditos, compras, licenças de conteúdo, exceções legais e como reportar um problema de direitos.
- Esclarecer que **uso gratuito/religioso não autoriza automaticamente a reprodução integral de obras protegidas** e que os termos não substituem autorização legal.
- As versões completas de Termos e Política de Privacidade devem passar por revisão específica antes do lançamento.

### 3.8 Estados de interface e acessibilidade

Prever **carregando, vazio, indisponível, offline, autenticação necessária, sem saldo, erro, sucesso e restauração** em todas as jornadas aplicáveis. Garantir cores legíveis, alvos de toque adequados, ausência de sobreposição, navegação por leitor de tela (TalkBack), tamanhos dinâmicos de fonte e estabilidade em rotação e tamanhos diversos. Manter o tema **claro como padrão inicial** e permitir seleção posterior.

## 4. Regras de negócio e fluxos

### 4.1 Inspiração diária gratuita

1. Ao abrir/reabrir em outra data, consultar ou preparar a inspiração do dia.
2. Considerar data civil e fuso configurável (base de desenvolvimento: `America/Manaus`), sem consumir créditos.
3. Caso não haja rede, usar seleção editorial local apropriada; não bloquear a abertura do aplicativo.
4. Garantir consistência diária por identidade/dispositivo, conforme o contrato definitivo; evitar chamadas pagas repetidas inadvertidas.
5. **A extensão da geração diária para utilizar Gemini** deve manter esse fluxo **100% gratuito para o usuário**, cotas próprias e fallback local. O código atual prioriza o fluxo local; integração Gemini diária ainda requer implementação/homologação específica.

### 4.2 Geração adicional com Gemini

1. Usuário escolhe o tema e solicita uma reflexão adicional.
2. Se não autenticado, informar necessidade de login; se o saldo for zero, abrir o modal de créditos.
3. Enviar solicitação com **`Idempotency-Key` estável** e conservar o identificador da operação até um estado final.
4. Backend valida identidade, limite de uso, crédito disponível, tema e transição de estado; reserva o crédito de modo transacional.
5. O backend chama o **Gemini API** por configuração privada. Deve aceitar apenas conteúdo útil em **pt-BR**, estruturado e com referência válida.
6. Cobrar **exatamente 1 crédito** somente quando a geração for validada/concluída. Falha, timeout ou resposta inválida não devem efetivar débito.
7. Requisições duplicadas, perda da resposta, reinício, polling e múltiplas instâncias devem consultar/reutilizar **a mesma operação**, sem novo débito e sem nova chamada desnecessária ao modelo.
8. Exibir mensagem clara, permitir recuperação e atualizar saldo somente após confirmação do servidor.

**Atenção:** o Codex identificou que a versão Android anterior gerava um novo UUID a cada tentativa (`PortalViewModel.kt`) e podia descartar o identificador após erro de rede (`InspiracoesRemotas.kt`). A idempotência **do backend isoladamente não corrige essa falha do cliente**. É uma pendência prioritária de implementação e teste E2E.

### 4.3 Créditos e preços aprovados

O preço unitário de **R$ 0,75** é apenas referência nominal; **não** recalcular o preço de cada pacote a partir dele.

| Produto de API | Créditos | Preço fixo | Centavos |
|---|---:|---:|---:|
| `creditos_5` | 5 | **R$ 4,50** | 450 |
| `creditos_15` | 15 | **R$ 11,00** | 1.100 |
| `creditos_30` | 30 | **R$ 24,00** | 2.400 |

- Consultar saldo e movimentações a partir do **ledger no servidor**, por usuário autenticado.
- Não confiar em valores, quantidade de créditos, comprovantes ou estados `PAID` enviados pelo aparelho.
- Priorizar **SumUp Empresarial**; manter **PayPal** somente como alternativa futura se compatível. Avaliar também as políticas de pagamentos por bens digitais da loja de distribuição antes de ativar qualquer meio externo.
- Checkout, consulta de status, crédito concedido, retentativa e identificação do recebedor devem ser idempotentes e auditáveis.
- **Reembolso/estorno/chargeback:** exigir reconciliação posterior mesmo após compra `VERIFIED`, com lançamento compensatório único no ledger e política definida para saldo já utilizado. A análise do Codex encontrou esse fluxo ausente.
- Uma compra não pode ser validada apenas pelo retorno do navegador ou por informação fornecida pelo cliente.
- **Sem tela de carteira própria**; mostrar saldo discreto no cabeçalho e exibir a compra por modal somente quando necessária.

### 4.4 Identidade e troca de contas

- Login Google previsto para operações remotas, com verificação **do ID Token no servidor** (issuer, audiência, assinatura e validade), nunca aceitação de um identificador arbitrário do cliente.
- Leitura local, favoritos e anotações não devem exigir autenticação quando seu uso for offline.
- Na saída/troca de conta, limpar saldo, geração adicional, estados de checkout, operação pendente de exibição e qualquer dado remoto vinculado à conta anterior.
- Respostas assíncronas originadas de uma sessão anterior **não podem** atualizar a interface da nova sessão.
- A política de recuperação de créditos entre dispositivos depende de identidade e ledger no servidor; não prometer sincronização de notas sem implementação própria.

## 5. Arquitetura e tecnologias

A arquitetura busca **POO, separação por responsabilidades, contratos claros, API HTTP/CRUD e normalização de dados**.

```text
Android (Kotlin + Jetpack Compose + Material 3)
  ├── app/: UI, navegação, estados e ViewModels (MVVM)
  ├── domain/: modelos, regras e interfaces independentes
  └── data/: Room/SQLite, Retrofit/HTTPS, repositórios e importação
              │
              │ HTTPS / JSON / Google ID Token / Idempotency-Key
              ▼
Backend (Python 3.11+ / FastAPI / Pydantic)
  ├── autenticação, contratos, validações e limites
  ├── domínio: inspiração, operações, saldos, compras e ledger
  ├── SQLAlchemy + Alembic → PostgreSQL (produção planejada)
  ├── worker e recuperação de operações pendentes
  ├── adaptador Gemini API (geração, somente servidor)
  └── adaptador SumUp sandbox (checkout/verificação, somente servidor)
```

**Tecnologias por camada:**

| Camada | Tecnologias e diretrizes |
|---|---|
| Android | Kotlin, Jetpack Compose, Material 3, MVVM, Clean Architecture, Hilt, Coroutines/Flow |
| Dados Android | Room/SQLite com migrações, Retrofit/HTTPS e serialização de DTOs |
| Backend | Python **3.11+**, FastAPI, Pydantic, SQLAlchemy, Alembic, Uvicorn |
| Persistência servidor | PostgreSQL planejado para homologação/produção; SQLite somente em testes locais adequados |
| IA | Google Gemini via backend, modelo configurável, saída validada e quotas |
| Pagamentos | SumUp sandbox (prioridade), PayPal como possível alternativa futura |
| Qualidade | pytest, testes Kotlin/JVM, Android instrumentados, integração HTTP, E2E, CI e auditoria |

### Estrutura atual do workspace

```text
projeto/
├── android/                # app, domain, data e projeto Gradle
├── backend/                # FastAPI, migrations, worker e testes
├── contracts/openapi.yaml  # API versionada
├── database/               # esquemas de referência
├── docs/                   # decisões, termos, rastreabilidade e testes
├── ferramentas/            # importação, validação e filtro de conteúdo
└── tests/                  # testes de estrutura, contratos e Kotlin/JVM

AGENTS.md
PLANO_EXECUCAO_AUTONOMA.md
passos/                  # gates executáveis de diagnóstico e validação
scripts/                 # auditoria, backend, Gradle, emulador e CLI Codex
docs/                    # auditoria, planos e transferência aos agentes
```

A pasta de dados reservados **não precisa** constar na distribuição. Segredos, chaves, dumps, letras protegidas e previews devem permanecer fora de commits e pacotes públicos.

## 6. Contratos HTTP, persistência e integrações

### 6.1 Endpoints atualmente definidos

O backend V2.4 disponibiliza **oito rotas** em `backend/app/main.py`:

| Método | Rota | Objetivo |
|---|---|---|
| `GET` | `/v1/wallet` | Saldo de créditos do usuário |
| `GET` | `/v1/wallet/transactions` | Extrato paginado do ledger |
| `POST` | `/v1/daily/refresh` | Inspiração diária sem débito |
| `POST` | `/v1/generations/extra` | Solicitar geração adicional com chave idempotente |
| `GET` | `/v1/generations/{generation_id}` | Consultar estado da geração |
| `GET` | `/v1/purchases/packages` | Obter pacotes e preços controlados pelo servidor |
| `POST` | `/v1/purchases/checkout` | Criar checkout controlado no servidor |
| `POST` | `/v1/purchases/verify` | Verificar compra pela integração do servidor |

**Contratos:** `contracts/openapi.yaml` é o artefato de referência versionado; compará-lo ao `app.openapi()` efetivamente gerado. Ao alterar rotas/DTOs, atualizar OpenAPI, Pydantic, interfaces Retrofit, testes e documentação **na mesma mudança**. Erros de API devem ter envelope tipado (`code`, `message`, `request_id`) e nunca depender da busca de palavras no corpo bruto. Em especial, `INSUFFICIENT_CREDITS` deve ser interpretado pelo **campo `code`**, separado de `CONFLICT`.

**Problema recente:** no Linux do mantenedor, houve uma divergência entre o OpenAPI gerado e o YAML, apesar de passar em um ambiente anterior. Investigar o *diff efetivo*, padronizar Python/FastAPI/Pydantic e revisar modelos; **não sobrescrever o YAML automaticamente para fazer o teste passar**.

### 6.2 Bancos e transações

- **Room/SQLite no Android:** anotações, histórico/versionamento, favoritos, metadados/índices e recursos offline, com migração sem perda destrutiva.
- **PostgreSQL no backend:** identidade, geração, reserva, saldo, ledger, pedidos, pagamentos, idempotência e auditoria. Proibir alteração de saldo sem lançamento correspondente.
- **Alembic:** migrações versionadas e reversíveis quando viável; executar em banco de testes limpo antes de qualquer ambiente real.
- **Concorrência:** fazer reserva/claim atômico; executar no máximo um processamento por operação; recuperar tarefas interrompidas sem dupla cobrança.
- **Integridade:** usar centavos inteiros para moeda, transações, índices/constraints e segregação estrita por identidade.

### 6.3 Gemini e configuração segura

O Gemini é o provedor previsto para o gerador. Habilitar somente no **backend**, com credenciais em variáveis de ambiente ou secret manager; nunca enviar chave para o Android, GitHub, Codex em prompts ou logs.

Exemplo de **nomes** de configuração, sem valores sensíveis:

```dotenv
APP_ENV=development
PROVIDER_MODE=disabled
GEMINI_MODEL=
BILLING_MODE=disabled
GOOGLE_CLIENT_ID=
PRODUCT_TIMEZONE=America/Manaus
# GEMINI_API_KEY: fornecer por variável de ambiente/secret manager
# DATABASE_URL: banco do ambiente configurado fora do repositório
```

Ativar `PROVIDER_MODE=gemini` somente após corrigir os riscos de cliente/quotas, configurar um modelo realmente habilitado e obter autorização para realizar uma chamada de homologação controlada. Limitar custo/tokens, aplicar timeout, registrar métricas sem conteúdo sensível e usar fallback em pt-BR. O uso de uma chave **Google AI Studio** serve à geração pelo backend e **não** autentica o Codex.

### 6.4 Pagamentos e políticas de distribuição

`BILLING_MODE=disabled` deve ser o padrão. Testar checkout, estado aprovado, pagamento pendente, duplicidade, estorno e chargeback em **sandbox**, jamais executar pagamentos reais como teste. Confirmar compatibilidade da modalidade de cobrança com as políticas da loja Android antes de qualquer ativação comercial.

## 7. Conteúdo, direitos autorais e privacidade

### 7.1 Bíblia

A aplicação pretende oferecer leitura integral em português e offline, mas o **acervo textual não é incluído como completo na base atual**. A fonte deve permitir redistribuição no aplicativo, com atribuição exigida e versão/edição verificável. Não confundir contagens de versículos (metadados) com a licença do texto bíblico.

### 7.2 Hinários

O objetivo editorial é ter todas as **1.662 letras** correspondentes aos índices, mas a implementação técnica de uma tela de letras **não representa o preenchimento de todo o catálogo**. A publicação de uma letra depende da versão efetiva: obra em domínio público comprovado, licença que permita reprodução digital ou titularidade válida do projeto. Traduções e adaptações podem ter proteção própria. A gratuidade ou finalidade religiosa, isoladamente, **não libera** a distribuição de letras protegidas.

Manter **manifesto de direitos por versão**: hinário, número, título, edição, texto específico, fonte, autor(es), tradutor/adaptador, evidência de direitos, situação jurídica, revisor e data. O filtro editorial em `ferramentas/filtrar_licencas_publicacao.py` deve excluir itens pendentes ou marcados como não publicáveis; o filtro **não substitui avaliação jurídica humana**.

Permitir importação de arquivo do próprio leitor para armazenamento privado, sem upload ao servidor; não prometer que qualquer origem de arquivo é automaticamente lícita. Manter os créditos autorais conhecidos.

**Referência legal para consulta:** [Lei nº 9.610/1998 (texto atualizado)](https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html). Uma revisão jurídica específica deve preceder a distribuição pública do acervo.

### 7.3 Privacidade

- Notas e favoritos ficam no aparelho por padrão. Não enviar notas para o Gemini automaticamente.
- Não registrar ID tokens, API keys, prompts privados, dados pessoais, identificadores de pagamento ou dados bancários em logs acessíveis.
- Descrever política de privacidade, retenção, exclusão de dados, responsável pelo tratamento e canais de contato **antes de lançar**; não inventar esses dados neste README.
- A limpeza de sessão deve isolar dados remotos de contas diferentes no mesmo aparelho.
- Os Termos devem distinguir conteúdo distribuído pelo app, importações privadas, pagamentos e licença do software.

## 8. Segurança e vulnerabilidades em aberto

**Não presumir que os 153 testes históricos ou um scanner de segredos provem segurança em produção.** A revisão independente do Codex identificou **quatro falhas concretas**, a corrigir com testes que primeiro reproduzam o problema e depois confirmem a resolução:

| Prioridade | Falha apontada | Correção/aceite exigido |
|---|---|---|
| **Alta** | Cliente Android recria `Idempotency-Key` após falha de rede | Persistir operação/chave até estado final; teste de perda de resposta com **um único débito** |
| **Alta** | Compra `VERIFIED` não é reconsultada para reembolso posterior | Conciliação de reembolso/chargeback e lançamento compensatório idempotente, inclusive após gasto parcial |
| **Média** | Logout preserva geração/checkout e permite callback de sessão antiga | Limpar estados por conta e descartar respostas de sessão diferente; teste de troca de usuário |
| **Média** | Erro 409 interpretado por busca de texto | Desserializar `ApiError` e comparar `code`; distinguir saldo insuficiente de conflito real |

**Riscos adicionais/condições de homologação:**

- Comparação OpenAPI divergente no ambiente do Antigravity; diferenças Python 3.10/3.11+, FastAPI/Pydantic e teste `tomllib` devem ser resolvidas.
- Gradle Wrapper JAR e SDK Platform 36 relatados como ausentes na máquina do mantenedor; Android ainda sem APK instrumentado validado.
- PostgreSQL, autenticação Google, Gemini e SumUp **reais/sandbox oficial** ainda não homologados end-to-end.
- Rastrear CVEs de dependências, revisar logs/segredos/histórico Git, testar autorização por identidade (IDOR), abuso de rate limits e concorrência PostgreSQL real.
- O claim no banco e o limite por usuário foram exercitados com simuladores locais, mas necessitam teste distribuído/observabilidade em produção.
- Não habilitar **Gemini real** antes de resolver deduplicação no Android e estabelecer teto de uso.
- Para segredos: `.env` real, certificados, keystores, dumps, dados pessoais e chaves de API nunca devem entrar no ZIP público nem em PRs.

## 9. Testes e homologação

### 9.1 Níveis obrigatórios

| Tipo | Objetivo mínimo |
|---|---|
| **Unitários** | Regras de preços, créditos, DTOs, metadados bíblicos, filtros, importação e estados |
| **Funcionais** | Contratos e erros HTTP, pt-BR, 7→14→21, modal, navegação e notas |
| **Integração** | FastAPI+PostgreSQL, migrations Alembic, Room real, autenticação, Gemini/SumUp simulados |
| **E2E backend** | Conta → checkout sandbox → confirmação → saldo → geração → débito → consulta, com concorrência |
| **E2E Android** | Login, leitura offline, seleção bíblica, notas, favoritos, compras sandbox, troca de conta e falhas de rede |
| **Segurança** | IDOR, rate limits, injeção, duplicidade, estornos, dados sensíveis, CVEs e análise estática |
| **Acessibilidade/UI** | TalkBack, contraste, rotação, teclado, textos grandes, aparelho/tablet e modo offline |

### 9.2 Situação das evidências

- **Histórico local V2.5.1:** 153 testes Python aprovados, 6 ignorados; 4 verificações Kotlin/JVM. É uma linha de base, **não** um certificado de aprovação no seu computador.
- **Relatório do Antigravity no Linux:** 129 aprovados, 7 ignorados, 1 falha e 1 erro de coleta no ambiente inicial. É necessário corrigir e repetir **sem** esconder falhas/alterar asserções para obter verde artificial.
- **Prévia web Chromium:** aprovada nos cenários documentados, mas **não equivale a teste Compose/Room Android**.
- **Android SDK/emulador:** compilação, instrumentados, Room e screenshots reais de APK permanecem pendentes na evidência disponível.
- Cada gate deve registrar versão de Java, Python, Gradle, SDK, FastAPI/Pydantic, comandos, resultados, logs e diffs.

### 9.3 Critério para afirmar “concluído”

Só marcar um requisito como **APROVADO** após evidência executável no ambiente correspondente. Usar os estados `APROVADO`, `FALHOU`, `BLOQUEADO`, `NÃO EXECUTADO` e `PENDENTE DE CONTEÚDO/LICENÇA`. Guardar relatórios locais e não publicar dados sensíveis.

## 10. Orquestração Antigravity + Codex

**Responsabilidades:**

- **Antigravity:** agente principal/orquestrador. Lê os arquivos do workspace, planeja, executa comandos, modifica código, reproduz falhas, instala dependências permitidas, compila o Android e controla os gates.
- **Codex:** revisor técnico independente. Deve receber **tarefas concretas** com arquivos, cenário e critério de aceite; revisar segurança, contratos, alterações e testes. Pode propor patches em cópia isolada.
- **Supervisor de qualidade (opcional):** avalia evidências/ordem dos gates, sem alterar código; nunca declara sucesso sem ver log e artefato.
- **Mantenedor:** aprova operações sensíveis, custos, credenciais, publicação e merge final. Não deve ser operador manual do terminal para correções rotineiras.

### Delegação automatizada ao Codex

A ponte complementar V2.5.2 fornece `scripts/codex_bridge.py` para acionar **Codex CLI (`codex exec`)** no mesmo computador. A extensão visual do Codex e a CLI **não são a mesma interface**; a ponte não clica no chat da extensão, nem garante que a CLI esteja instalada/autenticada. O Antigravity deve verificar isso antes de declarar delegação funcionando.

- Modo **revisar**: leitura, evidências e parecer sem alteração do código original.
- Modo **implementar**: tarefa em cópia isolada, retorno de patch; Antigravity revisa, aplica conscientemente e testa no projeto principal.
- Não editar simultaneamente os mesmos arquivos em agentes distintos.
- Registrar tarefa, resultado, diff, testes e decisão. Não aceitar autodeclarações vagas como “corrigido”.

**Ciclo:** inventário → teste que demonstra falha → delegação e correção → revisão independente → regressão → gate de aceite → próxima tarefa. Não parar após apresentar inventário nem pedir aprovação a cada instalação/ajuste rotineiro; pedir autorização apenas para privilégios administrativos, pagamentos, gastos, acesso a segredos, mudanças destrutivas, push, merge ou deploy.

**Instruções:** [`AGENTS.md`](AGENTS.md), [`PLANO_EXECUCAO_AUTONOMA.md`](PLANO_EXECUCAO_AUTONOMA.md), [`COORDENACAO_ANTIGRAVITY_CODEX.md`](COORDENACAO_ANTIGRAVITY_CODEX.md), [`docs/GUIA_ORQUESTRACAO_AUTOMATICA.md`](docs/GUIA_ORQUESTRACAO_AUTOMATICA.md) **se a atualização V2.5.2 foi aplicada**. Não presumir que a última referência existe sem conferir.

## 11. Ambiente de execução

> **Para os agentes executarem** — o usuário não precisa reproduzir todos os comandos manualmente. Preferir ambiente virtual isolado e ações idempotentes.

### Requisitos

- Linux com terminal, Git e ferramentas oficiais do Android Studio.
- **Python 3.11 ou superior**, Java/JDK compatível com Android Gradle Plugin, Android SDK Platform **36**, ADB, emulador, Gradle Wrapper verificável e acesso a dependências.
- Banco PostgreSQL em container/teste para homologação; credenciais de Gemini, Google e SumUp separadas por ambiente.
- Codex CLI instalado e autenticado **somente** se a delegação automática for habilitada.

### Sequência inicial do orquestrador

Na **raiz do workspace**, executar os scripts existentes, corrigindo falhas e avançando por gates:

```bash
bash passos/00_verificar_pacote.sh
bash scripts/configurar_backend_autonomo.sh
bash passos/01_testes_locais.sh
bash passos/02_diagnosticar_android.sh
bash passos/03_preparar_e_compilar_android.sh
bash passos/04_testar_emulador_android.sh
bash passos/05_auditar_publicacao.sh
```

**Não** executar publicação, pagamentos reais ou uso de chaves externas só porque os scripts passaram. O script de integridade com manifesto deve ser rodado **antes** de modificar arquivos; após esta atualização de README, um manifesto antigo pode detectar mudança legítima, não corrupção. Não regenerar hashes automaticamente antes de registrar a alteração e sua origem.

**Backend (execução direcionada pelo agente):** em `projeto/backend`, selecionar Python 3.11+, criar venv próprio, instalar editable com `pip install -e . -r requirements-dev.txt` (o `pyproject.toml` foi corrigido para incluir apenas `app*`) e executar testes. Se `tomllib` falhar, conferir versão do Python em vez de mudar o teste para mascarar o requisito.

**Android:** abrir `projeto/android` no Android Studio/Antigravity; configurar SDK 36, toolchain e wrapper oficial. Compilar `assembleDebug`, executar `connectedAndroidTest`, testar dados/segredos e capturar screenshots via ADB **do APK instalado**.

### Configurações e proteção do ambiente

- `.env.example` pode ser versionado; `.env` com credenciais não.
- Usar banco de homologação e SumUp sandbox para transações simuladas; não pagar com cartão real.
- SDK/Gradle devem vir de fontes oficiais; instalações globais com `sudo` precisam de autorização explícita.
- O agente deve usar ferramentas e permissões reais disponíveis; um prompt não lhe concede capacidade de clicar na extensão Codex se não houver API/CLI.

## 12. Plano de desenvolvimento e GitHub

### Repositório e estado de publicação

Repositório público: **[`beh-S4nt05/portal-das-palavras`](https://github.com/beh-S4nt05/portal-das-palavras)**. O histórico informado até esta consolidação inclui **PR #1 de documentação em rascunho**, com 11 commits, sem merge à `main`. **Esta atualização do README é local; não faz push nem merge automaticamente.** Antes de criar branches, o agente deve conferir `git status`, remoto, branch base e mudanças existentes.

**Política de commits:** usar o padrão de commits semânticos do projeto [iuricode/padroes-de-commits](https://github.com/iuricode/padroes-de-commits) (`:emoji: tipo(escopo): descrição`), **uma alteração coesa ou um arquivo por commit**, mensagem de **uma linha com até 100 caracteres**. Priorizar branches pequenas e PRs em rascunho revisáveis, evitando commits monolíticos.

**Ordem de implementação/publicação definida pelo projeto:**

| Sequência | Fase/PR | Requisito de saída |
|---|---|---|
| **01** | Documentação e decisões | SDD, arquitetura, contratos e escopo aprovados |
| **02** | Backend estrutural | Configuração, identidade, segurança, FastAPI testados |
| **03** | Regras de negócio | Inspiração diária, créditos, idempotência, estados e quotas |
| **04** | Persistência | PostgreSQL, Room, migrações e integridade validadas |
| **05** | Contratos e integração entre camadas | OpenAPI, Retrofit, DTOs e testes cruzados sincronizados |
| **06** | Serviços externos | Gemini e SumUp em sandbox, reconciliação e custo controlado |
| **07** | Dados e experiência Android | Navegação, seis telas, offline, leitor, notas e favoritos |
| **08** | Qualidade/homologação | Unitários, integração, E2E, instrumentados, acessibilidade, segurança |
| **09** | Revisão e publicação | Aprovação do mantenedor, PRs sequenciais, merge autorizado |

Testes são obrigatórios **em todas** as fases, não somente na fase 08. Se o PR inicial ainda não foi aprovado, preferir PRs empilhados e rebase controlado, nunca merge automático na `main`.

**Proibido publicar:** chaves/API tokens, `.env` real, bancos de dados e dumps, certificados, credenciais de pagamento, acervos ou letras sem licença, prompts privados, ZIPs internos, APKs de teste, previews e screenshots sem autorização expressa.

## 13. Critérios de aceite e pendências

### Checklist funcional do produto

- [ ] APK Android compila, instala e abre em emulador/dispositivo real.
- [ ] As cinco abas principais e a tela contextual de leitura funcionam sem perder estado.
- [ ] Tema inicial claro, opção de tema escuro, identidade verde e layouts responsivos.
- [ ] Home apresenta 7/14/21 cartões bíblicos e 3 destaques de hinos fixos (10/17/24 no total).
- [ ] Inspiração diária gratuita muda com a data, funciona offline e não consome créditos.
- [ ] Gemini gera reflexões em pt-BR com referências válidas; falhas não debitam créditos.
- [x] Repetir solicitação após perda de resposta não gera nova cobrança nem geração duplicada.
- [ ] Saldo no cabeçalho, modal apenas na solicitação extra sem créditos, preços 5/15/30 corretos.
- [ ] Checkout sandbox, verificação no servidor, estorno/chargeback e reconciliação idempotente validados.
- [ ] Login, saída e troca de contas isolam completamente operações e dados remotos.
- [ ] Bíblia: livro → capítulo → versículo → leitura contínua, sem contagem lateral nos livros.
- [ ] Texto bíblico integral offline com edição e licença aprovadas.
- [ ] Índices dos três hinários íntegros (640, 581, 441), busca por número/título e leitura longa.
- [ ] Letras completas disponíveis para **todas as versões legalmente publicáveis**, com atribuição e auditoria individual; faltantes identificadas sem falsificação.
- [ ] Favoritos persistem e notas salvam/recuperam rascunhos, histórico e exportação após reinício.
- [ ] Tela Termos/Direitos acessível pelo menu e Hinários, com revisão jurídica.
- [ ] Acessibilidade, estados vazios/erro/offline e pt-BR integral verificados em dispositivo.

### Checklist técnico e operacional

- [ ] Python 3.11+, dependências e `pip install -e .` funcionam no Linux do mantenedor.
- [x] OpenAPI versionado é igual ao gerado pelo FastAPI, sem quebrar DTOs Retrofit.
- [ ] Correções dos **quatro achados do Codex** demonstradas por testes de regressão.
- [ ] Testes unitários, integração, E2E e instrumentados aprovados com ambiente registrado.
- [ ] PostgreSQL real, concorrência, migrations e monitoramento homologados.
- [ ] Gemini real configurado de modo seguro e validado com cotas/custos controlados.
- [ ] SumUp em sandbox validada; política da loja e privacidade revisadas.
- [ ] Scanner, análise de dependências, revisão de segredos/histórico e testes de segurança completos.
- [ ] Antigravity e Codex CLI trocam tarefas/relatórios de fato; registros de review são preservados.
- [ ] `git diff --check`, CI, branches e PRs revisados; nenhuma publicação sensível.
- [ ] **Aprovação final expressa do mantenedor** antes de push/merge/deploy/cobrança de produção.

**Definição de pronto:** funcionalidade implementada + teste pertinente executado + evidência registrada + riscos residuais descritos + revisão independente quando crítica. Nenhum teste simulado é descrito como transação real ou APK homologado.

## 14. Documentos complementares

| Documento | Finalidade |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Regras permanentes de execução para agentes |
| [`projeto/docs/DECISOES_VIGENTES.md`](projeto/docs/DECISOES_VIGENTES.md) | Decisões de produto, preços e UX |
| [`projeto/docs/TERMOS_DE_USO_DIREITOS_AUTORAIS_V21.md`](projeto/docs/TERMOS_DE_USO_DIREITOS_AUTORAIS_V21.md) | Texto jurídico editorial de referência |
| [`projeto/docs/MATRIZ_JURIDICA_HINARIOS_V21.md`](projeto/docs/MATRIZ_JURIDICA_HINARIOS_V21.md) | Critérios para cada letra/versão |
| [`projeto/docs/HINARIOS_LETRAS_V20.md`](projeto/docs/HINARIOS_LETRAS_V20.md) | Importação e estado das letras |
| [`projeto/docs/MATRIZ_DE_CONTRATOS.md`](projeto/docs/MATRIZ_DE_CONTRATOS.md) | Contratos e DTOs entre camadas |
| [`projeto/contracts/openapi.yaml`](projeto/contracts/openapi.yaml) | Definição HTTP da API |
| [`docs/02-AUDITORIA_SEGURANCA.md`](docs/02-AUDITORIA_SEGURANCA.md) | Riscos, provas e plano defensivo |
| [`docs/08-CORRECOES_EXECUTADAS_V24.md`](docs/08-CORRECOES_EXECUTADAS_V24.md) | Evidências anteriores de correções |
| [`PLANO_EXECUCAO_AUTONOMA.md`](PLANO_EXECUCAO_AUTONOMA.md) | Gates e responsabilidades do Antigravity |
| [`COORDENACAO_ANTIGRAVITY_CODEX.md`](COORDENACAO_ANTIGRAVITY_CODEX.md) | Colaboração e revisão independente |
| [`docs/GUIA_ORQUESTRACAO_AUTOMATICA.md`](docs/GUIA_ORQUESTRACAO_AUTOMATICA.md) | Ponte Codex CLI — disponível apenas após aplicar V2.5.2 |

---

### Observações finais de manutenção

1. **Não descartar funcionalidades aprovadas** ao corrigir bugs. Revalidar os fluxos afetados após cada alteração.
2. **Este README não comprova implementação integral**: separar sempre especificação, código, teste local, teste Android e homologação externa.
3. Novas decisões do mantenedor devem ser registradas em `DECISOES_VIGENTES.md`, refletidas aqui e vinculadas a testes/PRs.
4. Não alterar o histórico Git nem publicar automaticamente. Atualizações do README podem ser aplicadas isoladamente sobre o workspace já editado, sem sobrescrever arquivos de código.

**Portal das Palavras — documentação consolidada para revisão final, Antigravity, Codex e futura integração GitHub.**
