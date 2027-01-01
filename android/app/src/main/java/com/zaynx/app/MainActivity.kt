package com.zaynx.app

import android.app.Activity
import android.content.Intent
import android.net.VpnService
import android.os.Bundle
import android.webkit.JavascriptInterface
import androidx.activity.result.contract.ActivityResultContracts
import com.getcapacitor.BridgeActivity

class MainActivity : BridgeActivity() {
    private var pendingStartAfterPermission = false

    private val vpnPermissionLauncher =
        registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
            val granted = result.resultCode == Activity.RESULT_OK
            if (granted && pendingStartAfterPermission) {
                launchVpnService()
            }
            pendingStartAfterPermission = false
            notifyWebVpnState(if (granted) "connected" else "denied")
        }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        bridge?.webView?.post {
            bridge?.webView?.addJavascriptInterface(ZaynVpnBridge(), "ZaynVpn")
        }
    }

    private fun launchVpnService() {
        val intent = Intent(this, ZaynVpnService::class.java).apply {
            action = ZaynVpnService.ACTION_START
        }
        startService(intent)
    }

    private fun stopVpnService() {
        val intent = Intent(this, ZaynVpnService::class.java).apply {
            action = ZaynVpnService.ACTION_STOP
        }
        startService(intent)
    }

    private fun notifyWebVpnState(state: String) {
        runOnUiThread {
            bridge?.webView?.evaluateJavascript(
                "window.onZaynVpnState && window.onZaynVpnState('$state');",
                null
            )
        }
    }

    inner class ZaynVpnBridge {
        @JavascriptInterface
        fun toggleVpn() {
            runOnUiThread {
                if (ZaynVpnService.isRunning) {
                    stopVpnService()
                    notifyWebVpnState("disconnected")
                    return@runOnUiThread
                }

                val prepareIntent = VpnService.prepare(this@MainActivity)
                if (prepareIntent != null) {
                    pendingStartAfterPermission = true
                    vpnPermissionLauncher.launch(prepareIntent)
                } else {
                    launchVpnService()
                    notifyWebVpnState("connected")
                }
            }
        }

        @JavascriptInterface
        fun getStatus(): String {
            return if (ZaynVpnService.isRunning) "connected" else "disconnected"
        }
    }
}
