# Local TLS

*Last updated: 2026-11-30*

> A local Docker stack serves HTTPS the way production does: TLS ends at an edge, and services speak plain HTTP behind it.
> Purpose — an OIDC server answers HTTPS only, so a local run must not need a service that relaxes it.
> Use case — any compose stack with a browser-facing host or an OIDC issuer.

## Certificate

- must export the machine's trusted .NET dev certificate once with `scripts/dev-certs/export-dev-cert.sh`
  ([launch profiles](../../development/backend/dotnet/shapes/service/platform/startup/launch-profiles.md) trusts it)
- must read the pair from `~/.wow2/certs/dev.pem` and `dev.key`, mounted read-only into the edge
- must keep `dev.key` at mode `600` and out of every repo, image and log
  ([secrets](../../security/secrets/secrets.md))
- must rerun the script when the certificate renews; it fails when `*.dev.localhost` is missing from the SANs
- must set `security.enterprise_roots.enabled` to `true` in Firefox's `about:config`, so it trusts the keychain
- must pass `--cacert ~/.wow2/certs/dev.pem` to `curl`, never `-k`

---

## Hosts

- must name a host `{name}.dev.localhost`; `localhost` is allowed too
- must publish the edge on the repo's allocated port ([ports.md](ports.md)) and write it into every URL:
  `https://{name}.dev.localhost:{port}`
- must add no DNS record and no hosts-file entry; browsers, `curl` and the OS resolver map `*.localhost` to loopback

---

## Edge

- must terminate TLS in a Caddy container, the place production terminates it (Cloudflare or an ingress)
- must serve every host of the stack from one Caddyfile with `auto_https off` and an explicit `tls /certs/dev.pem /certs/dev.key`
- must listen on container port `443` and publish `{port}:443`; one edge serves several published ports
- must put the edge in front of the stack's own plain-HTTP edge, keeping that Caddyfile as production uses it
- must publish no other container port on a browser-facing host

```caddyfile
{
	auto_https off
	admin off
}

app.dev.localhost {
	tls /certs/dev.pem /certs/dev.key
	reverse_proxy app:8080
}
```

```yaml
tls:
  image: caddy:2-alpine
  volumes:
    - ./Caddyfile.tls:/etc/caddy/Caddyfile:ro
    - ~/.wow2/certs:/certs:ro
  ports: ['${EDGE_PORT}:443']
```

---

## Services

- must stay plain HTTP inside the compose network
- must trust the edge's scheme through the be SDK hosting settings `Deployment:TrustedNetworks` or
  `Deployment:TrustedProxies` (`TrustProxiesFrom`), naming the compose network; Docker's own ranges are
  `172.16.0.0/12` and `192.168.0.0/16`
- must not relax HTTPS for a local run: no `http` issuer, no `RequireHttpsMetadata: false`, no cookie without `Secure`

---

## Public origins

- a container resolves `*.localhost` to itself, so it cannot reach the edge by the public name
- must call a public origin (an OIDC issuer) at the internal host, such as `http://identity:8080`, with the public `Host`
  and `X-Forwarded-Proto: https`; the issuer in every token stays the public one
- must reach the internal host over a network the callee trusts
