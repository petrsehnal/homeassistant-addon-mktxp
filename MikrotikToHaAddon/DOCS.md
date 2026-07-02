# mktxp MikroTik Exporter

Connects to a MikroTik router via the RouterOS binary API (port 8728) and exposes metrics in Prometheus format on port 49090.

For full installation instructions, VictoriaMetrics setup, and troubleshooting, see the [repository documentation](https://github.com/petrsehnal/homeassistant-addon-mktxp).

## Configuration options

| Option | Type | Default | Description |
|---|---|---|---|
| `router_host` | string | `192.168.88.1` | IP address of the MikroTik router — **not** the HA host IP |
| `router_port` | integer | `8728` | RouterOS API port (plain API, not API-SSL) |
| `router_name` | string | `mikrotik` | Label used in Prometheus metrics to identify this router |
| `username` | string | `mktxp` | RouterOS API username |
| `password` | password | — | RouterOS API password (masked in UI) |
| `capsman` | boolean | `true` | Collect CAPsMAN access point metrics |
| `capsman_clients` | boolean | `true` | Collect CAPsMAN client (station) metrics |
| `plaintext_login` | boolean | `false` | Legacy pre-6.43 login protocol. Leave **off** for RouterOS 7+. |

## Metrics collected

| Group | Metrics |
|---|---|
| System | Identity, uptime, CPU load/frequency, RAM, HDD |
| Health | Temperature, voltage (hardware-dependent) |
| Routerboard | Model, firmware, serial number |
| Interface | rx/tx bytes, packets, errors, drops per interface |
| DHCP | Pool usage, active leases |
| Wireless | Interface stats, connected clients |
| CAPsMAN | AP registration table, per-client stats |
| Packages | Installed RouterOS package list |

## Verifying the connection

Once the addon is running, test from the HA SSH or terminal addon:

```bash
curl http://localhost:49090/metrics | grep ^mktxp | head -10
```

Successful output looks like:
```
mktxp_system_identity_info{name="...", ...} 1.0
mktxp_system_uptime{board_name="...", ...} 12345.0
mktxp_system_cpu_load{...} 2.0
```

If only `process_*` and `python_*` metrics appear, the addon is running but not connecting to the router. See [TROUBLESHOOTING.md](https://github.com/petrsehnal/homeassistant-addon-mktxp/blob/main/TROUBLESHOOTING.md).
