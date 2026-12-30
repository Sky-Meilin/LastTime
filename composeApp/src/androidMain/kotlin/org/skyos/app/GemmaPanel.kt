package org.skyos.app

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.*
import org.json.JSONArray
import org.json.JSONObject
import java.io.IOException
import java.net.HttpURLConnection
import java.net.URL

@Composable
fun GemmaPanel() {
    val scope = rememberCoroutineScope()
    var prompt by remember { mutableStateOf("") }
    var reply by remember { mutableStateOf("") }
    var busy by remember { mutableStateOf(false) }
    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Gemma 3", style = MaterialTheme.typography.titleLarge)
            Text("Einzelfrage an Ollama auf deinem Rechner über USB.")
            OutlinedTextField(
                value = prompt, onValueChange = { prompt = it },
                modifier = Modifier.fillMaxWidth(), enabled = !busy,
                label = { Text("Deine Frage") }, maxLines = 6
            )
            Button(enabled = !busy && prompt.isNotBlank(), onClick = {
                val question = prompt.trim()
                busy = true
                reply = ""
                scope.launch {
                    try {
                        reply = withContext(Dispatchers.IO) { askGemma(question) }
                    } catch (e: CancellationException) {
                        throw e
                    } catch (e: java.net.SocketTimeoutException) {
                        reply = "Zeitlimit erreicht. Bitte erneut versuchen."
                    } catch (e: IOException) {
                        reply = "USB-Verbindung, adb reverse und Ollama prüfen."
                    } catch (e: org.json.JSONException) {
                        reply = "Unerwartete Antwort von Ollama."
                    } finally {
                        busy = false
                    }
                }
            }) { Text(if (busy) "Gemma antwortet …" else "Frage senden") }
            if (reply.isNotBlank()) Text(reply)
        }
    }
}

private fun askGemma(question: String): String {
    val message = JSONObject().put("role", "user").put("content", question)
    val body = JSONObject().put("model", "gemma3").put("stream", false)
        .put("messages", JSONArray().put(message))
    val http = URL("http://127.0.0.1:11434/api/chat").openConnection() as HttpURLConnection
    try {
        http.instanceFollowRedirects = false
        http.connectTimeout = 5000
        http.readTimeout = 120000
        http.requestMethod = "POST"
        http.doOutput = true
        http.setRequestProperty("Content-Type", "application/json")
        http.outputStream.use { it.write(body.toString().toByteArray()) }
        val status = http.responseCode
        if (status == 404) return "Gemma 3 fehlt. Am Rechner ollama pull gemma3 ausführen."
        if (status != 200) return "Ollama meldet HTTP $status."
        val response = http.inputStream.bufferedReader().use { it.readText() }
        return JSONObject(response).getJSONObject("message").getString("content")
    } finally {
        http.disconnect()
    }
}
