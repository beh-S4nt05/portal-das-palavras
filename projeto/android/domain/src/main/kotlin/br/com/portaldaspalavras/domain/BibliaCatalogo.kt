package br.com.portaldaspalavras.domain

/** Somente metadados editoriais: não contém textos bíblicos protegidos. */
data class LivroBiblico(val codigo: String, val nome: String, val capitulos: Int)

object BibliaCatalogo {
    val livros = listOf(
        LivroBiblico("GEN", "Gênesis", 50), LivroBiblico("EXO", "Êxodo", 40),
        LivroBiblico("LEV", "Levítico", 27), LivroBiblico("NUM", "Números", 36),
        LivroBiblico("DEU", "Deuteronômio", 34), LivroBiblico("JOS", "Josué", 24),
        LivroBiblico("JDG", "Juízes", 21), LivroBiblico("RUT", "Rute", 4),
        LivroBiblico("1SA", "1 Samuel", 31), LivroBiblico("2SA", "2 Samuel", 24),
        LivroBiblico("1KI", "1 Reis", 22), LivroBiblico("2KI", "2 Reis", 25),
        LivroBiblico("1CH", "1 Crônicas", 29), LivroBiblico("2CH", "2 Crônicas", 36),
        LivroBiblico("EZR", "Esdras", 10), LivroBiblico("NEH", "Neemias", 13),
        LivroBiblico("EST", "Ester", 10), LivroBiblico("JOB", "Jó", 42),
        LivroBiblico("PSA", "Salmos", 150), LivroBiblico("PRO", "Provérbios", 31),
        LivroBiblico("ECC", "Eclesiastes", 12), LivroBiblico("SNG", "Cânticos", 8),
        LivroBiblico("ISA", "Isaías", 66), LivroBiblico("JER", "Jeremias", 52),
        LivroBiblico("LAM", "Lamentações", 5), LivroBiblico("EZK", "Ezequiel", 48),
        LivroBiblico("DAN", "Daniel", 12), LivroBiblico("HOS", "Oseias", 14),
        LivroBiblico("JOL", "Joel", 3), LivroBiblico("AMO", "Amós", 9),
        LivroBiblico("OBA", "Obadias", 1), LivroBiblico("JON", "Jonas", 4),
        LivroBiblico("MIC", "Miqueias", 7), LivroBiblico("NAM", "Naum", 3),
        LivroBiblico("HAB", "Habacuque", 3), LivroBiblico("ZEP", "Sofonias", 3),
        LivroBiblico("HAG", "Ageu", 2), LivroBiblico("ZEC", "Zacarias", 14),
        LivroBiblico("MAL", "Malaquias", 4), LivroBiblico("MAT", "Mateus", 28),
        LivroBiblico("MRK", "Marcos", 16), LivroBiblico("LUK", "Lucas", 24),
        LivroBiblico("JHN", "João", 21), LivroBiblico("ACT", "Atos", 28),
        LivroBiblico("ROM", "Romanos", 16), LivroBiblico("1CO", "1 Coríntios", 16),
        LivroBiblico("2CO", "2 Coríntios", 13), LivroBiblico("GAL", "Gálatas", 6),
        LivroBiblico("EPH", "Efésios", 6), LivroBiblico("PHP", "Filipenses", 4),
        LivroBiblico("COL", "Colossenses", 4), LivroBiblico("1TH", "1 Tessalonicenses", 5),
        LivroBiblico("2TH", "2 Tessalonicenses", 3), LivroBiblico("1TI", "1 Timóteo", 6),
        LivroBiblico("2TI", "2 Timóteo", 4), LivroBiblico("TIT", "Tito", 3),
        LivroBiblico("PHM", "Filemom", 1), LivroBiblico("HEB", "Hebreus", 13),
        LivroBiblico("JAS", "Tiago", 5), LivroBiblico("1PE", "1 Pedro", 5),
        LivroBiblico("2PE", "2 Pedro", 3), LivroBiblico("1JN", "1 João", 5),
        LivroBiblico("2JN", "2 João", 1), LivroBiblico("3JN", "3 João", 1),
        LivroBiblico("JUD", "Judas", 1), LivroBiblico("REV", "Apocalipse", 22)
    )
    init { require(livros.size == 66 && livros.map { it.codigo }.toSet().size == 66) }
    fun livro(codigo: String): LivroBiblico? = livros.firstOrNull { it.codigo == codigo }
    fun proximo(codigo: String): LivroBiblico? = livros.indexOfFirst { it.codigo == codigo }
        .takeIf { it >= 0 && it + 1 < livros.size }?.let { livros[it + 1] }
}
