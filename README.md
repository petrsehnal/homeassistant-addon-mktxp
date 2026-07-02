# MikroTik Monitoring for Home Assistant

A Home Assistant OS addon that exports MikroTik RouterOS metrics into a Prometheus-compatible monitoring stack — no standalone Prometheus server required.

## What it does

The addon runs [mktxp](https://github.com/akpw/mktxp) as a supervised HA OS service. mktxp connects to the router over the RouterOS binary API (port 8728), collects metrics, and exposes them in Prometheus text format on port 49090. From there, your existing VictoriaMetrics instance scrapes and stores the data, and Grafana visualises it.

## Stack

```
MikroTik RouterOS
    │
    │  RouterOS binary API :8728
    ▼
mktxp MikroTik Exporter addon      ← this repo
    │
    │  Prometheus metrics :49090
    ▼
VictoriaMetrics (HA addon)
    │
    ▼
Grafana (HA addon)
    │
    ├── mktxp full dashboard (Grafana Labs ID 13679)
    └── mktxp lite dashboard (extras/mktxp-lite-dashboard.json)
```

The addon acts as a stateless translator — it queries the router on every Prometheus scrape and returns live data. No data is stored in the addon itself.

## Metrics

The following metric groups are enabled by default:

| Group | What you get |
|---|---|
| System | Identity, uptime, CPU load, CPU frequency, RAM, HDD |
| Health | Temperature, voltage (hardware-dependent) |
| Routerboard | Model, firmware version, serial number |
| Interface | rx/tx bytes, packets, errors and drops per interface |
| DHCP | IP pool usage, active leases with hostname and MAC |
| Wireless | Wireless interface stats, connected clients |
| CAPsMAN | Managed AP registration, per-client wireless stats |
| Installed packages | Package list and versions |

Panels in the Grafana dashboard that show "No data" indicate a metric the specific hardware or RouterOS version does not expose — this is expected and not an error.

## Supported architectures

`aarch64` · `amd64` · `armv7`

Tested on: Odroid N2+ (aarch64) running Home Assistant OS.

## Tested with

| Component | Version |
|---|---|
| RouterOS | 7.19.4 (stable) |
| mktxp | 1.2.18 |
| Home Assistant OS | current |
| VictoriaMetrics HA addon | 1.144.0 ([VictoriaMetrics-Community](https://github.com/VictoriaMetrics-Community/homeassistant-addon-victoriametrics)) |

## Grafana dashboards

Two dashboard options are included:

| Dashboard | Source | What it shows |
|---|---|---|
| **Full** (ID 13679) | [Grafana Labs](https://grafana.com/grafana/dashboards/13679) | Everything mktxp exposes — system, wireless, CAPsMAN, DHCP, queues |
| **Lite** | `extras/mktxp-lite-dashboard.json` | Day-to-day view: identity, uptime, CPU/RAM/HDD gauges, WAN traffic, per-interface traffic |

The lite dashboard uses `rate()` without an averaging window (VictoriaMetrics native) so traffic graphs show the actual per-scrape rate with no smoothing artefacts. It has two variables: `$routerboard` (auto-populated) and `$interface` (multi-select, CAPsMAN virtual interfaces and loopback excluded by default).

## Documentation

- [INSTALLATION.md](INSTALLATION.md) — router setup, addon install, VictoriaMetrics config, Grafana dashboard import
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) — common problems and fixes
- [MikrotikToHaAddon/DOCS.md](MikrotikToHaAddon/DOCS.md) — addon configuration reference (also visible in the HA UI)

## Credits

- [akpw/mktxp](https://github.com/akpw/mktxp) — upstream mktxp Prometheus exporter for RouterOS
- [VictoriaMetrics-Community/homeassistant-addon-victoriametrics](https://github.com/VictoriaMetrics-Community/homeassistant-addon-victoriametrics) — VictoriaMetrics HA addon
- [Home Assistant](https://www.home-assistant.io/) addon framework
