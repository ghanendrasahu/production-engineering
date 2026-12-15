FROM python:3.13-slim@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# The pinned base image is a 2026-11-23 Debian snapshot, so it ships the
# pre-fix libc6 / openssl / libzstd1 / login builds. Pull the current
# debian-security packages first; that clears the 8 OS package findings.
#
# The base image's pip hard-codes old setuptools / urllib3 / msgpack versions
# and ships pip's embedded SBOM (/usr/local/lib/python3.13/site-packages/pip/
# _vendor/vendor.txt plus bom.cdx.json), which the scanner reads as 8 Python
# package findings: setuptools x3, urllib3 x3, msgpack x2. Upgrading pip only
# moves the CVE floors, it does not drop the vendored SBOM, so the findings
# stay. Removing pip removes both pip and its embedded SBOM, which clears all
# 8 Python findings.
#
# Everything therefore happens in one layer: install the example deps with the
# upgraded pip, then uninstall pip itself. No pip means no bom.cdx.json and no
# vendor.txt in the final image, so there is nothing left to scan and no extra
# layer to pay for.
#
# Two deliberate trade-offs:
#   - `apt-get upgrade` pulls current Debian security packages, so the image
#     is not bit-for-bit reproducible from the digest pin. The apt upgrade is
#     a no-op once the pin advances to a snapshot that already carries them.
#   - The pip upgrade is a prerequisite for the install step, not a hardening
#     step: the upgraded pip is what installs the example deps, and it is
#     removed immediately afterwards. If the base image ever ships without
#     pip, the `pip install` step fails loudly rather than silently skipping.
COPY requirements.txt .
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get upgrade -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir --upgrade "pip>=26.3" \
    && pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip
COPY producer.py worker.py ./
RUN groupadd --system app && useradd --system --gid app app \
    && mkdir -p /app && chown -R app:app /app
USER app
EXPOSE 8000
