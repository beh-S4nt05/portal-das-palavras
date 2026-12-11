package br.com.portaldaspalavras.ui.telas

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp

private const val LEI_DIREITOS_AUTORAIS =
    "https://www2.camara.leg.br/legin/fed/lei/1998/lei-9610-19-fevereiro-1998-365399-normaatualizada-pl.html"

/** Tela informativa do aplicativo; não é licença para publicar conteúdo de terceiros. */
@Composable
fun TermosDireitosScreen(aoVoltar: () -> Unit) {
    val navegador = LocalUriHandler.current
    Column(
        modifier = Modifier.fillMaxSize().verticalScroll(rememberScrollState())
            .padding(horizontal = 12.dp, vertical = 16.dp).testTag("tela_termos_direitos"),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Row {
            IconButton(onClick = aoVoltar, modifier = Modifier.testTag("voltar_termos")) {
                Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar")
            }
            Column(Modifier.weight(1f).padding(start = 8.dp)) {
                Text("Termos de Uso e Direitos Autorais", style = MaterialTheme.typography.headlineSmall)
                Text("Portal das Palavras · Versão de revisão · 24/11/2026",
                    style = MaterialTheme.typography.labelSmall)
            }
        }
        Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.secondaryContainer)) {
            Text("Leitura gratuita não significa reprodução livre de direitos autorais.",
                modifier = Modifier.padding(16.dp), style = MaterialTheme.typography.titleMedium)
        }
        SecaoTermos("1. Finalidade do Portal",
            "O Portal das Palavras oferece inspiração cristã, leitura e consulta a hinários. " +
            "Não comercializamos letras de hinos. Os créditos pagos destinam-se exclusivamente a gerações extras de reflexões.")
        SecaoTermos("2. Conteúdo que pode ser disponibilizado",
            "Podemos oferecer letras cuja versão esteja comprovadamente em domínio público, " +
            "obras próprias e versões licenciadas para reprodução digital. Sempre que identificados, " +
            "preservamos nome do autor, tradutor, adaptador e a fonte da versão.")
        SecaoTermos("3. Conteúdo que depende de autorização",
            "Não incluímos no acervo distribuído letras integrais ainda protegidas sem licença ou outra base legal aplicável. " +
            "Uma tradução ou adaptação recente pode continuar protegida mesmo quando o hino original é antigo. " +
            "Disponibilidade gratuita em outro site ou aplicativo não representa autorização para copiar.")
        SecaoTermos("4. Exceções e limites legais",
            "A legislação brasileira admite, em condições específicas, citações justificadas para estudo ou crítica " +
            "e reprodução privada de pequenos trechos. Essas hipóteses não autorizam, por si só, " +
            "publicar um hinário integral de obras protegidas. A finalidade religiosa ou gratuita também não cria isenção geral.")
        SecaoTermos("5. Importação de letras pelo usuário",
            "É possível importar arquivos de texto para consulta local, no próprio dispositivo. " +
            "O conteúdo importado não é enviado para nossa base, não é publicado por outros usuários " +
            "e permanece sob responsabilidade de quem o fornece. O recurso não concede autorização " +
            "para distribuir cópias nem amplia exceções previstas em lei.")
        SecaoTermos("6. Estado de verificação dos hinários",
            "Os catálogos atualmente pré-empacotados têm Harpa Cristã (639), Cantor Cristão (580) e HCC (613 hinos) " +
            "podem apresentar letras disponíveis e títulos ainda sem texto homologado. " +
            "Cada versão deve ser analisada individualmente; o índice completo não confirma o direito de reproduzir todas as letras.")
        SecaoTermos("7. Anotações e dados pessoais",
            "As anotações são guardadas localmente no dispositivo e não são enviadas automaticamente " +
            "aos serviços de inteligência artificial. A exportação acontece por ação do usuário; " +
            "outras operações de dados seguirão a política de privacidade a ser publicada.")
        SecaoTermos("8. Créditos e serviços pagos",
            "A inspiração diária é gratuita. Solicitações extras de reflexão podem consumir um crédito " +
            "somente após geração válida. O pagamento de créditos não compra licença sobre letras, " +
            "obras de terceiros ou versões bíblicas. Compras reais dependem de integração e homologação.")
        SecaoTermos("9. Pedidos de correção e titularidade",
            "Respeitamos atribuição e integridade das obras. Se você for titular de direitos ou " +
            "identificar erro de autoria ou conteúdo, solicite revisão pelos canais de suporte oficiais " +
            "quando disponibilizados. Esta tela será atualizada conforme a revisão jurídica e editorial.")
        OutlinedButton(onClick = { navegador.openUri(LEI_DIREITOS_AUTORAIS) }, modifier = Modifier.fillMaxWidth()) {
            Text("Consultar a Lei nº 9.610/1998")
        }
        Text("Base legal: arts. 7º, 24, 29, 33, 41 a 46 da Lei nº 9.610/1998. " +
            "Texto informativo sujeito à validação jurídica antes da distribuição.",
            style = MaterialTheme.typography.bodySmall)
        Spacer(Modifier.height(20.dp))
    }
}

@Composable
private fun SecaoTermos(titulo: String, texto: String) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(titulo, style = MaterialTheme.typography.titleMedium)
        Text(texto, style = MaterialTheme.typography.bodyMedium)
        HorizontalDivider()
    }
}
