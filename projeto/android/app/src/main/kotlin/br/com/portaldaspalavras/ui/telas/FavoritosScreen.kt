package br.com.portaldaspalavras.ui.telas

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import br.com.portaldaspalavras.domain.Favorito

@Composable
fun FavoritosScreen(favoritos: List<Favorito>, aoRemover: (Favorito) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text("Favoritos", style = MaterialTheme.typography.headlineSmall)
        if (favoritos.isEmpty()) Text("Nenhum conteúdo salvo. Marque reflexões, versículos ou hinos para encontrá-los aqui.")
        LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            items(favoritos, key = { it.id }) { favorito ->
                Card(Modifier.fillMaxWidth()) {
                    Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.SpaceBetween) {
                        Column(Modifier.weight(1f)) {
                            Text(favorito.titulo)
                            Text(favorito.referencia, style = MaterialTheme.typography.labelSmall)
                        }
                        TextButton(onClick = { aoRemover(favorito) }) { Text("Remover") }
                    }
                }
            }
        }
    }
}
