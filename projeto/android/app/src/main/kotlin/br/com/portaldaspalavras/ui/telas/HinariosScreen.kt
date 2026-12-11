package br.com.portaldaspalavras.ui.telas

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowForward
import androidx.compose.material.icons.filled.Copyright
import androidx.compose.material.icons.filled.LibraryMusic
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import br.com.portaldaspalavras.domain.HinoResumo

@Composable
fun HinariosScreen(hinos: List<HinoResumo>, aoPesquisar: (String, String) -> Unit,
                   aoLer: (String, Int) -> Unit, aoTermos: () -> Unit) {
    val categorias = listOf("TODOS" to "Todos", "HARPA" to "Harpa Cristã",
        "CANTOR" to "Cantor Cristão", "HCC" to "Hinário para o Culto Cristão")
    var categoria by remember { mutableStateOf("TODOS") }
    var termo by remember { mutableStateOf("") }
    LaunchedEffect(categoria, termo) { aoPesquisar(categoria, termo) }
    LazyColumn(
        verticalArrangement = Arrangement.spacedBy(10.dp),
        contentPadding = PaddingValues(bottom = 24.dp)
    ) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Icon(Icons.Default.LibraryMusic, contentDescription = null,
                    tint = MaterialTheme.colorScheme.primary)
                Text("Hinários", style = MaterialTheme.typography.headlineSmall)
            }
        }
        item {
            Text("Catálogo pré-empacotado em XML", style = MaterialTheme.typography.bodySmall)
            Text("Harpa: 639 · Cantor: 580 · HCC: 613",
                style = MaterialTheme.typography.bodySmall)
        }
        item {
            Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                categorias.forEach { (id, titulo) -> FilterChip(selected = id == categoria,
                    onClick = { categoria = id }, label = { Text(titulo) }) }
            }
        }
        item {
            Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                Column(Modifier.fillMaxWidth().padding(12.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Icon(Icons.Default.Copyright, contentDescription = null)
                        Text("Sobre as letras e direitos autorais", style = MaterialTheme.typography.titleSmall)
                    }
                    Text("As letras deste catálogo já vêm no APK em XML, com seus autores e edição preservados.",
                        style = MaterialTheme.typography.bodySmall)
                    TextButton(onClick = aoTermos) { Text("Ler Termos e Direitos Autorais") }
                }
            }
        }
        item {
            OutlinedTextField(value = termo, onValueChange = { termo = it },
                label = { Text("Pesquisar número ou título") },
                leadingIcon = { Icon(Icons.Default.Search, contentDescription = null) },
                modifier = Modifier.fillMaxWidth(), singleLine = true)
        }
        if (hinos.isEmpty()) item {
            Text("Nenhum índice disponível para esta busca. " +
                "O catálogo XML pré-empacotado precisa ser revisado.")
        }
        items(hinos, key = { "${it.hinario}:${it.numero}" }) { item ->
            Card(Modifier.fillMaxWidth()) {
                Row(Modifier.fillMaxWidth().padding(start = 12.dp, end = 8.dp),
                    verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Default.LibraryMusic, contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary)
                    Text("${item.numero}. ${item.titulo}", Modifier.weight(1f).padding(12.dp))
                    IconButton(
                        onClick = { aoLer(item.hinario, item.numero) },
                        modifier = Modifier.testTag("ler_hino_${item.hinario}_${item.numero}")
                    ) {
                        Icon(Icons.AutoMirrored.Filled.ArrowForward, contentDescription = "Ler hino ${item.numero}")
                    }
                }
            }
        }
    }
}
