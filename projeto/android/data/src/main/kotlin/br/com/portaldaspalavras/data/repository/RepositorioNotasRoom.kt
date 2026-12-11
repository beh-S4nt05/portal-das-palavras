package br.com.portaldaspalavras.data.repository

import br.com.portaldaspalavras.data.local.NotaDao
import br.com.portaldaspalavras.domain.Nota
import br.com.portaldaspalavras.domain.RepositorioDeNotas
import java.time.Instant
import java.util.UUID
import javax.inject.Inject
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

/** Registro de edições imutáveis, gravadas em transações Room. */
class RepositorioNotasRoom @Inject constructor(private val dao: NotaDao) : RepositorioDeNotas {
    override fun observarNotas(): Flow<List<Nota>> = dao.observarUltimasRevisoes().map { revisoes ->
        revisoes.map { Nota(it.noteId, it.titlePt, it.bodyPt, it.revisionNo) }
    }

    override suspend fun salvar(id: String, titulo: String, texto: String): Nota {
        require(titulo.length <= 200 && texto.length <= 100_000) { "Nota muito extensa" }
        val chave = id.ifBlank { UUID.randomUUID().toString() }
        val atual = dao.buscar(chave)
        if (atual != null) {
            val revisao = dao.revision(chave, atual.currentRevision)
            if (revisao?.titlePt == titulo && revisao.bodyPt == texto) {
                return Nota(chave, titulo, texto, atual.currentRevision)
            }
        }
        val numero = dao.salvarEdicao(chave, titulo, texto, Instant.now().toString())
        return Nota(chave, titulo, texto, numero)
    }

    override suspend fun excluirLogicamente(id: String) {
        require(dao.marcarExcluida(id, Instant.now().toString()) == 1) { "Nota inexistente" }
    }

    override suspend fun exportar(id: String): String {
        val nota = dao.buscar(id) ?: error("Nota inexistente")
        require(nota.deletedAt == null) { "Nota excluída" }
        val versoes = dao.historico(id)
        val atual = versoes.firstOrNull() ?: error("Histórico indisponível")
        val cabecalho = "# ${atual.titlePt}\n\n${atual.bodyPt}\n\n---\nHistórico local: " + versoes.size + " revisões"
        return cabecalho
    }

    suspend fun historico(id: String): List<Nota> = dao.historico(id)
        .map { Nota(it.noteId, it.titlePt, it.bodyPt, it.revisionNo) }
}
