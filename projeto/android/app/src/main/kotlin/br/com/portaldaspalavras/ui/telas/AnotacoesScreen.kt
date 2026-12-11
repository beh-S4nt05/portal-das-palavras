package br.com.portaldaspalavras.ui.telas

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import br.com.portaldaspalavras.domain.Nota

@Composable
fun AnotacoesScreen(notas: List<Nota>, notaId: String, titulo: String, texto: String,
                    historico: List<Nota>, aoNova: () -> Unit, aoEditar: (Nota) -> Unit,
                    aoTitulo: (String) -> Unit, aoTexto: (String) -> Unit,
                    aoSalvar: () -> Unit, aoExcluir: (String) -> Unit, aoHistorico: () -> Unit) {
    var somenteLista by remember { mutableStateOf(true) }
    var mostrarHistorico by remember { mutableStateOf(false) }
    val context = LocalContext.current
    val exportar = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri ->
        if (uri != null) {
            runCatching { context.contentResolver.openOutputStream(uri)?.bufferedWriter(Charsets.UTF_8)?.use {
                it.write("# $titulo\n\n$texto\n")
            } }
        }
    }
    DisposableEffect(Unit) { onDispose { aoSalvar() } }
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Anotações", style = MaterialTheme.typography.headlineSmall)
        if (somenteLista) {
            Button(onClick = { aoNova(); somenteLista = false }) { Text("Nova anotação") }
            if (notas.isEmpty()) Text("Nenhuma anotação. Seus textos serão salvos neste dispositivo.")
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(notas, key = { it.id }) { nota ->
                    Card(Modifier.fillMaxWidth()) {
                        Column(Modifier.padding(12.dp)) {
                            Text(nota.titulo.ifBlank { "Sem título" }, style = MaterialTheme.typography.titleMedium)
                            Text(nota.texto.take(90), maxLines = 2)
                            Row {
                                TextButton(onClick = { aoEditar(nota); somenteLista = false }) { Text("Editar") }
                                TextButton(onClick = { aoExcluir(nota.id) }) { Text("Excluir") }
                            }
                        }
                    }
                }
            }
        } else {
            TextButton(onClick = { aoSalvar(); somenteLista = true }) { Text("Voltar às anotações") }
            OutlinedTextField(value = titulo, onValueChange = aoTitulo,
                label = { Text("Título") }, modifier = Modifier.fillMaxWidth(), singleLine = true)
            OutlinedTextField(value = texto, onValueChange = aoTexto,
                label = { Text("Texto da anotação") }, modifier = Modifier.fillMaxWidth().weight(1f),
                minLines = 7)
            Row(horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                Button(onClick = aoSalvar) { Text("Salvar") }
                TextButton(onClick = { aoSalvar(); exportar.launch("anotacao-portal.txt") }) { Text("Exportar") }
                TextButton(onClick = { aoHistorico(); mostrarHistorico = true }, enabled = notaId.isNotBlank()) {
                    Text("Versões")
                }
            }
            Text("Salvamento automático durante a edição e ao sair desta tela.",
                style = MaterialTheme.typography.bodySmall)
        }
    }
    if (mostrarHistorico) AlertDialog(onDismissRequest = { mostrarHistorico = false },
        title = { Text("Histórico de edições") },
        text = { Column { historico.take(20).forEach { Text("Versão ${it.revisao}: ${it.titulo}") } } },
        confirmButton = { TextButton(onClick = { mostrarHistorico = false }) { Text("Fechar") } })
}
