package br.com.portaldaspalavras.data.remote

import retrofit2.converter.kotlinx.serialization.asConverterFactory
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import br.com.portaldaspalavras.data.BuildConfig
import java.io.IOException

data class SessaoRemotaSnapshot(val versao: Long, val token: String, val identidade: String?)

/** O ID token só existe em memória; a aplicação nunca usa chave Gemini ou SumUp. */
@Singleton
class SessaoRemota @Inject constructor() {
    @Volatile var idToken: String? = null
        private set
    @Volatile var versao: Long = 0L
        private set
    @Volatile private var identidade: String? = null

    @Synchronized
    fun iniciar(tokenVerificadoPeloProvedor: String) {
        require(tokenVerificadoPeloProvedor.length in 10..8192)
        versao++
        idToken = tokenVerificadoPeloProvedor
        identidade = extrairIdentidade(tokenVerificadoPeloProvedor)
    }

    @Synchronized
    fun sair() {
        versao++
        idToken = null
        identidade = null
    }

    /** Chave estável da conta para isolar estado local (ex.: rascunho de geração pendente) sem expor o token. */
    fun identidadeChave(): String? {
        return identidade?.let { "google_$it" } ?: idToken?.let { token ->
            val digest = java.security.MessageDigest.getInstance("SHA-256").digest(token.toByteArray(Charsets.UTF_8))
            "token_" + digest.take(12).joinToString("") { "%02x".format(it) }
        }
    }

    fun snapshot(): SessaoRemotaSnapshot? = synchronized(this) {
        val token = idToken ?: return@synchronized null
        SessaoRemotaSnapshot(versao, token, identidadeChave())
    }

    fun estaAtiva(snapshot: SessaoRemotaSnapshot): Boolean =
        versao == snapshot.versao && idToken == snapshot.token

    private fun extrairIdentidade(token: String): String? = runCatching {
        val partes = token.split('.')
        require(partes.size == 3)
        val dados = android.util.Base64.decode(partes[1], android.util.Base64.URL_SAFE or android.util.Base64.NO_WRAP)
        org.json.JSONObject(String(dados, Charsets.UTF_8)).getString("sub")
            .takeIf { it.isNotBlank() && it.length <= 160 }
    }.getOrNull()
}

@Module
@InstallIn(SingletonComponent::class)
object ConexaoPortal {
    @Provides @Singleton
    fun api(session: SessaoRemota): PortalApi {
        val http = OkHttpClient.Builder().addInterceptor { chain ->
            val token = session.idToken
            val request = chain.request().newBuilder()
            val explicit = request.build().header("Authorization")
            if (!explicit.isNullOrBlank() && (token.isNullOrBlank() || explicit != "Bearer $token")) {
                throw IOException("Sessão alterada antes do envio")
            }
            if (explicit.isNullOrBlank() && !token.isNullOrBlank()) request.header("Authorization", "Bearer $token")
            chain.proceed(request.build())
        }.build()
        val json = Json { ignoreUnknownKeys = false; explicitNulls = false }
        return Retrofit.Builder().baseUrl(BuildConfig.API_BASE_URL)
            .client(http).addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
            .build().create(PortalApi::class.java)
    }
}
