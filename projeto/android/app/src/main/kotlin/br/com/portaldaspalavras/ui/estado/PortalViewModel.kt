package br.com.portaldaspalavras.ui.estado

import android.content.Context
import android.net.Uri
import androidx.compose.runtime.*
import br.com.portaldaspalavras.BuildConfig
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import br.com.portaldaspalavras.data.remote.SessaoRemota
import br.com.portaldaspalavras.data.remote.SessaoRemotaSnapshot
import br.com.portaldaspalavras.data.repository.InspiracoesRemotas
import br.com.portaldaspalavras.domain.*
import dagger.hilt.android.lifecycle.HiltViewModel
import dagger.hilt.android.qualifiers.ApplicationContext
import java.util.UUID
import org.json.JSONObject
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import javax.inject.Inject
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

@HiltViewModel
class PortalViewModel @Inject constructor(
    private val notasRepositorio: RepositorioDeNotas,
    private val favoritosRepositorio: RepositorioDeFavoritos,
    private val acervo: RepositorioDeAcervo,
    private val inspiracoes: InspiracoesRemotas,
    private val sessao: SessaoRemota,
    @ApplicationContext private val context: Context
): ViewModel() {
    val notas = notasRepositorio.observarNotas().stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())
    val favoritos = favoritosRepositorio.observarFavoritos().stateIn(viewModelScope, SharingStarted.WhileSubscribed(5000), emptyList())

    var temaEscuro by mutableStateOf(context.getSharedPreferences("portal-preferencias", Context.MODE_PRIVATE)
        .getBoolean("escuro", false))
        private set
    var fonteLeitura by mutableFloatStateOf(context.getSharedPreferences("portal-preferencias", Context.MODE_PRIVATE)
        .getFloat("fonte", 18f))
        private set
    var numeroCartoes by mutableIntStateOf(7)
        private set
    var saldo by mutableStateOf<Int?>(null)
        private set
    var inspiracaoDiaria by mutableStateOf<Reflexao?>(null)
        private set
    var geracaoAdicional by mutableStateOf<Reflexao?>(null)
        private set
    var mensagem by mutableStateOf<String?>(null)
        private set
    var mostrarCompra by mutableStateOf(false)
        private set
    val checkoutHabilitado: Boolean get() = BuildConfig.SUMUP_SANDBOX_UI_ENABLED && autenticado
    var urlPagamento by mutableStateOf<String?>(null)
        private set
    var idCompra by mutableStateOf<String?>(null)
        private set
    /** Chave de idempotência da última verificação de compra. Reutilizada em retentativas
     *  para evitar dupla confirmação no backend (RFC 7231 / decisão GEN-02). */
    private var chaveIdempotenciaVerificacao: String? = null
    var estadoPagamento by mutableStateOf<String?>(null)
        private set
    var autenticado by mutableStateOf(false)
        private set
    var carregando by mutableStateOf(false)
        private set
    var hinos by mutableStateOf<List<HinoResumo>>(emptyList())
        private set
    var detalheHino by mutableStateOf<DetalheHino?>(null)
        private set
    var versiculos by mutableStateOf<List<Versiculo>>(emptyList())
        private set
    var numeroVersiculos by mutableIntStateOf(0)
        private set
    private var capitulosVisiveis = 3
    var leituraAtual by mutableStateOf<ReferenciaBiblica?>(null)
        private set

    private val rascunhos = context.getSharedPreferences("portal-rascunhos-locais", Context.MODE_PRIVATE)
    private val idRascunho = rascunhos.getString("rascunho_atual", null)
    private val conteudoRascunho = runCatching {
        idRascunho?.let { rascunhos.getString("nota_$it", null) }?.let(::JSONObject)
    }.getOrNull()
    var notaId by mutableStateOf(idRascunho ?: "")
        private set
    var notaTitulo by mutableStateOf(conteudoRascunho?.optString("titulo") ?: "")
        private set
    var notaTexto by mutableStateOf(conteudoRascunho?.optString("texto") ?: "")
        private set
    var notaHistorico by mutableStateOf<List<Nota>>(emptyList())
        private set
    private var notaAlterada = conteudoRascunho != null
    private var salvamento: Job? = null
    private val mutexSalvamentoNotas = Mutex()

    private val geracoesPendentes = context.getSharedPreferences("portal-geracao-pendente", Context.MODE_PRIVATE)
    private var sessaoVersao = 0L
    private var jobDiaria: Job? = null
    private var jobSaldo: Job? = null
    private var jobGeracao: Job? = null
    private var jobCompra: Job? = null
    private var sequenciaConsultaSaldo = 0L

    private companion object {
        /** Bloqueio de processo: recriar o ViewModel não pode liberar uma chave cuja remoção falhou. */
        private val coordenadorLimpeza = Any()
        val pendenciasEmLimpeza = mutableSetOf<String>()
        val estadosLimpeza = mutableMapOf<String, EstadoLimpeza>()
    }

    private class EstadoLimpeza {
        val mutex = Mutex()
        var participantes = 0
        var falhou = false
    }

    init {
        atualizarDiaria()
        if (notaAlterada) salvarNotaAgora()
    }

    private fun chavePendenciaConta(identidade: String? = sessao.identidadeChave()): String? =
        identidade?.let { "pendente_$it" }

    private fun lerGeracaoPendente(chaveConta: String? = chavePendenciaConta()): Triple<String, Tema, String?>? {
        chaveConta ?: return null
        val bruto = geracoesPendentes.getString(chaveConta, null) ?: return null
        return runCatching {
            val obj = JSONObject(bruto)
            val chave = obj.getString("chave")
            val tema = Tema.valueOf(obj.getString("tema"))
            val geracaoId = obj.optString("geracaoId").takeIf { it.isNotBlank() }
            Triple(chave, tema, geracaoId)
        }.getOrNull()
    }

    private suspend fun salvarGeracaoPendente(chaveConta: String?, chave: String, tema: Tema, geracaoId: String?): Boolean =
        withContext(Dispatchers.IO) {
            chaveConta ?: return@withContext false
            val obj = JSONObject()
                .put("chave", chave)
                .put("tema", tema.name)
                .put("geracaoId", geracaoId ?: "")
            // A chave precisa estar persistida antes do POST para sobreviver a uma morte do processo.
            geracoesPendentes.edit().putString(chaveConta, obj.toString()).commit()
        }

    private fun limpezaBloqueada(chaveConta: String): Boolean = synchronized(coordenadorLimpeza) {
        chaveConta in pendenciasEmLimpeza
    }

    private suspend fun limparGeracaoPendente(chaveConta: String?): Boolean {
        chaveConta ?: return false
        val estado = synchronized(coordenadorLimpeza) {
            pendenciasEmLimpeza.add(chaveConta)
            estadosLimpeza.getOrPut(chaveConta) { EstadoLimpeza() }.also { it.participantes++ }
        }
        var registrado = true
        return try {
            estado.mutex.withLock {
                val marcador = "limpeza_$chaveConta"
                val sucesso = withContext(Dispatchers.IO) {
                    val marcado = geracoesPendentes.edit().putBoolean(marcador, true).commit()
                    if (!marcado) false
                    else {
                        val removido = geracoesPendentes.edit().remove(chaveConta).commit()
                        removido && geracoesPendentes.edit().remove(marcador).commit()
                    }
                }
                synchronized(coordenadorLimpeza) {
                    if (!sucesso) estado.falhou = true
                    estado.participantes--
                    registrado = false
                    if (estado.participantes == 0) {
                        if (estado.falhou) pendenciasEmLimpeza.add(chaveConta)
                        else pendenciasEmLimpeza.remove(chaveConta)
                        estadosLimpeza.remove(chaveConta)
                    }
                    sucesso && !estado.falhou
                }
            }
        } finally {
            if (registrado) synchronized(coordenadorLimpeza) {
                estado.falhou = true
                estado.participantes--
                if (estado.participantes == 0) {
                    pendenciasEmLimpeza.add(chaveConta)
                    estadosLimpeza.remove(chaveConta)
                }
            }
        }
    }

    private fun cancelarOperacoesRemotas() {
        jobDiaria?.cancel()
        jobSaldo?.cancel()
        jobGeracao?.cancel()
        jobCompra?.cancel()
        jobDiaria = null
        jobSaldo = null
        jobGeracao = null
        jobCompra = null
    }

    private fun limparEstadoDaConta() {
        saldo = null
        inspiracaoDiaria = null
        mensagem = null
        geracaoAdicional = null
        mostrarCompra = false
        idCompra = null
        urlPagamento = null
        estadoPagamento = null
        chaveIdempotenciaVerificacao = null
        carregando = false
    }

    fun atualizarDiaria() {
        val versao = sessaoVersao
        jobDiaria?.cancel()
        jobDiaria = viewModelScope.launch {
            val diaria = inspiracoes.obterInspiracaoDiariaGratuita()
            if (sessaoVersao != versao) return@launch
            inspiracaoDiaria = diaria
            consultarSaldo()
        }
    }

    fun consultarSaldo(snapshot: SessaoRemotaSnapshot? = null) {
        val versao = sessaoVersao
        val sequencia = ++sequenciaConsultaSaldo
        jobSaldo?.cancel()
        jobSaldo = viewModelScope.launch {
            val novoSaldo = inspiracoes.consultarSaldo(snapshot)
            if (sessaoVersao != versao || sequenciaConsultaSaldo != sequencia) return@launch
            saldo = novoSaldo
        }
    }

    private fun invalidarConsultasDeSaldo() {
        sequenciaConsultaSaldo++
        jobSaldo?.cancel()
    }

    fun mudarTema(escuro: Boolean) {
        temaEscuro = escuro
        context.getSharedPreferences("portal-preferencias", Context.MODE_PRIVATE).edit().putBoolean("escuro", escuro).apply()
    }
    fun ajustarFonte(tamanho: Float) {
        fonteLeitura = tamanho.coerceIn(15f, 28f)
        context.getSharedPreferences("portal-preferencias", Context.MODE_PRIVATE).edit().putFloat("fonte", fonteLeitura).apply()
    }
    fun gerarNovos() {
        if (numeroCartoes < 21) numeroCartoes += 7
    }

    fun solicitarExtra(tema: Tema) {
        if (!autenticado) { mensagem = "Entre com sua conta Google para utilizar créditos."; return }
        if (jobGeracao?.isActive == true) {
            mensagem = "Já existe uma geração em andamento. Aguarde a conclusão."
            return
        }
        val snapshot = sessao.snapshot()
        val chaveConta = chavePendenciaConta(snapshot?.identidade)
        val pendente = lerGeracaoPendente(chaveConta)
        if (chaveConta != null && limpezaBloqueada(chaveConta)) {
            val versaoLimpeza = sessaoVersao
            viewModelScope.launch {
                val limpa = limparGeracaoPendente(chaveConta)
                if (sessaoVersao == versaoLimpeza && chaveConta == chavePendenciaConta(sessao.snapshot()?.identidade)) {
                    mensagem = if (limpa) "Solicitação anterior limpa. Toque novamente para gerar outra reflexão."
                    else "Não foi possível limpar a solicitação anterior. Tente novamente."
                }
            }
            return
        }
        // Prioriza a retomada de operação pendente mesmo que o saldo disponível local seja 0.
        if (pendente == null && saldo == 0) {
            mostrarCompra = true
            return
        }
        val versao = sessaoVersao
        val chaveOperacao = if (pendente != null) {
            pendente.first
        } else {
            UUID.randomUUID().toString()
        }
        val temaOperacao = pendente?.second ?: tema
        val geracaoIdExistente = pendente?.third

        jobGeracao = viewModelScope.launch {
            carregando = true
            try {
                if (geracaoIdExistente == null && !salvarGeracaoPendente(chaveConta, chaveOperacao, temaOperacao, null)) {
                    mensagem = "Não foi possível salvar a solicitação localmente. Tente novamente."
                    return@launch
                }
                val result = if (geracaoIdExistente != null) {
                    inspiracoes.retomarGeracao(geracaoIdExistente, snapshot)
                } else {
                    inspiracoes.solicitarExtraComRetomada(temaOperacao, chaveOperacao, { novoId ->
                        if (sessaoVersao == versao) {
                            salvarGeracaoPendente(chaveConta, chaveOperacao, temaOperacao, novoId)
                        } else false
                    }, snapshot)
                }
                if (sessaoVersao != versao) return@launch
                when (result) {
                    is ResultadoGeracao.Concluida -> {
                        val limpa = limparGeracaoPendente(chaveConta)
                        invalidarConsultasDeSaldo()
                        geracaoAdicional = result.reflexao
                        saldo = result.saldoRestante
                        if (result.saldoRestante == null) consultarSaldo(snapshot)
                        if (!limpa) mensagem = "Reflexão concluída, mas a limpeza local precisa ser repetida."
                    }
                    is ResultadoGeracao.Pendente -> {
                        if (salvarGeracaoPendente(chaveConta, chaveOperacao, temaOperacao, result.geracaoId)) {
                            mensagem = "Sua reflexão ainda está sendo preparada. Toque novamente para retomar sem novo débito."
                        } else {
                            mensagem = "A reflexão continua no servidor, mas não foi possível salvar a retomada local. Tente novamente."
                        }
                    }
                    ResultadoGeracao.SaldoInsuficiente -> {
                        val limpa = limparGeracaoPendente(chaveConta)
                        saldo = 0
                        if (limpa) mostrarCompra = true
                        else mensagem = "Não foi possível limpar a solicitação local antes de abrir a compra."
                    }
                    is ResultadoGeracao.Conflito -> {
                        mensagem = if (limparGeracaoPendente(chaveConta)) result.mensagemPt
                        else "Não foi possível limpar a solicitação local. Tente novamente antes de iniciar outra geração."
                    }
                    ResultadoGeracao.FalhaTerminal -> {
                        mensagem = if (limparGeracaoPendente(chaveConta)) {
                            "A geração não foi concluída; nenhum crédito foi consumido. Tente novamente."
                        } else "Não foi possível limpar a solicitação encerrada. Tente novamente para concluir a limpeza."
                        saldo = null
                        consultarSaldo(snapshot)
                    }
                    ResultadoGeracao.OperacaoNaoEncontrada -> {
                        mensagem = if (limparGeracaoPendente(chaveConta)) {
                            "A solicitação pendente expirou; nenhum novo débito foi feito. Tente novamente."
                        } else "Não foi possível limpar a solicitação expirada. Tente novamente para concluir a limpeza."
                    }
                    ResultadoGeracao.Indisponivel -> {
                        mensagem = "Não foi possível gerar uma nova reflexão agora. Se a solicitação foi recebida, a próxima tentativa retomará sem novo débito."
                    }
                }
            } finally {
                if (sessaoVersao == versao) carregando = false
            }
        }
    }

    fun fecharCompra() { mostrarCompra = false }
    fun iniciarCompra(produto: String) {
        if (!checkoutHabilitado) {
            mensagem = "O pagamento ainda não está disponível nesta versão."
            return
        }
        val versao = sessaoVersao
        jobCompra?.cancel()
        jobCompra = viewModelScope.launch {
            carregando = true
            try {
                val checkout = inspiracoes.iniciarCheckout(produto)
                if (sessaoVersao != versao) return@launch
                if (checkout == null) mensagem = "Não foi possível iniciar o pagamento."
                else {
                    idCompra = checkout.first
                    urlPagamento = checkout.second
                    chaveIdempotenciaVerificacao = null
                    estadoPagamento = "Checkout criado em ambiente de testes."
                }
            } finally {
                if (sessaoVersao == versao) carregando = false
            }
        }
    }

    fun verificarCompra() {
        val identificador = idCompra ?: return
        val versao = sessaoVersao
        // Reutiliza a mesma chave de idempotência para evitar dupla confirmação no backend.
        val chave = chaveIdempotenciaVerificacao ?: UUID.randomUUID().toString().also { chaveIdempotenciaVerificacao = it }
        jobCompra?.cancel()
        jobCompra = viewModelScope.launch {
            val confirmada = inspiracoes.verificarCheckout(identificador, chave)
            if (sessaoVersao != versao) return@launch
            estadoPagamento = if (confirmada) "Pagamento verificado pelo servidor." else "Pagamento ainda não confirmado."
            if (confirmada) { chaveIdempotenciaVerificacao = null; consultarSaldo(); mostrarCompra = false }
        }
    }

    fun limparMensagem() { mensagem = null }
    fun mostrarAviso(texto: String) { mensagem = texto }
    fun entrar(token: String) {
        sessaoVersao++
        cancelarOperacoesRemotas()
        limparEstadoDaConta()
        sessao.iniciar(token)
        autenticado = true
        atualizarDiaria()
    }
    fun sair() {
        sessaoVersao++
        cancelarOperacoesRemotas()
        sessao.sair()
        autenticado = false
        limparEstadoDaConta()
        mensagem = "Sessão encerrada."
        atualizarDiaria()
    }

    fun buscarHinos(hinario: String, filtro: String) = viewModelScope.launch {
        hinos = acervo.listarHinos(hinario, filtro)
    }
    fun importarLetras(uri: Uri) = viewModelScope.launch {
        carregando = true
        try {
            val json = kotlinx.coroutines.withContext(kotlinx.coroutines.Dispatchers.IO) {
                context.contentResolver.openInputStream(uri)?.use { stream ->
                    lerUtf8ComLimite(stream, 5_000_000)
                } ?: error("Não foi possível abrir o arquivo selecionado.")
            }
            val quantidade = acervo.importarLetrasPessoais(json)
            mensagem = "$quantidade letras importadas no armazenamento local deste aparelho."
        } catch (erro: Exception) {
            mensagem = erro.message?.takeIf { it.isNotBlank() }
                ?: "Não foi possível importar as letras selecionadas."
        } finally { carregando = false }
    }
    fun abrirHino(hinario: String, numero: Int) = viewModelScope.launch {
        detalheHino = withContext(Dispatchers.IO) { acervo.detalheHino(hinario, numero) }
    }
    fun quantidadeVersiculos(livro: String, capitulo: Int) = viewModelScope.launch {
        numeroVersiculos = 0
        numeroVersiculos = acervo.numeroDeVersiculos(livro, capitulo)
    }
    fun abrirBiblia(ref: ReferenciaBiblica) = viewModelScope.launch {
        leituraAtual = ref
        detalheHino = null
        capitulosVisiveis = 3
        versiculos = acervo.lerDe(ref, capitulosVisiveis)
    }
    fun carregarProximosCapitulos() = viewModelScope.launch {
        val referencia = leituraAtual ?: return@launch
        capitulosVisiveis += 3
        versiculos = acervo.lerDe(referencia, capitulosVisiveis)
    }
    fun abrirLeituraHino(hinario: String, numero: Int) = viewModelScope.launch {
        leituraAtual = null
        detalheHino = withContext(Dispatchers.IO) { acervo.detalheHino(hinario, numero) }
    }
    fun alternarFavorito(tipo: String, referencia: String, titulo: String) = viewModelScope.launch {
        favoritosRepositorio.alternar(tipo, referencia, titulo)
    }

    private fun registrarRascunho() {
        if (notaId.isBlank()) notaId = UUID.randomUUID().toString()
        val dados = JSONObject().put("titulo", notaTitulo).put("texto", notaTexto).toString()
        rascunhos.edit().putString("nota_$notaId", dados).putString("rascunho_atual", notaId).apply()
        notaAlterada = true
    }

    private fun restaurarRascunho(id: String, titulo: String, texto: String) {
        val dados = runCatching { rascunhos.getString("nota_$id", null)?.let(::JSONObject) }.getOrNull()
        notaId = id
        notaTitulo = dados?.optString("titulo") ?: titulo
        notaTexto = dados?.optString("texto") ?: texto
        notaAlterada = dados != null
    }

    fun novaNota() {
        salvarNotaAgora()
        salvamento?.cancel()
        notaId = ""; notaTitulo = ""; notaTexto = ""; notaAlterada = false
        notaHistorico = emptyList()
        rascunhos.edit().remove("rascunho_atual").apply()
    }
    fun editarNota(nota: Nota) {
        salvarNotaAgora()
        salvamento?.cancel()
        restaurarRascunho(nota.id, nota.titulo, nota.texto)
        notaHistorico = emptyList()
        rascunhos.edit().putString("rascunho_atual", nota.id).apply()
    }
    fun mudarTitulo(texto: String) { notaTitulo = texto; registrarRascunho(); agendarSalvamento() }
    fun mudarTexto(texto: String) { notaTexto = texto; registrarRascunho(); agendarSalvamento() }
    private fun agendarSalvamento() {
        salvamento?.cancel()
        salvamento = viewModelScope.launch { delay(650); salvarNotaAgora() }
    }
    fun salvarNotaAgora() {
        salvamento?.cancel()
        if (!notaAlterada || (notaTitulo.isBlank() && notaTexto.isBlank())) return
        val identificador = notaId
        val titulo = notaTitulo
        val texto = notaTexto
        val snapshot = JSONObject().put("titulo", titulo).put("texto", texto).toString()
        notaAlterada = false
        // UNDISTPATCHED enfileira as revisões na ordem de captura; mutex evita reordenar gravações.
        viewModelScope.launch(start = CoroutineStart.UNDISPATCHED) {
            mutexSalvamentoNotas.withLock {
                runCatching { notasRepositorio.salvar(identificador, titulo, texto) }
                    .onSuccess {
                        // Só remove o backup se ele ainda representa a última edição persistida.
                        if (rascunhos.getString("nota_$identificador", null) == snapshot) {
                            val editor = rascunhos.edit().remove("nota_$identificador")
                            if (rascunhos.getString("rascunho_atual", null) == identificador) {
                                editor.remove("rascunho_atual")
                            }
                            editor.apply()
                        }
                    }
                    .onFailure {
                        mensagem = "Não foi possível salvar a anotação. O rascunho local foi preservado."
                        if (notaId == identificador) notaAlterada = true
                    }
            }
        }
    }
    fun removerNota(id: String) = viewModelScope.launch {
        runCatching { notasRepositorio.excluirLogicamente(id) }
            .onFailure { mensagem = "Não foi possível excluir a anotação." }
        if (notaId == id) { notaId = ""; notaTitulo = ""; notaTexto = "" }
    }
    fun carregarHistorico() = viewModelScope.launch {
        val repo = notasRepositorio as? br.com.portaldaspalavras.data.repository.RepositorioNotasRoom
        if (repo != null && notaId.isNotBlank()) notaHistorico = repo.historico(notaId)
    }
    fun textoParaExportar(aoTexto: (String) -> Unit) = viewModelScope.launch {
        salvarNotaAgora()
        // Salvar nota é assíncrono; exportar o conteúdo atual para não perder últimas edições.
        aoTexto("# $notaTitulo\n\n$notaTexto")
    }
}
