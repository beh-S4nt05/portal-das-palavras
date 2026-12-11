# Como o Antigravity acessa o Portal das Palavras

**Resposta objetiva:** ele consegue analisar os arquivos do projeto quando você **abre a pasta extraída como workspace** no Antigravity (IDE/Extensão/App). Ele **não** lê automaticamente nossos ZIPs e conversas anteriores sem você disponibilizar os arquivos no workspace.

## Procedimento verificável
1. Baixe o ZIP V2.3 e extraia em `~/Projetos/portal-revisao-v23`.
2. Abra **a pasta raiz extraída**, que contém `AGENTS.md`, `docs/`, `projeto/` e `scripts/`.
3. No painel Antigravity, selecione **Request Review/Ask** para operações sensíveis; não ative execução irrestrita nem acesso irrestrito fora do workspace.
4. Pergunte ao agente: `Qual o conteúdo e as regras do AGENTS.md? Liste as seis telas e os bloqueios SEG-01 a SEG-10 sem editar arquivos.`
5. Confira a resposta. Caso ele não consiga listar o conteúdo, o workspace está incorreto ou as regras não foram carregadas.
6. Solicite inventário de `projeto/backend`, `projeto/android`, `projeto/contracts`, `projeto/tests`, sem copiar a base inteira para o prompt.
7. Cole o prompt em `docs/04-PROMPT_INICIAL.md` e deixe o agente trabalhar **uma tarefa por vez**.

## Importante
- `AGENTS.md` é uma regra **sempre ativa** no Antigravity, conforme documentação oficial, quando colocada na raiz do workspace; portanto não é preciso repetir todo o escopo a cada prompt.
- Os previews da versão V2.2 ficam **fora** desse pacote e fora do Git. Se quiser mostrar o visual ao agente, abra-os apenas como referência local em uma pasta externa **sem autorização para publicação**.
- Os arquivos de acervo protegidos foram removidos. Esse é um controle de segurança/licença, não uma falha de transferência. Algumas telas não terão conteúdo até a importação de dados liberados.
- O Antigravity pode compilar e rodar Android **somente se SDK, Gradle e emulador/dispositivo estiverem instalados e acessíveis**. Peça capturas ADB e logs verificáveis, não imagens simuladas.
- Mesmo que sua chave Gemini esteja pronta, guarde-a em ambiente/gerenciador de segredos **no backend**; nunca cole a chave no chat nem no AGENTS.md.

Documentação oficial: https://antigravity.google/docs/rules/ e https://antigravity.google/docs/permissions?app=antigravity-ide
