package br.com.portaldaspalavras.data.repository

import br.com.portaldaspalavras.data.remote.CartaoDto
import br.com.portaldaspalavras.data.remote.CriarCheckoutDto
import br.com.portaldaspalavras.data.remote.ErroApiDto
import br.com.portaldaspalavras.data.remote.EstadoGeracaoDto
import br.com.portaldaspalavras.data.remote.PortalApi
import br.com.portaldaspalavras.data.remote.SessaoRemota
import br.com.portaldaspalavras.data.remote.SessaoRemotaSnapshot
import br.com.portaldaspalavras.data.remote.SolicitarGeracaoDto
import br.com.portaldaspalavras.data.remote.VerificarCompraDto
import br.com.portaldaspalavras.domain.*
import java.time.LocalDate
import java.time.ZoneId
import java.util.UUID
import javax.inject.Inject
import kotlinx.coroutines.delay
import kotlinx.coroutines.CancellationException
import kotlinx.serialization.json.Json
import retrofit2.HttpException
import retrofit2.Response

/** Sem conta online, o mural continua gratuito, mas créditos ficam indisponíveis. */
class InspiracoesRemotas @Inject constructor(
    private val api: PortalApi,
    private val sessao: SessaoRemota
): RepositorioDeInspiracoes {
    private val jsonErro = Json { ignoreUnknownKeys = true }

    private fun parsearErro(rawBody: String?): ErroApiDto? {
        if (rawBody.isNullOrBlank()) return null
        return runCatching { jsonErro.decodeFromString<ErroApiDto>(rawBody) }.getOrNull()
    }

    override suspend fun obterInspiracaoDiariaGratuita(): Reflexao {
        val dia = LocalDate.now(ZoneId.of("America/Manaus"))
        val indice = dia.toEpochDay().rem(5).toInt()
        val local = ConteudoEditorial.cartoes[indice]
        val versaoInicial = sessao.versao
        if (sessao.idToken.isNullOrBlank()) return local
        return runCatching {
            val dto = api.obterInspiracaoDiaria()
            if (sessao.versao != versaoInicial) local else dto.cartao.toReflexao()
        }.getOrDefault(local)
    }

    suspend fun consultarSaldo(snapshot: SessaoRemotaSnapshot? = null): Int? {
        val sessaoInicial = snapshot ?: sessao.snapshot() ?: return null
        return runCatching {
            val res = api.consultarSaldo("Bearer ${sessaoInicial.token}")
            if (!sessao.estaAtiva(sessaoInicial)) null else res.disponivel
        }.onFailure { if (it is CancellationException) throw it }.getOrNull()
    }

    suspend fun iniciarCheckout(productId: String, chaveIdempotencia: String = UUID.randomUUID().toString()): Pair<String, String>? {
        val versaoInicial = sessao.versao
        if (sessao.idToken.isNullOrBlank() || productId !in listOf("creditos_5", "creditos_15", "creditos_30")) return null
        val resposta = runCatching { api.criarCheckout(chaveIdempotencia, CriarCheckoutDto(productId)) }.getOrNull()
        if (sessao.versao != versaoInicial) return null
        val item = resposta?.body() ?: return null
        val url = item.urlPagamento ?: return null
        val endereco = runCatching { java.net.URI(url) }.getOrNull() ?: return null
        if (endereco.scheme != "https" || endereco.host != "checkout.sumup.com") return null
        return item.compraId to url
    }

    /**
     * [chaveIdempotencia] deve ser gerada UMA vez pelo chamador e reutilizada em retentativas,
     * garantindo que o backend não processe a verificação mais de uma vez para a mesma compra.
     */
    suspend fun verificarCheckout(compraId: String, chaveIdempotencia: String): Boolean {
        val versaoInicial = sessao.versao
        if (sessao.idToken.isNullOrBlank()) return false
        val resposta = runCatching {
            api.verificarCompra(chaveIdempotencia, VerificarCompraDto(compraId = compraId))
        }.getOrNull() ?: return false
        if (sessao.versao != versaoInicial) return false
        return resposta.isSuccessful && resposta.body()?.status == "VERIFIED"
    }

    override suspend fun solicitarExtra(tema: Tema, chaveIdempotente: String): ResultadoGeracao {
        return solicitarExtraComRetomada(tema, chaveIdempotente, aoObterGeracaoId = { true })
    }

    suspend fun solicitarExtraComRetomada(
        tema: Tema,
        chaveIdempotente: String,
        aoObterGeracaoId: suspend (String) -> Boolean,
        snapshot: SessaoRemotaSnapshot? = null
    ): ResultadoGeracao {
        val sessaoInicial = snapshot ?: sessao.snapshot() ?: return ResultadoGeracao.Indisponivel
        val versaoInicial = sessaoInicial.versao
        var geracaoIdAtual: String? = null
        try {
            if (!sessao.estaAtiva(sessaoInicial)) return ResultadoGeracao.Indisponivel
            val response = api.solicitarGeracaoExtra(
                chaveIdempotente,
                SolicitarGeracaoDto(tema.name.lowercase()),
                "Bearer ${sessaoInicial.token}"
            )
            if (!sessao.estaAtiva(sessaoInicial)) return ResultadoGeracao.Indisponivel
            if (!response.isSuccessful) {
                return classificarErroHttp(response.code(), response.errorBody()?.string())
            }
            val initialState = response.body() ?: return ResultadoGeracao.Indisponivel
            if (initialState.estado == "PENDING") {
                geracaoIdAtual = initialState.geracaoId
                if (!aoObterGeracaoId(initialState.geracaoId)) return ResultadoGeracao.Indisponivel
            }
            return aguardarConclusao(initialState, sessaoInicial, preservar404 = true)
        } catch (e: HttpException) {
            return if (geracaoIdAtual != null && e.code() >= 500) {
                ResultadoGeracao.Pendente(geracaoIdAtual)
            } else {
                classificarErroHttp(e.code(), e.response()?.errorBody()?.string())
            }
        } catch (_: Exception) {
            return if (geracaoIdAtual != null) ResultadoGeracao.Pendente(geracaoIdAtual) else ResultadoGeracao.Indisponivel
        }
    }

    suspend fun retomarGeracao(geracaoId: String, snapshot: SessaoRemotaSnapshot? = null): ResultadoGeracao {
        val sessaoInicial = snapshot ?: sessao.snapshot() ?: return ResultadoGeracao.Indisponivel
        return try {
            if (!sessao.estaAtiva(sessaoInicial)) return ResultadoGeracao.Indisponivel
            val state = api.consultarGeracao(geracaoId, "Bearer ${sessaoInicial.token}")
            if (!sessao.estaAtiva(sessaoInicial)) return ResultadoGeracao.Indisponivel
            aguardarConclusao(state, sessaoInicial, preservar404 = false)
        } catch (e: HttpException) {
            if (e.code() == 404) ResultadoGeracao.OperacaoNaoEncontrada
            else classificarErroHttp(e.code(), e.response()?.errorBody()?.string())
        } catch (_: Exception) {
            ResultadoGeracao.Pendente(geracaoId)
        }
    }

    private suspend fun aguardarConclusao(
        estadoInicial: EstadoGeracaoDto,
        sessaoInicial: SessaoRemotaSnapshot,
        preservar404: Boolean
    ): ResultadoGeracao {
        var state = estadoInicial
        repeat(12) {
            if (state.estado != "PENDING") return@repeat
            delay(1000)
            if (!sessao.estaAtiva(sessaoInicial)) return ResultadoGeracao.Indisponivel
            state = try {
                api.consultarGeracao(state.geracaoId, "Bearer ${sessaoInicial.token}")
            } catch (e: HttpException) {
                if (e.code() == 404) {
                    return if (preservar404) ResultadoGeracao.Pendente(state.geracaoId)
                    else ResultadoGeracao.OperacaoNaoEncontrada
                }
                throw e
            }
            if (!sessao.estaAtiva(sessaoInicial)) return ResultadoGeracao.Indisponivel
        }
        return when {
            state.estado == "PENDING" -> ResultadoGeracao.Pendente(state.geracaoId)
            state.estado == "SUCCEEDED" && state.creditosConsumidos == 1 && state.cartao != null -> {
                val novoSaldo = consultarSaldo(sessaoInicial)
                if (!sessao.estaAtiva(sessaoInicial)) ResultadoGeracao.Indisponivel
                else ResultadoGeracao.Concluida(state.cartao.toReflexao(), novoSaldo)
            }
            state.estado == "FAILED" -> ResultadoGeracao.FalhaTerminal
            else -> ResultadoGeracao.Indisponivel
        }
    }

    private fun classificarErroHttp(statusCode: Int, rawBody: String?): ResultadoGeracao {
        val erro = parsearErro(rawBody)
        return when (statusCode) {
            409 -> when (erro?.codigo) {
                "INSUFFICIENT_CREDITS" -> ResultadoGeracao.SaldoInsuficiente
                "CONFLICT" -> ResultadoGeracao.Conflito(
                    erro.mensagem.takeIf { it.isNotBlank() }
                        ?: "Já existe uma solicitação diferente para esta chave de operação."
                )
                else -> ResultadoGeracao.Indisponivel
            }
            429, 503 -> ResultadoGeracao.Indisponivel
            else -> ResultadoGeracao.Indisponivel
        }
    }
}

private fun CartaoDto.toReflexao(): Reflexao = Reflexao(
    id, Tema.values().firstOrNull { it.name.equals(tema, ignoreCase = true) } ?: Tema.ESPERANCA,
    mensagem, ReferenciaBiblica(referencia.livro, referencia.capitulo, referencia.versiculo),
    titulo, reflexao, pergunta
)
