import br.com.portaldaspalavras.domain.lerUtf8ComLimite
import java.io.ByteArrayInputStream
import java.io.IOException
import java.io.InputStream

fun main() {
    val resultado = lerUtf8ComLimite(ByteArrayInputStream("hino número 126".toByteArray(Charsets.UTF_8)), 100)
    check(resultado == "hino número 126")
    var bloqueado = false
    try { lerUtf8ComLimite(ByteArrayInputStream(ByteArray(10_000)), 999) }
    catch (e: IllegalArgumentException) { bloqueado = true }
    check(bloqueado)
    var consumidos = 0
    val imenso = object : InputStream() {
        override fun read(): Int { consumidos++; return 65 }
        override fun read(b: ByteArray, off: Int, len: Int): Int {
            val n = minOf(len, 8192)
            b.fill(65, off, off+n); consumidos += n; return n
        }
    }
    bloqueado = false
    try { lerUtf8ComLimite(imenso, 4096) }
    catch (e: IllegalArgumentException) { bloqueado = true }
    check(bloqueado && consumidos <= 8192)
    bloqueado = false
    try { lerUtf8ComLimite(ByteArrayInputStream(byteArrayOf(0xC3.toByte(), 0x28)), 100) }
    catch (e: Exception) { bloqueado = true }
    check(bloqueado)
    println("Leitura limitada Kotlin/JVM: 4 cenários aprovados")
}
