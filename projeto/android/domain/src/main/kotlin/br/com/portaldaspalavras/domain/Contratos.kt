package br.com.portaldaspalavras.domain

import kotlinx.coroutines.flow.Flow

/** Contratos do domínio; a camada de dados fornecerá implementações concretas. */
interface RepositorioDeNotas {
    fun observarNotas(): Flow<List<Nota>>
    suspend fun salvar(id: String, titulo: String, texto: String): Nota
    suspend fun excluirLogicamente(id: String)
    suspend fun exportar(id: String): String
}
interface RepositorioBiblico {
    suspend fun buscarLivros(): List<Pair<String, String>>
    suspend fun versiculosConsecutivos(aPartirDe: ReferenciaBiblica): Flow<List<Pair<ReferenciaBiblica, String>>>
}
interface RepositorioDeHinos {
    suspend fun pesquisar(hinario: String, consulta: String): List<HinoResumo>
    suspend fun letraAutorizada(hinario: String, numero: Int): String?
}
interface RepositorioDeInspiracoes {
    suspend fun obterInspiracaoDiariaGratuita(): Reflexao
    suspend fun solicitarExtra(tema: Tema, chaveIdempotente: String): ResultadoGeracao
}
sealed interface ResultadoGeracao {
    data class Concluida(val reflexao: Reflexao, val saldoRestante: Int?) : ResultadoGeracao
    data class Pendente(val geracaoId: String) : ResultadoGeracao
    data class Conflito(val mensagemPt: String) : ResultadoGeracao
    data object SaldoInsuficiente : ResultadoGeracao
    /** O servidor encerrou a operação sem entregar cartão; nenhum novo retry automático deve ocorrer. */
    data object FalhaTerminal : ResultadoGeracao
    /** O servidor não reconhece mais o ID persistido; permite uma nova solicitação explícita. */
    data object OperacaoNaoEncontrada : ResultadoGeracao
    data object Indisponivel : ResultadoGeracao
}

interface RepositorioDeFavoritos {
    fun observarFavoritos(): Flow<List<Favorito>>
    suspend fun alternar(tipo: String, referencia: String, titulo: String): Boolean
}

interface RepositorioDeAcervo {
    fun livros(): List<LivroBiblico> = BibliaCatalogo.livros
    suspend fun numeroDeVersiculos(livro: String, capitulo: Int): Int
    suspend fun lerDe(referencia: ReferenciaBiblica, quantidadeDeCapitulos: Int = 3): List<Versiculo>
    suspend fun listarHinos(hinario: String, consulta: String): List<HinoResumo>
    suspend fun detalheHino(hinario: String, numero: Int): DetalheHino?
    /** Importação local, não destinada à publicação automática. */
    suspend fun importarLetrasPessoais(conteudoJson: String): Int
}
