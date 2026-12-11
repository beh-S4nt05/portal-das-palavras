package br.com.portaldaspalavras.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

private val Claro = lightColorScheme(
    primary = Color(0xFF24545E), secondary = Color(0xFF526E62), tertiary = Color(0xFF916118),
    background = Color(0xFFF7F5EF), surface = Color(0xFFFFFEFA), onSurface = Color(0xFF1B2B2F)
)
private val Escuro = darkColorScheme(
    primary = Color(0xFFA5D5D4), background = Color(0xFF10191D), surface = Color(0xFF1B282C),
    onSurface = Color(0xFFF2F5F2)
)

@Composable
fun TemaPortal(escuro: Boolean = false, conteudo: @Composable () -> Unit) {
    // Começa claro; futuro seletor em Preferências poderá alterar o estado persistido.
    MaterialTheme(colorScheme = if (escuro) Escuro else Claro, content = conteudo)
}
