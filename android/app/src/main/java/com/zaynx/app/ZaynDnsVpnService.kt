package com.zaynx.app

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.VpnService
import android.os.Build
import android.os.ParcelFileDescriptor

class ZaynDnsVpnService : VpnService() {

    private var vpnInterface: ParcelFileDescriptor? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        return when (intent?.action) {
            ACTION_STOP -> {
                stopVpn()
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
                    stopForeground(STOP_FOREGROUND_REMOVE)
                } else {
                    @Suppress("DEPRECATION")
                    stopForeground(true)
                }
                stopSelf()
                START_NOT_STICKY
            }
            else -> {
                startForegroundSafe()
                startVpn()
                START_STICKY
            }
        }
    }

    private fun startForegroundSafe() {
        val channelId = "zayn_x_vpn_channel"
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(NotificationManager::class.java)
            val channel = NotificationChannel(
                channelId,
                "ZAYN X DNS VPN",
                NotificationManager.IMPORTANCE_LOW
            )
            manager?.createNotificationChannel(channel)
        }

        val notification: Notification = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, channelId)
                .setContentTitle("ZAYN X")
                .setContentText("DNS VPN กำลังทำงาน")
                .setSmallIcon(android.R.drawable.ic_lock_idle_lock)
                .build()
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
                .setContentTitle("ZAYN X")
                .setContentText("DNS VPN กำลังทำงาน")
                .setSmallIcon(android.R.drawable.ic_lock_idle_lock)
                .build()
        }

        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.UPSIDE_DOWN_CAKE) {
                startForeground(1042, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE)
            } else {
                startForeground(1042, notification)
            }
        } catch (_: Exception) {
            stopSelf()
        }
    }

    private fun startVpn() {
        if (vpnInterface != null) return
        if (prepare(this) != null) {
            stopSelf()
            return
        }
        try {
            val builder = Builder()
                .setSession("ZAYN X DNS")
                .addAddress("10.66.0.2", 32)
                .addDnsServer("1.1.1.1")
                .addDnsServer("9.9.9.9")
                .setMtu(1280)
            vpnInterface = builder.establish()
        } catch (_: Exception) {
            vpnInterface = null
        }
    }

    private fun stopVpn() {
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

    companion object {
        const val ACTION_START = "com.zaynx.app.action.START_DNS_VPN"
        const val ACTION_STOP = "com.zaynx.app.action.STOP_DNS_VPN"
    }
}
