package br.com.portaldaspalavras.domain

/** Reflexões originais e ilustrativas. Não são citações nem traduções bíblicas. */
object ConteudoEditorial {
    private data class Base(val tema: Tema, val titulo: String, val mensagem: String,
                            val livro: String, val capitulo: Int, val versiculo: Int)
    private val bases = listOf(
        Base(Tema.ESPERANCA, "O próximo passo", "Mesmo diante de incertezas, cada passo consciente pode abrir caminhos.", "PSA", 23, 1),
        Base(Tema.GRATIDAO, "Valorizar o presente", "Reconhecer o que recebemos transforma o modo de perceber o cotidiano.", "PSA", 100, 4),
        Base(Tema.CORAGEM, "Avançar com serenidade", "A coragem se revela quando seguimos responsáveis apesar do receio.", "JOS", 1, 9),
        Base(Tema.PAZ, "Um momento de descanso", "O silêncio pode nos ajudar a distinguir o urgente do essencial.", "PSA", 23, 2),
        Base(Tema.PERSEVERANCA, "Constância", "Um compromisso simples, praticado com dedicação, fortalece a caminhada.", "GAL", 6, 9),
        Base(Tema.ESPERANCA, "Olhar para frente", "Há dias em que basta manter a confiança e continuar com paciência.", "ROM", 15, 13),
        Base(Tema.GRATIDAO, "Pequenas dádivas", "O cuidado com os pequenos detalhes também é uma expressão de gratidão.", "1TH", 5, 18),
        Base(Tema.CORAGEM, "Firmar os passos", "Enfrentar uma tarefa difícil começa pelo primeiro gesto responsável.", "PSA", 27, 1),
        Base(Tema.PAZ, "Cultivar tranquilidade", "O descanso é uma necessidade legítima, não uma recompensa tardia.", "PHP", 4, 7),
        Base(Tema.PERSEVERANCA, "Continuar aprendendo", "Persistir também significa reconhecer o que precisa ser ajustado.", "JAS", 1, 12),
        Base(Tema.ESPERANCA, "Recomeçar hoje", "Um novo dia oferece oportunidades de fazer diferente com sabedoria.", "LAM", 3, 23),
        Base(Tema.GRATIDAO, "Memórias de cuidado", "Recordar o bem que experimentamos inspira atitudes generosas.", "COL", 3, 15),
        Base(Tema.CORAGEM, "Decisão consciente", "Não precisamos conhecer todo o percurso para escolher o bem agora.", "2TI", 1, 7),
        Base(Tema.PAZ, "Presença", "Ouvir com atenção e agir sem pressa pode trazer clareza ao coração.", "JHN", 14, 27),
        Base(Tema.PERSEVERANCA, "Aprender com o tempo", "A maturidade cresce quando unimos paciência, atenção e prática.", "ROM", 5, 4),
        Base(Tema.ESPERANCA, "Novas possibilidades", "Às vezes o próximo caminho se revela durante a própria jornada.", "ISA", 40, 31),
        Base(Tema.GRATIDAO, "Compartilhar o bem", "Um gesto de reconhecimento pode renovar o ânimo de outra pessoa.", "EPH", 5, 20),
        Base(Tema.CORAGEM, "Atravessar desafios", "A coragem não elimina dificuldades; ajuda a enfrentá-las com propósito.", "DEU", 31, 6),
        Base(Tema.PAZ, "Respirar e refletir", "Reservar alguns minutos à reflexão favorece decisões equilibradas.", "PSA", 46, 10),
        Base(Tema.PERSEVERANCA, "Passos fiéis", "A consistência vale mais do que a pressa em alcançar resultados.", "HEB", 12, 1),
        Base(Tema.ESPERANCA, "Confiança renovada", "O futuro não está totalmente sob nosso controle, mas nossos atos de hoje estão.", "PRO", 3, 5)
    )
    val cartoes: List<Reflexao> = bases.mapIndexed { indice, b ->
        Reflexao("editorial-${indice + 1}", b.tema, b.mensagem,
                 ReferenciaBiblica(b.livro, b.capitulo, b.versiculo), b.titulo,
                 "Reserve um momento para relacionar essa mensagem com seu dia.",
                 "Como aplicar essa reflexão em uma atitude concreta hoje?")
    }
    val titulos: List<String> = bases.map { it.titulo }
    init { require(cartoes.size == 21) }
}
