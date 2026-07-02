# Installation Guide

## Overview

Installation has four steps:

1. [Router: create monitoring user and enable API access](#1-router-setup)
2. [HA: install the mktxp addon](#2-install-the-addon)
3. [VictoriaMetrics: add mktxp as a scrape target](#3-configure-victoriametrics)
4. [Grafana: import the dashboard](#4-import-the-grafana-dashboard)

---

## 1. Router setup

All commands run on the MikroTik router (via Winbox terminal, SSH, or the web terminal).

### Create a dedicated monitoring user

```routeros
# Group with only the permissions mktxp needs
/user group add name=mktxp-monitoring policy=api,read

# Monitoring user — choose a strong password
/user add name=mktxp password=<your-password> group=mktxp-monitoring
```

### Enable and restrict the RouterOS API service

```routeros
# Restrict API access to your HA host IP only
/ip service set api address=<ha-host-ip>/32

# Enable the API service (it is disabled by default on some firmware versions)
/ip service enable api
```

Verify: `/ip service print` — the `api` row must have no `X` (disabled) flag and show your HA IP in the address column.

### Firewall — if HA is on an isolated VLAN

If your HA host is on a VLAN that has a blanket `chain=input drop` rule (a common security setup), the router's own firewall will block the API connection before it reaches the service.

Add a permissive rule for the API port **before** the drop rule:

```routeros
/ip firewall filter add \
  chain=input \
  action=accept \
  protocol=tcp \
  src-address=<ha-host-ip> \
  dst-port=8728 \
  comment="mktxp RouterOS API access" \
  place-before=<drop-rule-number>
```

Replace `<drop-rule-number>` with the number of your existing drop rule (`/ip firewall filter print` to find it).

---

## 2. Install the addon

### Option A — local addon via SMB (quick test, no GitHub required)

1. Open the HA Samba share in Windows Explorer: `\\<ha-host-ip>\addons`
2. Copy the `MikrotikToHaAddon` directory into `addons\` (so the path becomes `addons\MikrotikToHaAddon\`)
3. In HA: **Settings → Add-ons → Add-on Store → ⋮ → Check for updates**
4. The addon appears under **Local add-ons** — click **Install**

### Option B — custom repository via GitHub

1. In HA: **Settings → Add-ons → Add-on Store → ⋮ → Repositories**
2. Add: `https://github.com/petrsehnal/homeassistant-addon-mktxp`
3. Find **mktxp MikroTik Exporter** in the store and install it

### Configure the addon

Open the addon's **Settings** tab and fill in:

| Option | Value |
|---|---|
| `router_host` | IP address of your MikroTik router (the router, not the HA host) |
| `router_port` | `8728` (default, plain API — not API-SSL) |
| `router_name` | A label for this router in Prometheus metrics, e.g. `hapak` |
| `username` | `mktxp` |
| `password` | The password you set in step 1 |
| `capsman` | Enable if you use CAPsMAN to manage access points |
| `capsman_clients` | Enable to collect per-client wireless data from CAPsMAN |
| `plaintext_login` | **Leave OFF for RouterOS 7+.** Turn on only for RouterOS older than 6.43. |

Save and start the addon. Check the **Log** tab — you should see:

```
Generating mktxp configuration from addon options...
Config written to /data/mktxp/mktxp.conf for router '...' at ...:8728
Starting mktxp exporter on port 49090...
```

Verify the metrics endpoint is live:

```bash
curl http://<ha-host-ip>:49090/metrics | grep ^mktxp | head -10
```

You should see lines like `mktxp_system_uptime{...}`, `mktxp_system_cpu_load{...}` etc.

---

## 3. Configure VictoriaMetrics

> Tested with: **VictoriaMetrics HA addon v1.144.0** by [VictoriaMetrics-Community](https://github.com/VictoriaMetrics-Community/homeassistant-addon-victoriametrics)

This addon runs VictoriaMetrics as a pure storage engine by default — scraping is not enabled until you configure it. Enable it by passing a scrape config file via an additional startup argument.

### Create the scrape config file

Create the file `mktxp-scrape.yaml` in the HA `share` folder. The easiest way is via SMB:

Path: `\\<ha-host-ip>\share\mktxp-scrape.yaml`

Content:
```yaml
scrape_configs:
  - job_name: mikrotik
    static_configs:
      - targets:
          - <ha-host-ip>:49090
    scrape_interval: 60s
    scrape_timeout: 30s
```

Replace `<ha-host-ip>` with your HA host's IP address.

### Tell VictoriaMetrics to load the scrape config

In the VictoriaMetrics addon **Settings → Additional Arguments**, add:

```
-promscrape.config=/share/mktxp-scrape.yaml
```

Save and restart the VictoriaMetrics addon.

### Verify scraping is active

Check the VictoriaMetrics log — you should see:

```
reading scrape configs from "/share/mktxp-scrape.yaml"
static_configs: added targets: 1, removed targets: 0; total targets: 1
```

Open the targets page to confirm the target is UP:

```
http://<ha-host-ip>:8428/targets
```

The `mikrotik` job should show state **UP**. After the first 60-second scrape interval, query for data:

```
http://<ha-host-ip>:8428/vmui/#/?g0.expr=mktxp_system_cpu_load
```

---

## 4. Import the Grafana dashboard

Two dashboard options are available.

### Option A — Official mktxp dashboard (full, ID 13679)

1. In Grafana: **Dashboards → Import**
2. Enter `13679` in the **Import via grafana.com** field and click **Load**
3. Select your **VictoriaMetrics** datasource and click **Import**

This dashboard covers system overview, CPU, memory, HDD, DHCP leases, wireless clients, CAPsMAN, and more. Some panels may show "No data" for sensors or features not supported by your specific hardware — that is expected.

### Option B — Lite dashboard (included in this repo)

A minimal dashboard focused on day-to-day router monitoring is included at `extras/mktxp-lite-dashboard.json`.

Panels:
- **System row**: Identity, Uptime, RouterOS Version, CPU gauge, RAM gauge, HDD gauge
- **CPU & Memory**: time-series graphs side by side
- **WAN — ether1**: mirrored traffic chart (download / upload)
- **Interface Traffic**: per-interface bits/s with `$interface` multi-select variable, plus errors & drops

To import:

1. In Grafana: **Dashboards → Import → Upload dashboard JSON file**
2. Select `extras/mktxp-lite-dashboard.json` from this repository
3. In the **VictoriaMetrics** dropdown, select your datasource
4. Click **Import**

After import, the `Routerboard` variable auto-populates from live data. The `Interface` variable defaults to all physical interfaces and VLANs (CAPsMAN virtual interfaces and loopback are excluded by default).
