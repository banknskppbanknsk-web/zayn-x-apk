package com.zaynx.app

import android.app.Activity
import android.content.Intent
import android.net.VpnService
import android.os.Bundle
import android.webkit.JavascriptInterface
import androidx.core.content.ContextCompat
import com.getcapacitor.BridgeActivity

class MainActivity : BridgeActivity() {

    private var pendingEnableVpn = false
    private var attachedWebViewHash: Int? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        attachBridgeSafe()
    }

    override fun onStart() {
        super.onStart()
        attachBridgeSafe()
    }

    override fun onResume() {
        super.onResume()
        attachBridgeSafe()
    }

    private fun attachBridgeSafe() {
        val webView = bridge?.webView ?: return
        val currentHash = System.identityHashCode(webView)
        if (attachedWebViewHash == currentHash) return

        webView.settings.javaScriptEnabled = true
        webView.addJavascriptInterface(ZaynBridge(), "ZaynBridge")
        attachedWebViewHash = currentHash
    }

    private fun applyVpnState(enable: Boolean) {
        val intent = Intent(this, ZaynDnsVpnService::class.java).apply {
            action = if (enable) {
                ZaynDnsVpnService.ACTION_START
            } else {
                ZaynDnsVpnService.ACTION_STOP
            }
        }
        try {
            if (enable) {
                ContextCompat.startForegroundService(this, intent)
            } else {
                startService(intent)
            }
        } catch (_: Exception) {
        }
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode == REQ_VPN) {
            if (resultCode == Activity.RESULT_OK && pendingEnableVpn) {
                applyVpnState(true)
            }
            pendingEnableVpn = false
        }
    }

    inner class ZaynBridge {
        @JavascriptInterface
        fun setDnsVpn(enable: Boolean) {
            runOnUiThread {
                if (!enable) {
                    pendingEnableVpn = false
                    applyVpnState(false)
                    return@runOnUiThread
                }
                val prepareIntent = VpnService.prepare(this@MainActivity)
                if (prepareIntent != null) {
                    pendingEnableVpn = true
                    try {
                        startActivityForResult(prepareIntent, REQ_VPN)
                    } catch (_: Exception) {
                        pendingEnableVpn = false
                    }
                } else {
                    applyVpnState(true)
                }
            }
        }
    }

    companion object {
        private const val REQ_VPN = 9001
    }
}
