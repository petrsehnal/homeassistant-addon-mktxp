# Troubleshooting

## Addon starts but only Python/process metrics appear — no `mktxp_*` metrics

This is the most common issue. Check the causes below in order.

### 1. Wrong `router_host` IP

The addon's `router_host` setting must be the **router's** IP address — not the HA host's IP.

A common mistake is entering the HA host's own IP. mktxp will then try to connect to itself on port 8728, which fails silently.

**How to find your router's IP:** it is the default gateway of your LAN. On the HA terminal or SSH addon:

```bash
ip route | grep default
```

The router IP is shown after `via`.

---

### 2. RouterOS API service is disabled

```routeros
/ip service print
```

The `api` row must not have an `X` flag. If it does:

```routeros
/ip service enable api
```

---

### 3. Firewall blocking API access from the HA host

If your HA host is on an isolated VLAN (IoT/Things network), the router's firewall likely has a blanket `chain=input drop` rule that blocks all traffic from that subnet to the router itself — including port 8728.

**Check:** look for a rule matching `chain=input action=drop src-address=<your-vlan>/24` in `/ip firewall filter print`.

**Fix:** add a specific accept rule before the drop:

```routeros
/ip firewall filter add \
  chain=input action=accept protocol=tcp \
  src-address=<ha-host-ip> dst-port=8728 \
  comment="mktxp RouterOS API access" \
  place-before=<drop-rule-number>
```

---

### 4. RouterOS API access list does not include the HA host IP

Even if the API service is enabled, the `address=` field restricts which IPs can connect.

```routeros
/ip service print detail
```

Check the `address` field on the `api` row. It must include your HA host's IP. Update it:

```routeros
/ip service set api address=<ha-host-ip>/32
```

---

### 5. Authentication failure (`plaintext_login` mismatch)

RouterOS 7 uses a modern login protocol (introduced in 6.43). The `plaintext_login` addon option must be **OFF** (false) for RouterOS 7+. Setting it to ON forces the old MD5-challenge method, which may cause silent auth failures on newer firmware.

If you are running RouterOS older than 6.43, set `plaintext_login` to ON.

---

## VictoriaMetrics target shows as DOWN

**Check the targets page:** `http://<ha-host-ip>:8428/targets`

If the `mikrotik` job is DOWN or missing:

1. Confirm the mktxp addon is running and the metrics endpoint is reachable:
   ```bash
   curl http://<ha-host-ip>:49090/metrics | head -5
   ```
2. Confirm the scrape config file exists and has the correct target IP:
   ```
   \\<ha-host-ip>\share\mktxp-scrape.yaml
   ```
3. Confirm VictoriaMetrics was restarted after adding `-promscrape.config=/share/mktxp-scrape.yaml` to Additional Arguments.
4. Check the VictoriaMetrics log for `reading scrape configs from` — if this line is absent, the argument was not picked up.

---

## Grafana dashboard shows "No data" on some panels

This is expected. Some panels require hardware sensors (temperature, voltage) or features (BGP, IPsec, LTE) that are not present on all MikroTik models.

---

## Inspecting the generated mktxp config

If you suspect the addon is generating an incorrect config, read it from the HA terminal or SSH addon. First find the container name:

```bash
docker ps | grep mktxp
```

Then read the config and optionally test the router connection:

```bash
docker exec <container-name> cat /data/mktxp/mktxp.conf

docker exec <container-name> mktxp --cfg-dir /data/mktxp print -en <router_name>
```

Replace `<router_name>` with the value you set in the addon's `router_name` option (default: `mikrotik`).

A successful connection prints RouterOS metrics. A failure prints a connection or authentication error.
