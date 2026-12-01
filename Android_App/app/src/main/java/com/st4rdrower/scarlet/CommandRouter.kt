package com.st4rdrower.scarlet

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import java.net.HttpURLConnection
import java.net.URL
import kotlin.concurrent.thread

object CommandRouter {

    // Inserisci qui l'IP locale del tuo PC (o IP Tailscale per usarlo anche fuori casa)
    var pcServerUrl = "http://192.168.1.100:5000/comando"

    private val appPackages = mapOf(
        "spotify" to "com.spotify.music",
        "youtube" to "com.google.android.youtube",
        "whatsapp" to "com.whatsapp",
        "instagram" to "com.instagram.android",
        "chrome" to "com.android.chrome",
        "impostazioni" to "com.android.settings"
    )

    fun eseguiComando(context: Context, testoGrezzo: String): String {
        val pulito = testoGrezzo.lowercase()
            .removePrefix("scarlet")
            .removePrefix("hey scarlet")
            .trim()

        // 1. Apertura diretta app sul telefono ("apri spotify", "apri youtube", ecc.)
        if (pulito.startsWith("apri ")) {
            val nomeApp = pulito.removePrefix("apri ").trim()
            val packageName = appPackages[nomeApp]

            if (packageName != null) {
                val launchIntent = context.packageManager.getLaunchIntentForPackage(packageName)
                if (launchIntent != null) {
                    launchIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                    context.startActivity(launchIntent)
                    return "Apro $nomeApp"
                } else {
                    return "$nomeApp non risulta installato sul telefono"
                }
            }
        }

        // 2. Comandi destinati al PC ("sul pc ...", "relazione ...", "volume ...")
        if (pulito.startsWith("sul pc ") || pulito.contains("relazione") || pulito.contains("spegni pc")) {
            inviaAlServerPC(pulito)
            return "Comando inviato al PC: $pulito"
        }

        // 3. Fallback: ricerca web solo se non è un comando locale
        val searchIntent = Intent(
            Intent.ACTION_VIEW,
            Uri.parse("https://www.google.com/search?q=${Uri.encode(pulito)}")
        ).apply {
            addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        }
        context.startActivity(searchIntent)
        return "Cerco su Google: $pulito"
    }

    private fun inviaAlServerPC(comando: String) {
        thread {
            try {
                val url = URL(pcServerUrl)
                val conn = url.openConnection() as HttpURLConnection
                conn.requestMethod = "POST"
                conn.setRequestProperty("Content-Type", "application/json; charset=utf-8")
                conn.doOutput = true
                val jsonBody = """{"comando": "${comando.replace("\"", "\\\"")}"}"""
                conn.outputStream.use { it.write(jsonBody.toByteArray(Charsets.UTF_8)) }
                conn.responseCode
                conn.disconnect()
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }
}
