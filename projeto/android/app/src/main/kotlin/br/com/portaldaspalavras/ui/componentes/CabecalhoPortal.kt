package br.com.portaldaspalavras.ui.componentes

import android.content.Context
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Logout
import androidx.compose.material.icons.filled.AccountCircle
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import com.google.android.libraries.identity.googleid.GetGoogleIdOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import br.com.portaldaspalavras.BuildConfig
import kotlinx.coroutines.launch

@Composable
fun CabecalhoPortal(saldoConfirmado: Int?, autenticado: Boolean, temaEscuro: Boolean,
                   aoTema: (Boolean) -> Unit, aoEntrar: (String) -> Unit,
                   aoSair: () -> Unit, aoMensagem: (String) -> Unit,
                   aoAbrirTermos: () -> Unit) {
    var menuAberto by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    val context = LocalContext.current
    Surface(
        modifier = Modifier.fillMaxWidth(),
        color = MaterialTheme.colorScheme.surface,
        tonalElevation = 3.dp,
        shadowElevation = 1.dp
    ) {
        Row(
            Modifier.fillMaxWidth().statusBarsPadding().padding(horizontal = 16.dp, vertical = 8.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column {
                Text("Portal das Palavras", style = MaterialTheme.typography.titleMedium)
                Text("Inspiração e leitura", style = MaterialTheme.typography.labelSmall)
            }
            Row(verticalAlignment = Alignment.CenterVertically) {
                IconButton(
                    onClick = { if (autenticado) aoSair() else menuAberto = true },
                    modifier = Modifier.size(48.dp)
                ) {
                    Icon(
                        if (autenticado) Icons.AutoMirrored.Filled.Logout else Icons.Default.AccountCircle,
                        contentDescription = if (autenticado) "Sair da conta" else "Entrar com Google"
                    )
                }
                Box {
                    IconButton(onClick = { menuAberto = true }) {
                        Icon(Icons.Default.MoreVert, contentDescription = "Mais opções")
                    }
                    DropdownMenu(expanded = menuAberto, onDismissRequest = { menuAberto = false }) {
                        if (!autenticado) DropdownMenuItem(text = { Text("Entrar com Google") }, onClick = {
                            menuAberto = false
                            scope.launch {
                                if (BuildConfig.GOOGLE_WEB_CLIENT_ID.isBlank()) {
                                    aoMensagem("Entre após configurar o identificador do Google no projeto Android.")
                                    return@launch
                                }
                                try {
                                    val option = GetGoogleIdOption.Builder()
                                        .setFilterByAuthorizedAccounts(false)
                                        .setServerClientId(BuildConfig.GOOGLE_WEB_CLIENT_ID)
                                        .setAutoSelectEnabled(false)
                                        .build()
                                    val request = GetCredentialRequest.Builder().addCredentialOption(option).build()
                                    val result = CredentialManager.create(context).getCredential(context, request)
                                    val credential = result.credential
                                    if (credential is CustomCredential &&
                                        credential.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) {
                                        aoEntrar(GoogleIdTokenCredential.createFrom(credential.data).idToken)
                                    } else aoMensagem("Não foi possível reconhecer a credencial selecionada.")
                                } catch (_: Exception) {
                                    aoMensagem("Não foi possível entrar na conta Google.")
                                }
                            }
                        })
                        DropdownMenuItem(text = { Text("Termos e direitos autorais") },
                            onClick = { menuAberto = false; aoAbrirTermos() })
                        DropdownMenuItem(text = { Text(if (temaEscuro) "Usar tema claro" else "Usar tema escuro") },
                            onClick = { aoTema(!temaEscuro); menuAberto = false })
                    }
                }
                Column(horizontalAlignment = Alignment.End) {
                    Text("Créditos", style = MaterialTheme.typography.labelSmall)
                    Text(saldoConfirmado?.toString() ?: "—", style = MaterialTheme.typography.labelLarge)
                }
            }
        }
    }
}
