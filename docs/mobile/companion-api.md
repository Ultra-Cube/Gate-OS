<!--
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║   ██████╗  █████╗ ████████╗███████╗     ██████╗ ███████╗                 ║
║  ██╔════╝ ██╔══██╗╚══██╔══╝██╔════╝    ██╔═══██╗██╔════╝                 ║
║  ██║  ███╗███████║   ██║   █████╗      ██║   ██║███████╗                 ║
║  ██║   ██║██╔══██║   ██║   ██╔══╝      ██║   ██║╚════██║                 ║
║  ╚██████╔╝██║  ██║   ██║   ███████╗    ╚██████╔╝███████║                 ║
║   ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚══════╝     ╚═════╝ ╚══════╝                 ║
║                                                                          ║
║ Project   : Gate OS — Modular Operating System                           ║
║ Developer : Ultra Cube Tech — ucubetech.com                              ║
║ Team      : Ultra Zone Team — ultra-zone.ucubetech.com                   ║
║ GitHub Org: github.com/Ultra-Cube                                        ║
║ Repository: github.com/Ultra-Cube/Gate-OS                                ║
║ Copyright : (c) Ultra Cube Tech — All rights reserved                    ║
║ [UCUBETECH-COPYRIGHT]                                                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝
-->

# Gate-OS Mobile Companion

## Overview

The Gate-OS Mobile Companion lets you monitor and control your Gate-OS installation from an Android device over your local network.

**Features:**

- Real-time environment status via WebSocket
- Remote environment switching with one tap
- Push-style notifications when environment changes
- API token authentication

---

## Architecture

```text
Android App (Flutter)
       │
       │  WebSocket  ws://<gate-os-host>:8088/ws/status
       │  REST        http://<gate-os-host>:8088/switch/{env}
       ▼
Gate-OS Control API (FastAPI, port 8088)
       │
       ▼
Environment Orchestrator (systemd + podman)
```

---

## WebSocket API

### Endpoint

```text
ws://<host>:8088/ws/status
```

Authentication is not currently required for WebSocket connections (they run on the same trusted LAN).

### Message Types

All messages are JSON objects with this shape:

```json
{
  "type": "status",
  "active_env": "gaming",
  "timestamp": "2026-03-05T18:00:00+00:00",
  "payload": {}
}
```

| `type`        | When sent                               | Notable `payload` fields |
|---------------|-----------------------------------------|--------------------------|
| `status`      | On initial connect                      | `info`, `clients` count  |
| `switch_start`| When a switch is initiated via API      | `environment`, `correlation_id` |
| `switch_done` | After a switch completes                | `status`, `correlation_id` |
| `pong`        | In reply to any client message          | Echo of received message |
| `error`       | On internal error                       | `detail`                 |

### Subscribing (JavaScript example)

```javascript
const ws = new WebSocket("ws://gate-os.local:8088/ws/status");

ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  console.log(msg.type, msg.active_env);
};

// Keep alive
setInterval(() => ws.send(JSON.stringify({ type: "ping" })), 30000);
```

---

## WebSocket authentication

Send the API token in the handshake, never in the URL:

- Browsers: offer the subprotocols `gateos.v1, token.<value>`. The server
  selects `gateos.v1`. Example: `new WebSocket(url, ["gateos.v1", "token." + token])`.
- Other clients: send an `x-token` or `Authorization: Bearer` header.

The `?token=` query parameter is rejected by default because URLs end up in
proxy and access logs. Set `GATEOS_WS_ALLOW_QUERY_TOKEN=1` to accept it again.
This flag is deprecated and will be removed.

## REST: Remote Switch

Trigger an environment switch from the mobile app:

```http
POST /switch/{env_name}
Host: gate-os.local:8088
x-token: <your-api-token>
```

**Response:**

```json
{
  "status": "success",
  "environment": "gaming",
  "correlation_id": "abc123"
}
```

All connected WebSocket clients receive a `switch_done` message when a switch completes. Delivery latency has not been measured (target: ~100 ms).

---

## Flutter App Scaffold

A Flutter Android app skeleton is planned. The `mobile/` directory does not exist in this repository, so the steps below are not yet verified.

### Running the scaffold

```bash
cd mobile/gate_os_companion
flutter pub get
flutter run
```

### Required Flutter packages

```yaml
dependencies:
  flutter:
    sdk: flutter
  web_socket_channel: ^2.4.0
  http: ^1.2.0
  provider: ^6.1.0
```

---

## Security Considerations

- The WebSocket endpoint and REST API are bound to `127.0.0.1` by default. To allow remote access, bind to `0.0.0.0` and use a reverse proxy with TLS (nginx / Caddy).
- Always use the `x-token` header for `POST /switch` — never expose the token in a QR code or unencrypted channel.
- Mobile app should store the API token in Android Keystore, not shared preferences.

---

## Roadmap

| Version | Feature |
|---------|---------|
| v0.5.0  | WebSocket endpoint + REST switch (current) |
| v0.6.0  | Flutter companion app (basic switch UI) |
| v0.7.0  | Push notifications (FCM) on environment change |
| v1.0.0  | Biometric auth, environment scheduling, battery saver mode |
