package br.com.portaldaspalavras.ui

import android.app.Activity
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.LibraryBooks
import androidx.compose.material.icons.automirrored.filled.MenuBook
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import androidx.core.view.WindowInsetsControllerCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.viewmodel.compose.viewModel
import br.com.portaldaspalavras.domain.*
import br.com.portaldaspalavras.ui.componentes.CabecalhoPortal
import br.com.portaldaspalavras.ui.componentes.ModalCreditos
import br.com.portaldaspalavras.ui.estado.PortalViewModel
import br.com.portaldaspalavras.ui.telas.*

private enum class Destino(val titulo: String) {
    INICIO("Início"), BIBLIA("Bíblia"), HINARIOS("Hinários"),
    FAVORITOS("Favoritos"), ANOTACOES("Anotações"), LEITURA("Leitura"),
    TERMOS("Termos e direitos autorais")
}
private val abas = listOf(Destino.INICIO, Destino.BIBLIA, Destino.HINARIOS, Destino.FAVORITOS, Destino.ANOTACOES)

@Composable
private fun IconeAba(destino: Destino) {
    val icon = when(destino) {
        Destino.INICIO -> Icons.Default.Home
        Destino.BIBLIA -> Icons.AutoMirrored.Filled.MenuBook
        Destino.HINARIOS -> Icons.AutoMirrored.Filled.LibraryBooks
        Destino.FAVORITOS -> Icons.Default.Favorite
        Destino.ANOTACOES -> Icons.Default.Edit
        Destino.LEITURA -> Icons.AutoMirrored.Filled.MenuBook
        Destino.TERMOS -> Icons.Default.Info
    }
    Icon(icon, contentDescription = destino.titulo)
}

/** Telas da aplicação com fluxos reais de Room e leitura do acervo autorizado. */
@Composable
fun TelasPortal(vm: PortalViewModel = viewModel()) {
    var destino by remember { mutableStateOf(Destino.INICIO) }
    var origemDaLeitura by remember { mutableStateOf(Destino.BIBLIA) }
    var origemDosTermos by remember { mutableStateOf(Destino.INICIO) }
    val notas by vm.notas.collectAsState()
    val favoritos by vm.favoritos.collectAsState()
    val lifecycleOwner = LocalLifecycleOwner.current
    val view = LocalView.current
    SideEffect {
        val activity = view.context as? Activity
        activity?.let {
            WindowInsetsControllerCompat(it.window, view).apply {
                isAppearanceLightStatusBars = !vm.temaEscuro
                isAppearanceLightNavigationBars = !vm.temaEscuro
            }
        }
    }
    DisposableEffect(lifecycleOwner) {
        val observador = LifecycleEventObserver { _, evento ->
            if (evento == Lifecycle.Event.ON_RESUME) vm.atualizarDiaria()
        }
        lifecycleOwner.lifecycle.addObserver(observador)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observador) }
    }
    val navegar: (Destino) -> Unit = { novo ->
        if (destino == Destino.ANOTACOES && novo != destino) vm.salvarNotaAgora()
        destino = novo
    }
    TemaPortal(escuro = vm.temaEscuro) {
        BoxWithConstraints {
            val largo = maxWidth >= 600.dp
            Scaffold(topBar = {
                CabecalhoPortal(saldoConfirmado = vm.saldo, autenticado = vm.autenticado,
                    temaEscuro = vm.temaEscuro, aoTema = vm::mudarTema,
                    aoEntrar = vm::entrar, aoSair = vm::sair,
                    aoMensagem = { vm.mostrarAviso(it) },
                    aoAbrirTermos = { if (destino != Destino.TERMOS) { origemDosTermos = destino; navegar(Destino.TERMOS) } })
            }, bottomBar = {
                if (!largo) NavigationBar {
                    abas.forEach { aba -> NavigationBarItem(
                        selected = destino == aba,
                        modifier = Modifier.testTag("destino_${aba.name}"),
                        onClick = { navegar(aba) },
                        icon = { IconeAba(aba) },
                        label = { Text(aba.titulo) }
                    ) }
                }
            }) { paddings ->
                Row(Modifier.fillMaxSize().padding(paddings)) {
                    if (largo) NavigationRail {
                        abas.forEach { aba -> NavigationRailItem(selected = destino == aba,
                            modifier = Modifier.testTag("destino_${aba.name}"),
                            onClick = { navegar(aba) }, icon = { IconeAba(aba) },
                            label = { Text(aba.titulo) }) }
                    }
                    Box(Modifier.fillMaxHeight().weight(1f).padding(12.dp)) {
                        when (destino) {
                            Destino.INICIO -> InicioScreen(vm.inspiracaoDiaria, vm.numeroCartoes,
                                vm.geracaoAdicional, vm.carregando, favoritos,
                                aoExpandir = vm::gerarNovos, aoSolicitarExtra = vm::solicitarExtra,
                                aoFavoritar = { r -> vm.alternarFavorito("reflexao", r.id, r.mensagem.take(45)) })
                            Destino.BIBLIA -> BibliaScreen(BibliaCatalogo.livros, vm.numeroVersiculos,
                                aoSelecionarCapitulo = vm::quantidadeVersiculos,
                                aoLer = { vm.abrirBiblia(it); origemDaLeitura = Destino.BIBLIA; navegar(Destino.LEITURA) })
                            Destino.HINARIOS -> HinariosScreen(vm.hinos, vm::buscarHinos,
                                aoLer = { h, n -> vm.abrirLeituraHino(h,n); origemDaLeitura = Destino.HINARIOS; navegar(Destino.LEITURA) },
                                aoTermos = { origemDosTermos = Destino.HINARIOS; navegar(Destino.TERMOS) })
                            Destino.LEITURA -> LeituraScreen(vm.versiculos, vm.detalheHino, vm.fonteLeitura,
                                vm::ajustarFonte, aoVoltar = { navegar(origemDaLeitura) },
                                aoFavoritar = vm::alternarFavorito, aoCarregarMais = vm::carregarProximosCapitulos)
                            Destino.TERMOS -> TermosDireitosScreen(aoVoltar = { navegar(origemDosTermos) })
                            Destino.FAVORITOS -> FavoritosScreen(favoritos, aoRemover = {
                                vm.alternarFavorito(it.tipo, it.referencia, it.titulo)
                            })
                            Destino.ANOTACOES -> AnotacoesScreen(notas, vm.notaId,
                                vm.notaTitulo, vm.notaTexto, vm.notaHistorico,
                                aoNova = vm::novaNota, aoEditar = vm::editarNota,
                                aoTitulo = vm::mudarTitulo, aoTexto = vm::mudarTexto,
                                aoSalvar = vm::salvarNotaAgora, aoExcluir = vm::removerNota,
                                aoHistorico = vm::carregarHistorico)
                        }
                    }
                }
            }
        }
        if (vm.mostrarCompra) ModalCreditos(aoFechar = vm::fecharCompra,
            checkoutHabilitado = vm.checkoutHabilitado,
            urlPagamento = vm.urlPagamento, estado = vm.estadoPagamento,
            carregando = vm.carregando, aoIniciar = vm::iniciarCompra,
            aoVerificar = vm::verificarCompra)
        if (vm.mensagem != null) AlertDialog(onDismissRequest = vm::limparMensagem,
            title = { Text("Portal das Palavras") }, text = { Text(vm.mensagem.orEmpty()) },
            confirmButton = { TextButton(onClick = vm::limparMensagem) { Text("Entendi") } })
    }
}
