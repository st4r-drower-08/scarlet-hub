package com.st4rdrower.scarlet

import android.app.Activity
import android.content.Intent
import android.graphics.Color
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val prefs = getSharedPreferences("scarlet_prefs", MODE_PRIVATE)
        CommandRouter.pcServerUrl = prefs.getString("pc_url", "http://192.168.1.100:5000/comando")!!

        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setBackgroundColor(Color.parseColor("#0D0D0D"))
            setPadding(48, 48, 48, 48)
        }

        val title = TextView(this).apply {
            text = "🔴 SCARLET ANDROID"
            textSize = 24f
            setTextColor(Color.parseColor("#FF2E4C"))
            gravity = Gravity.CENTER
        }

        val ipInput = EditText(this).apply {
            setText(CommandRouter.pcServerUrl)
            setTextColor(Color.WHITE)
            hint = "http://IP_DEL_PC:5000/comando"
        }

        val saveBtn = Button(this).apply {
            text = "Salva Indirizzo Server PC"
            setOnClickListener {
                val url = ipInput.text.toString().trim()
                prefs.edit().putString("pc_url", url).apply()
                CommandRouter.pcServerUrl = url
                Toast.makeText(this@MainActivity, "Indirizzo salvato", Toast.LENGTH_SHORT).show()
            }
        }

        val testBtn = Button(this).apply {
            text = "🎙️ Attiva Voce Scarlet Ora"
            setOnClickListener {
                startActivity(Intent(this@MainActivity, AssistActivity::class.java))
            }
        }

        val defaultBtn = Button(this).apply {
            text = "⚙️ Imposta al posto di Gemini"
            setOnClickListener {
                startActivity(Intent(Settings.ACTION_VOICE_INPUT_SETTINGS))
            }
        }

        layout.addView(title)
        layout.addView(ipInput)
        layout.addView(saveBtn)
        layout.addView(testBtn)
        layout.addView(defaultBtn)
        setContentView(layout)
    }
}
