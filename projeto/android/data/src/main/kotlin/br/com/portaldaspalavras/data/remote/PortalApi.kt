package br.com.portaldaspalavras.data.remote

import kotlinx.serialization.EncodeDefault
import kotlinx.serialization.ExperimentalSerializationApi
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.Path
import retrofit2.http.Query

/* Contrato de referência; não é APK pronto.
 * O token Bearer é inserido por interceptor autenticado; nunca embutir credenciais no APK.
 * Uma resposta com 409 / INSUFFICIENT_CREDITS deve gerar o efeito AbrirModalCreditos.
 */
@Serializable
data class ReferenciaBiblicaDto(
    @SerialName("book_code") val livro: String,
    @SerialName("chapter") val capitulo: Int,
    @SerialName("verse") val versiculo: Int
)

@Serializable
data class CartaoDto(
    val id: String,
    @SerialName("theme") val tema: String,
    @SerialName("title_pt") val titulo: String,
    @SerialName("message_pt") val mensagem: String,
    @SerialName("reflection_pt") val reflexao: String,
    @SerialName("question_pt") val pergunta: String,
    @SerialName("reference") val referencia: ReferenciaBiblicaDto
)

@Serializable
data class SaldoDto(
    @SerialName("balance") val saldo: Int,
    @SerialName("reserved") val reservado: Int,
    @SerialName("available") val disponivel: Int,
    @SerialName("synced_at") val sincronizadoEm: String
)

@Serializable
data class InspiracaoDiariaDto(
    @SerialName("date") val data: String,
    @SerialName("source") val origem: String,
    @SerialName("card") val cartao: CartaoDto,
    @SerialName("cost_credits") val creditosConsumidos: Int,
    @SerialName("reused") val reutilizada: Boolean
)

@Serializable
data class SolicitarGeracaoDto(
    @SerialName("theme") val tema: String,
    @SerialName("reference") val referencia: ReferenciaBiblicaDto? = null
)

@Serializable
data class EstadoGeracaoDto(
    @SerialName("generation_id") val geracaoId: String,
    @SerialName("state") val estado: String,
    @SerialName("charged_credits") val creditosConsumidos: Int,
    @SerialName("card") val cartao: CartaoDto?,
    @SerialName("error") val erro: ErroApiDto?
)

@Serializable
data class ErroApiDto(
    @SerialName("code") val codigo: String,
    @SerialName("message") val mensagem: String,
    @SerialName("request_id") val requisicaoId: String
)

@Serializable
data class PacoteCreditosDto(
    @SerialName("product_id") val produtoId: String,
    @SerialName("credits") val quantidade: Int,
    @SerialName("currency") val moeda: String,
    @SerialName("price_cents") val precoCentavos: Int
)

@Serializable
data class ListaPacotesDto(val items: List<PacoteCreditosDto>)

@Serializable
@OptIn(ExperimentalSerializationApi::class)
data class VerificarCompraDto(
    @EncodeDefault(EncodeDefault.Mode.ALWAYS)
    val provider: String = "sumup",
    @SerialName("purchase_id") val compraId: String
)

@Serializable
data class CriarCheckoutDto(@SerialName("product_id") val produtoId: String)

@Serializable
data class CheckoutDto(
    @SerialName("purchase_id") val compraId: String,
    @SerialName("product_id") val produtoId: String,
    val status: String,
    @SerialName("checkout_url") val urlPagamento: String?,
    @SerialName("price_cents") val precoCentavos: Int,
    val currency: String
)

@Serializable
data class ResultadoCompraDto(
    val status: String,
    @SerialName("credits_granted") val creditosConcedidos: Int,
    @SerialName("transaction_id") val transacaoId: String?
)

@Serializable
data class MovimentacaoDto(
    val id: String,
    val delta: Int,
    val reason: String,
    @SerialName("created_at") val criadoEm: String
)

@Serializable
data class PaginaMovimentacoesDto(
    val items: List<MovimentacaoDto>,
    @SerialName("next_cursor") val proximoCursor: String?
)

interface PortalApi {
    @GET("v1/wallet")
    suspend fun consultarSaldo(@Header("Authorization") authorization: String? = null): SaldoDto

    @GET("v1/wallet/transactions")
    suspend fun listarMovimentacoes(
        @Query("cursor") cursor: String? = null,
        @Query("limit") limite: Int = 25
    ): PaginaMovimentacoesDto

    @POST("v1/daily/refresh")
    suspend fun obterInspiracaoDiaria(): InspiracaoDiariaDto

    @POST("v1/generations/extra")
    suspend fun solicitarGeracaoExtra(
        @Header("Idempotency-Key") chaveIdempotencia: String,
        @Body corpo: SolicitarGeracaoDto,
        @Header("Authorization") authorization: String? = null
    ): Response<EstadoGeracaoDto>

    @GET("v1/generations/{generation_id}")
    suspend fun consultarGeracao(
        @Path("generation_id") geracaoId: String,
        @Header("Authorization") authorization: String? = null
    ): EstadoGeracaoDto

    @GET("v1/purchases/packages")
    suspend fun listarPacotes(): ListaPacotesDto

    @POST("v1/purchases/checkout")
    suspend fun criarCheckout(
        @Header("Idempotency-Key") chave: String,
        @Body corpo: CriarCheckoutDto
    ): Response<CheckoutDto>

    @POST("v1/purchases/verify")
    suspend fun verificarCompra(
        @Header("Idempotency-Key") chaveIdempotencia: String,
        @Body corpo: VerificarCompraDto
    ): Response<ResultadoCompraDto>
}
