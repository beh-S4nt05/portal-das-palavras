package br.com.portaldaspalavras.ui.telas

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.FavoriteBorder
import androidx.compose.material.icons.filled.LibraryMusic
import androidx.compose.material.icons.filled.TextDecrease
import androidx.compose.material.icons.filled.TextIncrease
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import br.com.portaldaspalavras.domain.*

@Composable
fun LeituraScreen(versiculos: List<Versiculo>, hino: DetalheHino?, fonte: Float,
                 aoAjustarFonte: (Float) -> Unit, aoVoltar: () -> Unit,
                 aoFavoritar: (String, String, String) -> Unit, aoCarregarMais: () -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = aoVoltar) {
                Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Voltar")
            }
            Text("Leitura", style = MaterialTheme.typography.titleLarge, modifier = Modifier.weight(1f))
            IconButton(onClick = { aoAjustarFonte(fonte-1) }) {
                Icon(Icons.Default.TextDecrease, contentDescription = "Diminuir tamanho do texto")
            }
            IconButton(onClick = { aoAjustarFonte(fonte+1) }) {
                Icon(Icons.Default.TextIncrease, contentDescription = "Aumentar tamanho do texto")
            }
        }
        when {
            hino != null -> Column(
                modifier = Modifier.fillMaxWidth().weight(1f).verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Icon(Icons.Default.LibraryMusic, contentDescription = null,
                        tint = MaterialTheme.colorScheme.primary)
                    Column {
                        Text("${hino.resumo.numero}. ${hino.resumo.titulo}", style = MaterialTheme.typography.headlineSmall)
                        Text(hino.resumo.hinario, style = MaterialTheme.typography.labelLarge)
                    }
                }
                val letra = hino.letra
                if (letra != null) {
                    HorizontalDivider()
                    Text("Letra", style = MaterialTheme.typography.titleMedium)
                    SelectionContainer {
                        Text(letra, fontSize = fonte.sp, lineHeight = (fonte * 1.55f).sp)
                    }
                } else Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)) {
                    Text("Letra não disponível neste aparelho. Você pode importar uma cópia pessoal " +
                        "na seção Hinários; a inclusão na versão distribuída depende dos direitos da edição.",
                        Modifier.padding(12.dp))
                }
                hino.creditos.forEach { Text(it, style = MaterialTheme.typography.bodySmall) }
                OutlinedButton(onClick = { aoFavoritar("hino", "${hino.resumo.hinario}:${hino.resumo.numero}", hino.resumo.titulo) }) {
                    Icon(Icons.Default.FavoriteBorder, contentDescription = null)
                    Spacer(Modifier.width(8.dp))
                    Text("Adicionar ou remover favorito")
                }
            }
            versiculos.isEmpty() -> {
                Text("Ainda não há texto desta edição disponível offline.")
                Text("A leitura contínua será disponibilizada após a importação autorizada.")
            }
            else -> LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(versiculos, key = { "${it.referencia.livroCodigo}-${it.referencia.capitulo}-${it.referencia.versiculo}" }) { v ->
                    // Cada versículo conserva sua referência para restauração da posição.
                    Column {
                        val secao = "${v.referencia.livroCodigo} ${v.referencia.capitulo}"
                        if (v.referencia.versiculo == 1 || v == versiculos.first()) {
                            Text(secao, style = MaterialTheme.typography.titleMedium)
                        }
                        val texto = v.texto.trim().ifBlank {
                            "Texto não disponível nesta edição"
                        }
                        Text("${v.referencia.versiculo}  $texto", fontSize = fonte.sp, lineHeight = (fonte*1.5).sp)
                        TextButton(onClick = { aoFavoritar("versiculo",
                            "${v.referencia.livroCodigo}:${v.referencia.capitulo}:${v.referencia.versiculo}", secao) }) {
                            Text("Favoritar versículo")
                        }
                    }
                }
                item { OutlinedButton(onClick = aoCarregarMais) { Text("Continuar leitura") } }
            }
        }
    }
}
