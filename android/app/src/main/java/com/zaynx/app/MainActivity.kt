package com.zaynx.app

import android.app.Activity
import android.content.Intent
import android.net.VpnService
import android.os.Bundle
import android.view.WindowManager
import android.webkit.JavascriptInterface
import androidx.activity.result.contract.ActivityResultContracts
import com.getcapacitor.BridgeActivity

class MainActivity : BridgeActivity() {

    private var vpnRunning = false

    private val vpnPrepareLauncher =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
            if (result.resultCode == Activity.RESULT_OK) {
                startZaynVpnService()
            } else {
                vpnRunning = false
                notifyWebVpnState("denied")
            }
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        registerZaynVpnBridge()
    }

    override fun onResume() {
        super.onResume()
        registerZaynVpnBridge()
        notifyWebVpnState(if (vpnRunning) "connected" else "disconnected")
    }

    private fun registerZaynVpnBridge() {
        val webView = bridge?.webView ?: return
        webView.post {
            webView.settings.javaScriptEnabled = true
            webView.settings.domStorageEnabled = true
            webView.removeJavascriptInterface("ZaynVpn")
            webView.addJavascriptInterface(ZaynVpnBridge(), "ZaynVpn")
        }
    }

    private fun requestOrToggleVpn() {
        if (vpnRunning) {
            stopZaynVpnService()
            return
        }
        val prepareIntent = VpnService.prepare(this)
        if (prepareIntent != null) {
            vpnPrepareLauncher.launch(prepareIntent)
        } else {
            startZaynVpnService()
        }
    }

    private fun startZaynVpnService() {
        val intent = Intent(this, ZaynVpnService::class.java).apply {
            action = ZaynVpnService.ACTION_START
        }
        startService(intent)
        vpnRunning = true
        notifyWebVpnState("connected")
    }

    private fun stopZaynVpnService() {
        val intent = Intent(this, ZaynVpnService::class.java).apply {
            action = ZaynVpnService.ACTION_STOP
        }
        startService(intent)
        vpnRunning = false
        notifyWebVpnState("disconnected")
    }

    private fun notifyWebVpnState(state: String) {
        val webView = bridge?.webView ?: return
        val safe = state.replace("'", "\\'")
        webView.post {
            webView.evaluateJavascript(
                "if (typeof window.onZaynVpnState === 'function') { window.onZaynVpnState('$safe'); }",
                null
            )
        }
    }

    inner class ZaynVpnBridge {

        @JavascriptInterface
        fun toggleVpn() {
            runOnUiThread {
                requestOrToggleVpn()
            }
        }

        @JavascriptInterface
        fun getStatus(): String {
            return if (vpnRunning) "connected" else "disconnected"
        }

        @JavascriptInterface
        fun setKeepAwake(enabled: Boolean) {
            runOnUiThread {
                if (enabled) {
                    window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                } else {
                    window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
                }
            }
        }

        @JavascriptInterface
        fun launchPackage(pkg: String): Boolean {
            return try {
                val intent = packageManager.getLaunchIntentForPackage(pkg) ?: return false
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                runOnUiThread { startActivity(intent) }
                true
            } catch (_: Exception) {
                false
            }
        }
    }
}
