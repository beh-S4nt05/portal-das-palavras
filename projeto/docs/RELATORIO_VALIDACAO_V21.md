# Validação V2.1 — Termos, legislação e hinários

Data: 24/11/2026. Entrega **local e revisável**, não enviada ao GitHub.

## Correção funcional

- Tela Compose `TermosDireitosScreen.kt` com resumo claro das categorias legais, consulta à Lei 9.610/1998, tratamento de anotações/importação e aviso sobre créditos.
- Acesso pelo menu de três pontos e pela seção Hinários, com volta à tela anterior.
- Mantidas as seis telas originais e cinco destinos principais de navegação; Termos é contextual.
- Strings em português brasileiro. Declarações não apresentam gratuidade ou caráter religioso como licença.
- O utilitário editorial `filtrar_licencas_publicacao.py` deixa **pendente** e **não publicar** fora do acervo candidato à distribuição.

## Matriz jurídica

- Permitido em princípio: letra exata em domínio público com autores/tradutores conferidos, versão expressamente licenciada, versão própria com direitos comprovados.
- Dependente de análise: excertos necessários em citações de estudo/crítica, exceções específicas do art. 46, obras anônimas e versões derivadas.
- Não distribuir sem licença/base legal: letra integral protegida, tradução moderna protegida, reprodução copiada de site gratuito sem licença.
- O art. 14 oferece uma alternativa: **tradução original** de obra genuinamente em domínio público, sem copiar traduções protegidas de terceiros.

**Atenção:** não foi feita a avaliação jurídica individual de 1.662 versões. Os 1.662 índices não são evidência de domínio público de 1.662 letras. O filtro verifica documentação e não autentica direitos.

## Testes

- Python/SQLite/HTTP: suíte local automatizada executada, com resultado registrado na saída do teste.
- Navegador Chromium: prévia **HTML de apresentação**, renderizada por `set_content`, sem erros JS. Não é captura do app Android.
- Teste instrumental `termosSaoAcessiveisPeloMenu()` criado, porém não executado sem SDK/emulador Android.

## Pendências de lançamento

1. Inspecionar visualmente e compilar Kotlin/Compose no Android Studio.
2. Auditar fontes de cada versão, autoria/tradução, óbito quando aplicável e licença digital.
3. Definir canal real para comunicação de direitos e política de privacidade.
4. Submeter o texto dos Termos a revisão jurídica antes de distribuí-lo a usuários.
5. Usar pipeline de publicação que não inclua conteúdo não aprovado, backups ou chaves.
