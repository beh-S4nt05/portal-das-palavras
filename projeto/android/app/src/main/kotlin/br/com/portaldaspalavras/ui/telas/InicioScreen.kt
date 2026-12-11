package br.com.portaldaspalavras.ui.telas

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import br.com.portaldaspalavras.domain.*

@Composable
fun InicioScreen(diaria: Reflexao?, quantidade: Int, adicional: Reflexao?, carregando: Boolean,
                 favoritos: List<Favorito>, aoExpandir: () -> Unit, aoSolicitarExtra: (Tema) -> Unit,
                 aoFavoritar: (Reflexao) -> Unit) {
    var tema by remember { mutableStateOf(Tema.ESPERANCA) }
    val cartoes = ConteudoEditorial.cartoes.take(quantidade)
    LazyColumn(verticalArrangement = Arrangement.spacedBy(14.dp), contentPadding = PaddingValues(bottom = 24.dp)) {
        item { Text("Inspiração do dia", style = MaterialTheme.typography.headlineSmall) }
        item { if (diaria != null) Card { Column(Modifier.padding(16.dp)) {
            Text(diaria.tema.nomePt, style = MaterialTheme.typography.labelLarge)
            Text(diaria.titulo, style = MaterialTheme.typography.titleMedium)
            Text(diaria.mensagem, style = MaterialTheme.typography.bodyLarge)
            if (diaria.reflexao.isNotBlank()) Text(diaria.reflexao)
            if (diaria.pergunta.isNotBlank()) Text(diaria.pergunta, style = MaterialTheme.typography.bodyMedium)
            Text("${diaria.referencia.livroCodigo} ${diaria.referencia.capitulo}:${diaria.referencia.versiculo}",
                style = MaterialTheme.typography.labelSmall)
            Text("Atualização diária gratuita", style = MaterialTheme.typography.labelSmall)
        } } else CircularProgressIndicator() }
        item { Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Tema.values().forEach { atual -> FilterChip(selected = tema == atual,
                onClick = { tema = atual }, label = { Text(atual.nomePt) }) }
        } }
        item { Text("Reflexões para você", style = MaterialTheme.typography.titleLarge) }
        items(cartoes.filter { it.tema == tema }.ifEmpty { cartoes }, key = { it.id }) { cartao ->
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(cartao.tema.nomePt, style = MaterialTheme.typography.labelLarge)
                    Text(cartao.titulo, style = MaterialTheme.typography.titleMedium)
                    Text(cartao.mensagem)
                    if (cartao.reflexao.isNotBlank()) Text(cartao.reflexao)
                    if (cartao.pergunta.isNotBlank()) Text(cartao.pergunta)
                    Text("${cartao.referencia.livroCodigo} ${cartao.referencia.capitulo}:${cartao.referencia.versiculo}",
                        style = MaterialTheme.typography.labelSmall)
                    val escolhido = favoritos.any { it.tipo == "reflexao" && it.referencia == cartao.id }
                    TextButton(onClick = { aoFavoritar(cartao) }) {
                        Text(if (escolhido) "Remover dos favoritos" else "Adicionar aos favoritos")
                    }
                }
            }
        }
        if (adicional != null) item { Card { Column(Modifier.padding(16.dp)) {
            Text("Sua nova reflexão", style = MaterialTheme.typography.titleMedium)
            Text(adicional.mensagem)
        } } }
        item {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("${quantidade} cartões bíblicos disponíveis")
                Button(onClick = { if (quantidade < 21) aoExpandir() else aoSolicitarExtra(tema) }, enabled = !carregando) {
                    Text(if (quantidade < 21) "Gerar novos (+7 grátis)" else "Gerar reflexão extra · 1 crédito")
                }
            }
        }
        item { Text("Destaques dos hinários", style = MaterialTheme.typography.titleLarge) }
        item { Card(Modifier.fillMaxWidth()) { Column(Modifier.padding(14.dp)) {
            Text("Harpa Cristã", style = MaterialTheme.typography.titleMedium)
            Text("Explore o índice de 639 hinos, sujeito à revisão editorial.")
        } } }
        item { Card(Modifier.fillMaxWidth()) { Column(Modifier.padding(14.dp)) {
            Text("Cantor Cristão", style = MaterialTheme.typography.titleMedium)
            Text("Consulte os 580 hinos pelo número e título.")
        } } }
        item { Card(Modifier.fillMaxWidth()) { Column(Modifier.padding(14.dp)) {
            Text("Hinário para o Culto Cristão", style = MaterialTheme.typography.titleMedium)
            Text("Conheça o catálogo musical de 613 hinos.")
        } } }
    }
}
