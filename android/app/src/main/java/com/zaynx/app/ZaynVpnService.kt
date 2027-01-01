package com.zaynx.app

import android.content.Intent
import android.net.VpnService
import android.os.ParcelFileDescriptor
import java.io.FileInputStream
import java.nio.ByteBuffer
import java.util.concurrent.atomic.AtomicBoolean

class ZaynVpnService : VpnService() {
    companion object {
        const val ACTION_START = "com.zaynx.app.action.START_VPN"
        const val ACTION_STOP = "com.zaynx.app.action.STOP_VPN"

        @Volatile
        var isRunning: Boolean = false
            private set
    }

    private var vpnInterface: ParcelFileDescriptor? = null
    private val active = AtomicBoolean(false)
    private var workerThread: Thread? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_STOP -> {
                stopVpn()
                stopSelf()
                return START_NOT_STICKY
            }
            ACTION_START, null -> startVpn()
        }
        return START_STICKY
    }

    private fun startVpn() {
        if (active.get()) return

        val builder = Builder()
            .setSession("ZAYN X")
            .addAddress("10.66.0.2", 32)
            .addRoute("10.66.0.0", 24)
            .setMtu(1400)

        try {
            builder.addDisallowedApplication(packageName)
        } catch (_: Exception) {
        }

        val iface = builder.establish() ?: return
        vpnInterface = iface
        active.set(true)
        isRunning = true

        workerThread = Thread({
            val input = FileInputStream(iface.fileDescriptor)
            val buffer = ByteBuffer.allocate(32767)
            try {
                while (active.get()) {
                    buffer.clear()
                    val read = input.read(buffer.array())
                    if (read < 0) {
                        Thread.sleep(50)
                    }
                }
            } catch (_: Exception) {
            } finally {
                isRunning = false
            }
        }, "ZaynX-VPN-Worker").apply {
            isDaemon = true
            start()
        }
    }

    private fun stopVpn() {
        active.set(false)
        isRunning = false
        try {
            workerThread?.interrupt()
        } catch (_: Exception) {
        }
        workerThread = null
        try {
            vpnInterface?.close()
        } catch (_: Exception) {
        }
        vpnInterface = null
    }

    override fun onDestroy() {
        stopVpn()
        super.onDestroy()
    }
}
