# Android nativo — Portal das Palavras

**Kotlin · Jetpack Compose · MVVM · Room · Retrofit · Hilt**.

Seis telas em arquivos separados. O módulo `domain` não depende de Android. O módulo `data` implementa Room, acesso a arquivos autorizados e chamadas HTTPS; `app` contém UI e ViewModel.

## Configuração local

- JDK 17+ e Android SDK 36.
- Android Studio com Gradle 8.13+ compatível com AGP 8.13.2 e Kotlin 2.2.20.
- No primeiro uso, gere o Gradle Wrapper com Gradle instalado e obtenha o JAR oficial. **O wrapper JAR não está neste pacote**, pois o ambiente de geração não dispõe dele.
- Configure `portalApiBaseUrl=https://api.suaempresa.exemplo/` e `portalGoogleWebClientId=CLIENT_ID_WEB` em `~/.gradle/gradle.properties` ou configuração local equivalente. Não comitar tokens.
- `portalSumUpSandboxEnabled=true` é **apenas** para fluxo de compra em ambiente de testes; a opção permanece false por padrão.

## Recursos locais

- Home: inspiração local diária gratuita e expansão editorial 7 → 14 → 21, além de três cards editoriais de hinos.
- Bíblia: 66 livros, 1.189 capítulos e 31.103 versículos da Bíblia Portuguesa Mundial, empacotados para leitura offline.
- Hinários: filtro por número/título no catálogo XML pré-empacotado (Harpa 639 números distintos, Cantor 580 e HCC 613).
- Favoritos: CRUD Room com atualização transacional.
- Anotações: salvamento automático local, versões, exclusão lógica e exportação via seletor de arquivos Android.
- IA e saldo: integração Retrofit somente após login Google e backend configurado.
- Pagamento: seleção de pacotes e checkout de teste controlado por flag; **jamais habilitar sem revisão das políticas da loja e SumUp**.

## Importar conteúdo autorizado

A pasta `data/src/main/assets` deve receber arquivos estruturados **somente após validação dos direitos**:

- `biblia_licenciada.json`: mapa de códigos de livros e números de capítulos para arrays de versículos em ordem. A edição atual é a Bíblia Portuguesa Mundial (eBible.org), em domínio público; consulte `BIBLIA_PORTUGUESA_MUNDIAL_INFO.txt`.
- `indices_hinarios_aprovados.json`: índice local de itens `hinario`, `numero`, `titulo`, gerado a partir dos XML pré-empacotados.
- `hinos/{CANTOR,HARPA,HCC}/*.xml`: letras e créditos em formato OpenLyrics para o APK de teste; a distribuição pública exige revisão de direitos por versão.

Use `../ferramentas/importar_acervo.py`, que valida a estrutura e exige comprovante local e confirmação de direitos. O projeto não inclui texto bíblico completo nem letras não autorizadas.

## Limitações de validação

O APK de teste foi compilado com JDK 17 e validado no emulador API 35; veja `docs/STATUS_HOMOLOGACAO_LOCAL.md` para o hash e os testes. Isso não substitui homologação de PostgreSQL, login Google, Gemini, SumUp sandbox ou revisão jurídica do acervo.
