package br.com.portaldaspalavras

import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.core.app.ApplicationProvider
import br.com.portaldaspalavras.data.repository.AcervoLocal
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Requer emulador/dispositivo Android real, não roda no teste Kotlin/JVM puro. */
@RunWith(AndroidJUnit4::class)
class PortalFluxosInstrumentadosTest {
    @get:Rule val regra = createAndroidComposeRule<MainActivity>()

    @Test fun inicioAbreEmPortugues() {
        regra.onNodeWithText("Inspiração do dia").assertExists()
    }

    @Test fun bibliotecaExibeLivrosSemContagemNoRotulo() {
        regra.onNodeWithTag("destino_BIBLIA").performClick()
        regra.onNodeWithText("Selecione um livro").assertExists()
        regra.onNodeWithText("Gênesis").assertExists()
    }

    @Test fun bibliaAbreVersiculoOffline() {
        regra.onNodeWithTag("destino_BIBLIA").performClick()
        regra.onNodeWithTag("biblia_livro_GEN").performClick()
        regra.onNodeWithTag("biblia_capitulo_GEN_1").performClick()
        regra.waitUntil(5_000) {
            runCatching {
                regra.onNodeWithTag("biblia_versiculo_GEN_1_1").assertExists()
                true
            }.getOrDefault(false)
        }
        regra.onNodeWithTag("biblia_versiculo_GEN_1_1").performClick()
        regra.onNodeWithText("No princípio, Deus criou os céus e a terra.", substring = true).assertExists()
    }

    @Test fun hinariosMostramCatalogos() {
        val detalhe = runBlocking {
            AcervoLocal(ApplicationProvider.getApplicationContext()).detalheHino("CANTOR", 1)
        }
        assertTrue(detalhe?.letra?.contains("A TI, Ó DEUS, FIEL E BOM") == true)
        regra.onNodeWithTag("destino_HINARIOS").performClick()
        regra.onNodeWithText("Catálogo pré-empacotado em XML").assertExists()
        regra.onNodeWithText("Harpa: 639 · Cantor: 580 · HCC: 613").assertExists()
        regra.onNodeWithText("1. ANTÍFONA").assertExists()
    }

    @Test fun anotacoesExibemAcaoDeCriacao() {
        regra.onNodeWithTag("destino_ANOTACOES").performClick()
        regra.onNodeWithText("Nova anotação").assertExists()
    }
    @Test fun termosSaoAcessiveisPeloMenu() {
        regra.onNodeWithContentDescription("Mais opções").performClick()
        regra.onNodeWithText("Termos e direitos autorais").performClick()
        regra.onNodeWithTag("tela_termos_direitos").assertExists()
        regra.onNodeWithText("Leitura gratuita não significa reprodução livre de direitos autorais.").assertExists()
    }

}
