package br.com.portaldaspalavras.data.repository

import android.content.Context
import android.util.Xml
import br.com.portaldaspalavras.domain.BibliaCatalogo
import br.com.portaldaspalavras.domain.DetalheHino
import br.com.portaldaspalavras.domain.HinoResumo
import br.com.portaldaspalavras.domain.ReferenciaBiblica
import br.com.portaldaspalavras.domain.RepositorioDeAcervo
import br.com.portaldaspalavras.domain.Versiculo
import dagger.hilt.android.qualifiers.ApplicationContext
import java.text.Normalizer
import java.io.File
import android.util.AtomicFile
import javax.inject.Inject
import org.json.JSONArray
import org.json.JSONObject
import org.xmlpull.v1.XmlPullParser

/** Carrega somente dados com licença autorizada de assets; vazios não são textos fabricados. */
class AcervoLocal @Inject constructor(@ApplicationContext private val context: Context): RepositorioDeAcervo {
    private data class HinoXmlRef(
        val resumo: HinoResumo,
        val assetPath: String,
        val creditos: List<String>,
        val letra: String?
    )

    private fun lerAsset(nome: String): String? = runCatching {
        context.assets.open(nome).bufferedReader(Charsets.UTF_8).use { it.readText() }
    }.getOrNull()

    // Os índices e letras de distribuição são separados; o acervo pessoal não é enviado a redes.
    private val hinos: JSONArray by lazy {
        runCatching { JSONArray(lerAsset("indices_hinarios_aprovados.json") ?: lerAsset("indices_hinarios_referencia.json") ?: "[]") }.getOrDefault(JSONArray())
    }
    private val biblia: JSONObject by lazy {
        runCatching { JSONObject(lerAsset("biblia_licenciada.json") ?: "{}") }.getOrDefault(JSONObject())
    }

    private fun tag(parser: XmlPullParser): String = parser.name.substringAfterLast(':')

    private fun parseHinoXml(
        caminho: String,
        grupo: String,
        numero: Int,
        incluirLetra: Boolean
    ): HinoXmlRef? {
        val parser = Xml.newPullParser()
        var titulo = ""
        var campo: String? = null
        var linhasAbertas = false
        val autorAtual = StringBuilder()
        val creditos = mutableListOf<String>()
        val letra = StringBuilder()
        return runCatching {
            context.assets.open(caminho).use { entrada ->
                parser.setInput(entrada, Charsets.UTF_8.name())
                var evento = parser.eventType
                while (evento != XmlPullParser.END_DOCUMENT) {
                    when (evento) {
                        XmlPullParser.START_TAG -> when (tag(parser)) {
                            "title" -> campo = "titulo"
                            "author" -> {
                                campo = "autor"
                                autorAtual.setLength(0)
                            }
                            "lines" -> {
                                if (incluirLetra && letra.isNotEmpty()) letra.append("\n\n")
                                linhasAbertas = incluirLetra
                            }
                            "br" -> if (linhasAbertas) letra.append('\n')
                        }
                        XmlPullParser.TEXT -> {
                            val texto = parser.text
                            if (linhasAbertas) {
                                letra.append(texto)
                            } else {
                                when (campo) {
                                    "titulo" -> titulo += texto
                                    "autor" -> autorAtual.append(texto)
                                }
                            }
                        }
                        XmlPullParser.END_TAG -> when (tag(parser)) {
                            "title" -> campo = null
                            "author" -> {
                                autorAtual.toString().trim().takeIf { it.isNotBlank() }?.let(creditos::add)
                                campo = null
                            }
                            "lines" -> linhasAbertas = false
                        }
                    }
                    evento = parser.next()
                }
            }
            val nome = titulo.trim().takeIf { it.isNotBlank() } ?: return@runCatching null
            HinoXmlRef(
                resumo = HinoResumo(grupo, numero, nome),
                assetPath = caminho,
                creditos = creditos.distinct(),
                letra = letra.toString().trim().takeIf { incluirLetra && it.isNotBlank() }
            )
        }.getOrNull()
    }

    private fun xmlPath(hinario: String, numero: Int): String =
        "hinos/$hinario/${numero.toString().padStart(3, '0')}.xml"

    private fun buscarCapitulo(livro: String, numero: Int): JSONArray? {
        val dados = biblia.optJSONObject(livro) ?: return null
        return dados.optJSONArray(numero.toString())
    }

    override suspend fun numeroDeVersiculos(livro: String, capitulo: Int): Int =
        buscarCapitulo(livro, capitulo)?.length() ?: 0

    override suspend fun lerDe(referencia: ReferenciaBiblica, quantidadeDeCapitulos: Int): List<Versiculo> {
        val resultado = mutableListOf<Versiculo>()
        var livro = BibliaCatalogo.livro(referencia.livroCodigo) ?: return emptyList()
        var capitulo = referencia.capitulo
        var exibidos = 0
        while (exibidos < quantidadeDeCapitulos) {
            if (capitulo > livro.capitulos) {
                livro = BibliaCatalogo.proximo(livro.codigo) ?: break
                capitulo = 1
            }
            val versiculos = buscarCapitulo(livro.codigo, capitulo) ?: break
            val inicio = if (exibidos == 0) referencia.versiculo else 1
            for (n in inicio..versiculos.length()) {
                resultado += Versiculo(ReferenciaBiblica(livro.codigo, capitulo, n), versiculos.optString(n-1))
            }
            capitulo++
            exibidos++
        }
        return resultado
    }

    private fun normalizar(texto: String): String = Normalizer.normalize(texto, Normalizer.Form.NFD)
        .replace(Regex("[\\u0300-\\u036f]"), "").lowercase().trim()

    override suspend fun listarHinos(hinario: String, consulta: String): List<HinoResumo> {
        val chave = normalizar(consulta)
        val retorno = mutableListOf<HinoResumo>()
        for (i in 0 until hinos.length()) {
            val item = hinos.optJSONObject(i) ?: continue
            val grupo = item.optString("hinario")
            val numero = item.optInt("numero")
            val titulo = item.optString("titulo")
            if ((hinario == "TODOS" || grupo == hinario) &&
                (chave.isBlank() || normalizar(titulo).contains(chave) || numero.toString() == chave)) {
                retorno += HinoResumo(grupo, numero, titulo)
            }
        }
        return retorno
    }

    private val arquivoPessoal: File get() = File(context.filesDir, "letras_hinos_pessoais.json")

    private fun chave(hinario: String, numero: Int): String = "$hinario:$numero"

    /**
     * As letras aprovadas podem fazer parte do APK; as pessoais ficam somente no armazenamento
     * interno privado da instalação. Não compartilhar nem sincronizar automaticamente.
     */
    private fun letrasDisponiveis(): Map<String, JSONObject> {
        val aprovadas = lerAsset("letras_hinos_aprovadas.json") ?: "[]"
        val pessoais = runCatching {
            arquivoPessoal.takeIf { it.isFile && it.length() <= 10_000_000L }
                ?.readText(Charsets.UTF_8)
        }.getOrNull() ?: "[]"
        val registros = mutableMapOf<String, JSONObject>()
        for (entrada in listOf(aprovadas, pessoais)) {
            val dados = runCatching { JSONArray(entrada) }.getOrNull() ?: continue
            for (i in 0 until dados.length()) {
                val item = dados.optJSONObject(i) ?: continue
                val grupo = item.optString("hinario")
                val numero = item.optInt("numero")
                val texto = item.optString("letra")
                if (grupo in setOf("HARPA", "CANTOR", "HCC") && numero > 0 && texto.isNotBlank()) {
                    registros[chave(grupo, numero)] = item
                }
            }
        }
        return registros
    }

    override suspend fun importarLetrasPessoais(conteudoJson: String): Int {
        require(conteudoJson.toByteArray(Charsets.UTF_8).size <= 5_000_000) {
            "Arquivo muito grande. Importe até 5 MB por vez."
        }
        val itens = runCatching { JSONArray(conteudoJson) }
            .getOrElse { throw IllegalArgumentException("Arquivo inválido. Utilize uma lista JSON.") }
        require(itens.length() in 1..1832) { "Informe entre 1 e 1.832 letras." }

        // A importação só aceita números existentes nos índices e nunca altera seus metadados.
        val indices = mutableSetOf<String>()
        for (i in 0 until hinos.length()) {
            val item = hinos.optJSONObject(i) ?: continue
            indices.add(chave(item.optString("hinario"), item.optInt("numero")))
        }
        require(indices.isNotEmpty()) { "Importe primeiro o índice dos hinários para este dispositivo." }
        val entrada = linkedMapOf<String, JSONObject>()
        for (i in 0 until itens.length()) {
            val item = itens.optJSONObject(i)
                ?: throw IllegalArgumentException("Registro ${i + 1} inválido.")
            val grupo = item.optString("hinario")
            val numero = item.optInt("numero")
            val letra = item.optString("letra").trim()
            val codigo = chave(grupo, numero)
            require(codigo in indices) { "O hino $codigo não existe no índice local." }
            require(letra.length in 8..30_000) { "A letra de $codigo está vazia ou excede o limite." }
            require(codigo !in entrada) { "Hino duplicado: $codigo." }
            val creditos = item.optJSONArray("creditos") ?: JSONArray()
            require(creditos.length() <= 12) { "Muitos créditos para $codigo." }
            for (j in 0 until creditos.length()) {
                require(creditos.optString(j).length <= 250) { "Crédito autoral muito extenso." }
            }
            entrada[codigo] = item
        }
        // Importação incremental sem descartar letras pessoais anteriores.
        require(!arquivoPessoal.isFile || arquivoPessoal.length() <= 10_000_000L) {
            "O acervo local excede o limite permitido para importação."
        }
        val anteriores = runCatching { JSONArray(arquivoPessoal.readText(Charsets.UTF_8)) }
            .getOrDefault(JSONArray())
        val combinados = linkedMapOf<String, JSONObject>()
        for (i in 0 until anteriores.length()) {
            val item = anteriores.optJSONObject(i) ?: continue
            combinados[chave(item.optString("hinario"), item.optInt("numero"))] = item
        }
        combinados.putAll(entrada)
        val novo = JSONArray()
        combinados.values.forEach { novo.put(it) }
        val dados = novo.toString().toByteArray(Charsets.UTF_8)
        require(dados.size <= 10_000_000) {
            "O acervo combinado excede o limite de 10 MB."
        }
        val seguro = AtomicFile(arquivoPessoal)
        val saida = seguro.startWrite()
        try {
            saida.write(dados)
            seguro.finishWrite(saida)
        } catch (erro: Exception) {
            seguro.failWrite(saida)
            throw erro
        }
        return entrada.size
    }

    override suspend fun detalheHino(hinario: String, numero: Int): DetalheHino? {
        val resumo = listarHinos(hinario, numero.toString())
            .firstOrNull { it.hinario == hinario && it.numero == numero } ?: return null
        val registro = letrasDisponiveis()[chave(hinario, numero)]
        val letra = registro?.optString("letra")?.takeIf { it.isNotBlank() }
        val array = registro?.optJSONArray("creditos") ?: JSONArray()
        val creditos = (0 until array.length()).mapNotNull { array.optString(it).takeIf(String::isNotBlank) }
        if (letra != null) return DetalheHino(resumo, letra = letra, creditos = creditos)
        val xml = parseHinoXml(xmlPath(hinario, numero), hinario, numero, incluirLetra = true)
        return DetalheHino(resumo, letra = xml?.letra, creditos = xml?.creditos.orEmpty())
    }
}
