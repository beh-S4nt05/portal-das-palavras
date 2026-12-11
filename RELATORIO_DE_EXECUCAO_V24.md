# Relatório de execução verificado — V2.4

**Origem:** pacote de código V2.3, expandido e corrigido em sandbox local. **Estado:** não publicado no GitHub.

## Testes realizados

- `pytest backend/tests tests --disable-warnings`: **153 aprovados, 6 ignorados, 2 avisos, 0 falhas**.
- `pytest ... --cov=backend/app`: **88% de cobertura total** dos módulos Python instrumentados, com 153 aprovados e 6 ignorados; nesta rodada foram emitidos avisos adicionais sobre recursos temporários do SQLite.
- `scripts/testar_concorrencia_geracao.py`: **1 chamada simulada para 2 workers concorrentes**, 1 débito.
- `scripts/testar_achados.py`: **3 verificações corrigidas** (referência, inglês, importação).
- `scripts/testar_kotlin_sem_android.sh`: **4 cenários JVM aprovados** (UTF-8, arquivo válido, tamanho e stream sem fim).
- `scripts/auditar_publicacao.py`: nenhum padrão comum de segredo ou nome de arquivo bloqueado detectado na cópia de trabalho.
- `projeto/contracts/openapi.yaml`: regenerado do FastAPI com erros 422 e 429 documentados.

## Proibições e pendências

- **Android não compilado** neste ambiente (Android SDK, Gradle, ADB e emulador indisponíveis).
- **PostgreSQL real não ensaiado**; testes usaram SQLite de teste e provedores simulados.
- **Gemini e SumUp reais não testados**; requer credenciais na máquina/servidor de testes, controle de cotas e homologação.
- Anotações em Kotlin revistas e respaldadas por rascunhos, mas testes instrumentados ainda necessários para confirmar morte de processo e ciclo de vida.
- Conteúdo integral dos 1.662 hinos e da Bíblia não acompanha a distribuição: licenciamento/editoria pendentes.
- Análise CVE online, pentest de deploy, consentimentos e Google Play Billing exigem validação externa.
- Esta cópia não foi enviada ao GitHub; `main` não alterada.

## Execução na cópia entregue

```bash
bash scripts/validar_handoff.sh
```

Esse comando executa os testes independentes das credenciais e pode ser rodado sem acessar a rede.
