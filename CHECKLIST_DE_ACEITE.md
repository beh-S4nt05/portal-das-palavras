# Checklist antes de disponibilizar no GitHub ou encaminhar à homologação

- [ ] `bash passos/00_verificar_pacote.sh` — auditoria de integridade aprovada
- [ ] `bash passos/01_testes_locais.sh` — backend e Kotlin/JVM aprovados
- [ ] `bash passos/02_diagnosticar_android.sh` — SDK, Java, ADB e Gradle localizados
- [ ] `bash passos/03_preparar_e_compilar_android.sh` — APK produzido e instalado
- [ ] `bash passos/04_testar_emulador_android.sh` — testes instrumentados + capturas ADB
- [ ] Cobertura de regressão: telas Início, Bíblia, Hinários, Leitura, Favoritos, Anotações, Termos e modal
- [ ] Room: migrações, versões de notas, autosalvamento, restauração e offline
- [ ] PostgreSQL real: transações e concorrência validadas
- [ ] Contratos OpenAPI, FastAPI e Kotlin Retrofit compatíveis
- [ ] Gemini: cota configurada, chave no servidor, anti-duplicação e resposta pt-BR
- [ ] SumUp sandbox: callback/consulta comprovados, conciliação e reembolso
- [ ] Direitos autorais: somente letras/versões redistribuíveis publicadas
- [ ] Segurança: auditoria de dependências, segredos e permissões aprovada
- [ ] Verificação manual e aprovação de UX pelo proprietário
- [ ] Branches/commits temáticos e PRs em rascunho, sem preview nem acervo reservado
- [ ] Merge em `main` **somente após autorização explícita**

**Não marque como aprovado um item cujo teste não foi executado.**
