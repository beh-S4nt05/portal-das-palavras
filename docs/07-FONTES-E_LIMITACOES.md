# Fontes, estado observado e limites

- Fonte auditada: diretório local `PORTAL_DAS_PALAVRAS_TERMOS_V21/projeto` e prévia V2.2 do navegador.
- Suíte executada neste ambiente em 24/11/2026: **137 testes aprovados, 1 ignorado**, 2 avisos.
- Provas locais: referência bíblica impossível aceita; cartão em inglês aceito pelo filtro atual.
- Repositório público `beh-S4nt05/portal-das-palavras`: `main` sem código do aplicativo; branch de documentação com 11 commits em PR rascunho.
- Não foi testada compilação Android porque falta SDK/Gradle/emulador local. Não foi realizada autenticação com Google, nem consumo de API Gemini ou pagamento com SumUp.
- Verificações de terceiros (CVE/SAST avançado, pen-test externo, compliance financeiro e copyright por versão) continuam pendentes.
- As ferramentas de Antigravity podem ler arquivos de workspace e regras de `AGENTS.md`; confira a configuração do agente e restrinja permissões de terminal, web e acesso a pastas externas.

Referências oficiais:
- Google Antigravity, regras: https://antigravity.google/docs/rules/
- Google Antigravity, segurança e permissões: https://antigravity.google/docs/permissions?app=antigravity-ide
- Android security: https://developer.android.com/privacy-and-security/security-tips
- GitHub secret scanning: https://docs.github.com/en/code-security/concepts/secret-security/push-protection
- Convenção de commits: https://github.com/iuricode/padroes-de-commits

- Teste local de concorrência: duas chamadas ao Gemini **simulado** para uma única operação, débito apenas uma vez (necessário lease/claim durável).
