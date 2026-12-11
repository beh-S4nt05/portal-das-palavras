package br.com.portaldaspalavras.domain

/** Verificações independentes do Android SDK (executadas na JVM). */
fun main() {
    var validacoes = 0
    fun verificar(condicao: Boolean, descricao: String) {
        check(condicao) { "Falha no domínio: $descricao" }
        validacoes++
    }
    verificar(BibliaCatalogo.livros.size == 66, "66 livros bíblicos")
    verificar(BibliaCatalogo.livros.map { it.codigo }.distinct().size == 66, "códigos únicos")
    verificar(BibliaCatalogo.livro("GEN")?.capitulos == 50, "Gênesis 50 capítulos")
    verificar(BibliaCatalogo.livro("PSA")?.capitulos == 150, "Salmos 150 capítulos")
    verificar(BibliaCatalogo.livro("REV")?.capitulos == 22, "Apocalipse 22 capítulos")
    verificar(BibliaCatalogo.livro("INVALIDO") == null, "livro inexistente")
    verificar(BibliaCatalogo.proximo("GEN")?.codigo == "EXO", "avanço entre livros")
    verificar(BibliaCatalogo.proximo("REV") == null, "limite do último livro")
    verificar(ReferenciaBiblica("PSA", 23, 4).versiculo == 4, "referência versículo")
    verificar(runCatching { ReferenciaBiblica("", 1, 1) }.isFailure, "rejeitar livro vazio")
    verificar(runCatching { ReferenciaBiblica("PSA", 0, 1) }.isFailure, "rejeitar capítulo zero")
    verificar(runCatching { ReferenciaBiblica("PSA", 23, -1) }.isFailure, "rejeitar versículo negativo")
    verificar(Tema.entries.size == 5, "cinco temas")
    verificar(Tema.PAZ.nomePt == "Paz e descanso", "tema em pt-BR")
    verificar(ConteudoEditorial.cartoes.size == 21, "21 cartões editoriais")
    verificar(ConteudoEditorial.cartoes.take(7).size == 7, "primeira expansão")
    verificar(ConteudoEditorial.cartoes.take(14).size == 14, "segunda expansão")
    verificar(ConteudoEditorial.cartoes.map { it.id }.distinct().size == 21, "ids editoriais únicos")
    verificar(ConteudoEditorial.cartoes.all { it.mensagem.isNotBlank() }, "mensagens preenchidas")
    verificar(ConteudoEditorial.cartoes.all { it.pergunta.endsWith("?") }, "perguntas completas")
    verificar(SaldoDeCreditos(15, 1).disponivel == 14, "saldo disponível")
    verificar(runCatching { SaldoDeCreditos(-1, 0) }.isFailure, "rejeitar saldo negativo")
    verificar(runCatching { SaldoDeCreditos(0, 1) }.isFailure, "rejeitar reserva acima do saldo")
    verificar(runCatching { SaldoDeCreditos(1, -1) }.isFailure, "rejeitar reserva negativa")
    println("DOMINIO_KOTLIN_APROVADO: $validacoes verificações")
}
