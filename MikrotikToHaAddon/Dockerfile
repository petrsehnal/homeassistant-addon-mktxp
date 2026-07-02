ARG BUILD_FROM
FROM $BUILD_FROM

# Install mktxp pinned to current stable release
RUN pip install --no-cache-dir mktxp==1.2.18

# Copy rootfs overlay
COPY rootfs /

# Ensure scripts are executable (Windows build context does not preserve execute bits)
RUN chmod a+x /etc/s6-overlay/s6-rc.d/mktxp/run \
    && chmod a+x /usr/bin/generate_config.py
