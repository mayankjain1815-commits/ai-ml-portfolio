// Copy this file to secrets.h and fill in local values. secrets.h is gitignored.
#pragma once

#define WIFI_SSID        "your-wifi-ssid"
#define WIFI_PASSWORD    "your-wifi-password"

// Published SENTINEL dashboard (Cloudflare quick tunnel). The gateway sketch
// automatically uses WiFiClientSecure for https:// URLs.
#define SENTINEL_URL     "https://operations-reload-audit-investment.trycloudflare.com"

// Must match GATEWAY_KEY in the server's .env.
#define SENTINEL_GATEWAY_KEY "gw-sentinel-demo-key"
