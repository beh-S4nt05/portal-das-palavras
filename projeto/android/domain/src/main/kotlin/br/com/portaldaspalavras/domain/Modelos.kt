package br.com.portaldaspalavras.domain

/** Domínio puro: não depende de Android, Compose, Room ou HTTP. */
data class ReferenciaBiblica(val livroCodigo: String, val capitulo: Int, val versiculo: Int) {
    init { require(livroCodigo.isNotBlank() && capitulo > 0 && versiculo > 0) }
}
enum class Tema(val nomePt: String) {
    ESPERANCA("Esperança"), GRATIDAO("Gratidão"), CORAGEM("Coragem"),
    PAZ("Paz e descanso"), PERSEVERANCA("Perseverança")
}
data class HinoResumo(val hinario: String, val numero: Int, val titulo: String)
data class Nota(val id: String, val titulo: String, val texto: String, val revisao: Int)
data class Reflexao(
    val id: String, val tema: Tema, val mensagem: String, val referencia: ReferenciaBiblica,
    val titulo: String = "Reflexão", val reflexao: String = "", val pergunta: String = ""
)
data class SaldoDeCreditos(val total: Int, val reservado: Int) {
    init { require(total >= 0 && reservado in 0..total) }
    val disponivel: Int get() = total - reservado
}

data class Favorito(val id: String, val tipo: String, val titulo: String, val referencia: String)
data class Versiculo(val referencia: ReferenciaBiblica, val texto: String)
data class DetalheHino(val resumo: HinoResumo, val letra: String?, val creditos: List<String>)
