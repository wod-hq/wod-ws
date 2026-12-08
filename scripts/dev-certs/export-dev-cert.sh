#!/usr/bin/env bash
# Exports this machine's trusted .NET dev certificate as PEM for a local TLS edge (a Caddy container in a compose stack).
#
#   scripts/dev-certs/export-dev-cert.sh
#
# Writes ~/.wow2/certs/dev.pem (certificate) and ~/.wow2/certs/dev.key (private key, mode 600), prints the SANs and the
# expiry, and fails with a fix hint when the certificate lacks `*.dev.localhost`. Safe to rerun: each run replaces both
# files with the current dev certificate. Convention: conventions/deployment/hosting/local-tls.md.
set -euo pipefail

dir="${WOW2_CERT_DIR:-$HOME/.wow2/certs}"
pem="$dir/dev.pem"
key="$dir/dev.key"
wanted='*.dev.localhost'

command -v dotnet >/dev/null || { echo "dotnet is not on PATH; install the .NET SDK first." >&2; exit 1; }
command -v openssl >/dev/null || { echo "openssl is not on PATH." >&2; exit 1; }

if ! dotnet dev-certs https --check --trust >/dev/null 2>&1; then
  echo "No trusted .NET dev certificate. Run: dotnet dev-certs https --trust" >&2
  exit 1
fi

umask 077
mkdir -p "$dir"
chmod 700 "$dir"

# Export beside the target and move into place, so a failed export never leaves a half-written pair.
staging="$(mktemp -d "$dir/.export.XXXXXX")"
trap 'rm -rf "$staging"' EXIT
dotnet dev-certs https -ep "$staging/dev.pem" --format Pem --no-password >/dev/null
[ -s "$staging/dev.pem" ] && [ -s "$staging/dev.key" ] || { echo "The export produced no dev.pem and dev.key." >&2; exit 1; }
mv -f "$staging/dev.pem" "$pem"
mv -f "$staging/dev.key" "$key"
chmod 644 "$pem"
chmod 600 "$key"

sans="$(openssl x509 -in "$pem" -noout -text | grep -A1 'Subject Alternative Name' | tail -n 1 | sed -e 's/^ *//' -e 's/IP Address:/IP:/g')"
expiry="$(openssl x509 -in "$pem" -noout -enddate | sed -e 's/^notAfter=//')"

echo "certificate  $pem"
echo "private key  $key (mode $(stat -f '%Lp' "$key" 2>/dev/null || stat -c '%a' "$key"))"
echo "SANs         $sans"
echo "expires      $expiry"

if ! grep -qF "DNS:$wanted" <<<"$sans"; then
  cat >&2 <<EOF
The dev certificate has no $wanted SAN (an older .NET SDK made it). Update the .NET SDK, then:
  dotnet dev-certs https --clean
  dotnet dev-certs https --trust
and run this script again.
EOF
  exit 1
fi

if ! openssl x509 -in "$pem" -noout -checkend 0 >/dev/null; then
  echo "The dev certificate has expired. Run: dotnet dev-certs https --clean && dotnet dev-certs https --trust" >&2
  exit 1
fi

echo "ok"
