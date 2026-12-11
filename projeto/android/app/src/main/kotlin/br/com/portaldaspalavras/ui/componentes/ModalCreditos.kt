package br.com.portaldaspalavras.ui.componentes

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.unit.dp

@Composable
fun ModalCreditos(aoFechar: () -> Unit, checkoutHabilitado: Boolean,
                 urlPagamento: String?, estado: String?, carregando: Boolean,
                 aoIniciar: (String) -> Unit, aoVerificar: () -> Unit) {
    var pacote by remember { mutableStateOf("creditos_15") }
    val uriHandler = LocalUriHandler.current
    val pacotes = listOf(Triple("creditos_5", "5 créditos", "R$ 4,50"),
        Triple("creditos_15", "15 créditos", "R$ 11,00"),
        Triple("creditos_30", "30 créditos", "R$ 24,00"))
    AlertDialog(onDismissRequest = aoFechar,
        title = { Text("Adquirir créditos") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("Escolha um pacote para gerar novas reflexões:")
                pacotes.forEach { (id, titulo, valor) ->
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        RadioButton(selected = pacote == id, onClick = { pacote = id })
                        Text(titulo, Modifier.weight(1f).padding(top = 12.dp))
                        Text(valor, Modifier.padding(top = 12.dp))
                    }
                }
                if (!checkoutHabilitado) Text("Pagamento ainda indisponível. Somente homologação autorizada.")
                else if (urlPagamento == null) Button(onClick = { aoIniciar(pacote) }, enabled = !carregando) {
                    Text("Gerar link de pagamento de teste")
                }
                else {
                    Button(onClick = { uriHandler.openUri(urlPagamento) }) { Text("Abrir pagamento de teste") }
                    OutlinedButton(onClick = aoVerificar) { Text("Verificar pagamento") }
                }
                if (!estado.isNullOrBlank()) Text(estado, style = MaterialTheme.typography.bodySmall)
                Text("A inspiração diária é gratuita e não utiliza créditos.")
            }
        },
        confirmButton = { TextButton(onClick = aoFechar) { Text("Fechar") } })
}
