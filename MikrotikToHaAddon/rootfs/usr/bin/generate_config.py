#!/usr/bin/env python3
"""Generate mktxp.conf from HA Supervisor addon options (/data/options.json)."""

import json
import os
import sys

OPTIONS_FILE = "/data/options.json"
CONFIG_DIR = "/data/mktxp"
CONFIG_FILE = os.path.join(CONFIG_DIR, "mktxp.conf")


def bool_str(value: bool) -> str:
    return "True" if value else "False"


def main() -> None:
    try:
        with open(OPTIONS_FILE) as f:
            opts = json.load(f)
    except FileNotFoundError:
        print(
            f"ERROR: {OPTIONS_FILE} not found — is this running under HA Supervisor?",
            file=sys.stderr,
        )
        sys.exit(1)

    os.makedirs(CONFIG_DIR, exist_ok=True)

    router_name = opts.get("router_name", "mikrotik")
    # INI section names must not contain brackets
    router_name = router_name.replace("[", "").replace("]", "").strip() or "mikrotik"

    config_content = f"""[mktxp]
    listen_ip = 0.0.0.0
    socket_timeout = 2
    initial_delay_on_failure = 120
    max_delay_on_failure = 900
    delay_inc_div = 5
    bandwidth = False
    verbose_mode = False
    fetch_routers_in_parallel = False
    total_max_fetch_retries = 1
    max_worker_threads = 20
    max_scrape_duration = 10
    min_collection_interval = 5
    connection_timeout = 10

[{router_name}]
    hostname = {opts['router_host']}
    port = {opts.get('router_port', 8728)}
    username = {opts['username']}
    password = {opts['password']}
    use_ssl = False
    no_ssl_certificate = False
    ssl_certificate_verify = False
    plaintext_login = {bool_str(opts.get('plaintext_login', False))}
    enabled = True

    interface = True
    health = True
    routerboard = True
    dhcp = True
    dhcp_lease = True
    wireless = True
    wireless_clients = True
    capsman = {bool_str(opts.get('capsman', True))}
    capsman_clients = {bool_str(opts.get('capsman_clients', True))}
    installed_packages = True
    check_for_updates = False
    route = False
    pool = False
    firewall = False
    neighbor = False
    user = False
    queue = False
    bgp = False
    bfd = False
    ipv6_route = False
    ipv6_pool = False
    ipv6_firewall = False
    ipv6_neighbor = False
"""

    with open(CONFIG_FILE, "w") as f:
        f.write(config_content)

    print(
        f"Config written to {CONFIG_FILE} "
        f"for router '{router_name}' at {opts['router_host']}:{opts.get('router_port', 8728)}"
    )


if __name__ == "__main__":
    main()
