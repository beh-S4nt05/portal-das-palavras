package br.com.portaldaspalavras.domain

import java.io.ByteArrayOutputStream
import java.io.InputStream
import java.nio.ByteBuffer
import java.nio.charset.CodingErrorAction

/** Lê JSON UTF-8 em blocos, interrompendo antes de ultrapassar o limite de bytes. */
fun lerUtf8ComLimite(stream: InputStream, limiteBytes: Int = 5_000_000): String {
    require(limiteBytes in 1..10_000_000) { "Limite de importação inválido." }
    val buffer = ByteArray(8192)
    val destino = ByteArrayOutputStream()
    var tamanho = 0
    while (true) {
        val lidos = stream.read(buffer)
        if (lidos < 0) break
        if (lidos == 0) continue
        require(lidos <= limiteBytes - tamanho) { "O arquivo excede o limite de 5 MB." }
        destino.write(buffer, 0, lidos)
        tamanho += lidos
    }
    return Charsets.UTF_8.newDecoder()
        .onMalformedInput(CodingErrorAction.REPORT)
        .onUnmappableCharacter(CodingErrorAction.REPORT)
        .decode(ByteBuffer.wrap(destino.toByteArray())).toString()
}
