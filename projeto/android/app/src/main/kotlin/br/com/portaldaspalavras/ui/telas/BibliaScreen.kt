package br.com.portaldaspalavras.ui.telas

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import br.com.portaldaspalavras.domain.*

@Composable
fun BibliaScreen(livros: List<LivroBiblico>, quantidadeVersiculos: Int,
                 aoSelecionarCapitulo: (String, Int) -> Unit, aoLer: (ReferenciaBiblica) -> Unit) {
    var livro by remember { mutableStateOf<LivroBiblico?>(null) }
    var capitulo by remember { mutableIntStateOf(0) }
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Bíblia", style = MaterialTheme.typography.headlineSmall)
        Text("Bíblia Portuguesa Mundial · domínio público", style = MaterialTheme.typography.bodySmall)
        if (livro != null) {
            TextButton(onClick = { if (capitulo > 0) capitulo = 0 else livro = null }) {
                Text("Voltar para ${if (capitulo > 0) "capítulos" else "livros"}")
            }
        }
        when {
            livro == null -> {
                Text("Selecione um livro")
                LazyColumn(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    items(livros, key = { it.codigo }) { item ->
                        OutlinedButton(onClick = { livro = item },
                            modifier = Modifier.fillMaxWidth().testTag("biblia_livro_${item.codigo}")) {
                            Text(item.nome) // Sem a quantidade de capítulos ao lado.
                        }
                    }
                }
            }
            capitulo == 0 -> {
                Text("${livro!!.nome} — selecione um capítulo")
                LazyColumn {
                    items((1..livro!!.capitulos).chunked(5)) { linha ->
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            linha.forEach { numero -> OutlinedButton(onClick = {
                                capitulo = numero; aoSelecionarCapitulo(livro!!.codigo, numero)
                            }, modifier = Modifier.weight(1f).testTag("biblia_capitulo_${livro!!.codigo}_$numero")) {
                                Text(numero.toString())
                            } }
                        }
                    }
                }
            }
            else -> {
                Text("${livro!!.nome} $capitulo — selecione um versículo")
                if (quantidadeVersiculos == 0) {
                    Text("O texto desta edição ainda não está disponível offline. " +
                         "Importe uma versão bíblica com autorização de distribuição.")
                } else LazyColumn {
                    items((1..quantidadeVersiculos).chunked(5)) { linha ->
                        Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                            linha.forEach { numero -> OutlinedButton(onClick = {
                                aoLer(ReferenciaBiblica(livro!!.codigo, capitulo, numero))
                            }, modifier = Modifier.weight(1f).testTag(
                                "biblia_versiculo_${livro!!.codigo}_${capitulo}_$numero")) {
                                Text(numero.toString())
                            } }
                        }
                    }
                }
            }
        }
    }
}
