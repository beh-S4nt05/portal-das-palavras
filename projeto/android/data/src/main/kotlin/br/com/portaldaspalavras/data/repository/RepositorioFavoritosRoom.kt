package br.com.portaldaspalavras.data.repository

import androidx.room.withTransaction
import br.com.portaldaspalavras.data.local.FavoritoEntity
import br.com.portaldaspalavras.data.local.PortalDatabase
import br.com.portaldaspalavras.domain.Favorito
import br.com.portaldaspalavras.domain.RepositorioDeFavoritos
import java.time.Instant
import java.util.UUID
import javax.inject.Inject
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

class RepositorioFavoritosRoom @Inject constructor(private val database: PortalDatabase): RepositorioDeFavoritos {
    private val dao = database.favoritos()
    override fun observarFavoritos(): Flow<List<Favorito>> = dao.observar().map { list ->
        list.map { Favorito(it.id, it.kind, it.titlePt, it.reference) }
    }

    override suspend fun alternar(tipo: String, referencia: String, titulo: String): Boolean =
        database.withTransaction {
            val antigo = dao.buscar(tipo, referencia)
            if (antigo != null) {
                dao.excluir(antigo.id)
                false
            } else {
                dao.inserir(FavoritoEntity(UUID.randomUUID().toString(), tipo,
                    referencia, titulo, Instant.now().toString()))
                true
            }
        }
}
