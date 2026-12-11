# Guia final — passagem ao Antigravity (sem refazer o backend)

## Antes de abrir

1. Extraia o ZIP em um diretório próprio e faça backup do conteúdo de trabalho existente.
2. Abra **a pasta raiz extraída**, não apenas `projeto/android`, como workspace do Antigravity.
3. Leia `AGENTS.md`, `docs/08-CORRECOES_EXECUTADAS_V24.md`, `projeto/docs/DECISOES_VIGENTES.md` e `projeto/contracts/openapi.yaml`.
4. Não envie chaves de Gemini, SumUp, tokens, arquivos com anotações ou letras protegidas a prompts de IA.
5. Não faça push/merge automáticos. O PR #1 da documentação continua em rascunho.

## A primeira execução no computador Linux

```bash
bash scripts/validar_handoff.sh
bash scripts/diagnostico.sh
bash scripts/preparar_gradle.sh
bash scripts/compilar_android.sh
```

Se o SDK 36, Gradle, emulador ou internet para dependências estiverem ausentes, instale-os pelo Android Studio antes de declarar build validado.

## Testes Android e capturas REAIS

```bash
bash scripts/testar_instrumentados.sh
bash scripts/capturar_android.sh --instalar
```

Faça screenshots via ADB com APK nativo em execução. A prévia HTML histórica não prova comportamento de Compose/Room.

## PostgreSQL local de homologação

```bash
cd projeto/backend
docker compose -f compose.qa.yml up -d
# Use credenciais e URL de teste somente nesta máquina, sem versionar .env real.
# Configure DATABASE_URL externamente e rode:
python -m alembic upgrade head
```

O contêiner usa dados temporários descartáveis. Não apontar banco de produção para esses comandos.

## Chave Gemini e SumUp

- Configure no servidor por variáveis de ambiente/gerenciador de segredos, não no APK.
- Selecione `GEMINI_MODEL` usando o nome confirmado na sua conta Google AI Studio. O código não inventa um modelo padrão.
- Primeiro execute testes de IA com contas de teste e teto de gastos; depois teste SumUp sandbox com recebedor, valores e referência.
- Não habilite cobrança real ou publicação na loja antes da revisão de pagamentos digitais exigida pela plataforma.

## Tarefas que ainda exigem Antigravity/Android Studio

1. Rodar Gradle e corrigir erros nativos reais, se houver, com testes por arquivo.
2. Executar e corrigir testes instrumentados de notas, Room, navegação, rotação e permissões de arquivos.
3. Testar migrações e concorrência sob PostgreSQL real e supervisor de worker.
4. Ligar login Google, Gemini e SumUp sandbox em ambiente seguro de homologação, com métricas e credenciais fora do Git.
5. Capturar APK nativo e revisar todas as seis telas, diálogo de créditos e Termos.
6. Realizar revisão humana de fontes/versões bíblicas e letras; entregar o acervo autorizado.
7. Executar SAST e auditoria online de dependências. Não chamar de homologado até concluir esses itens.

## Condições de publicação

Branches separadas, PRs em rascunho, commits semânticos por arquivo/melhoria de até 100 caracteres. Ordem: base teórica (PR #1) → backend → domínio → persistência → contratos → integrações → dados Android → frontend → homologação. Nunca publicar previews nem bases reservadas. Nenhum merge em `main` sem autorização expressa.
