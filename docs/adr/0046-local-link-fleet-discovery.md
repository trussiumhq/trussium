# ADR 0046: Local-link fleet discovery

- **Status:** Accepted
- **Date:** 2026-12-17

## Context

The Agent Harness can register a Sandbox by endpoint and credentials, but users
must currently find the node's address themselves. Fleet nodes should be easy to
find on a private Wi-Fi/LAN, including a network with no internet gateway. The
Sandbox executes computer and filesystem actions, so discovery must not imply
that an advertised node is trusted or that it has been authorized.

## Decision

- Use optional mDNS/DNS-SD on the local link to advertise Trussium MCP Sandbox
  nodes. The Sandbox advertises only a stable node ID, friendly hostname, a
  unique resolvable DNS-SD endpoint hostname, port, transport scheme, and
  bounded capability hints. The endpoint hostname can include a stable node-ID
  suffix so duplicate friendly names can resolve without identity collisions.
  It never publishes credentials, approval secrets, allowlists, or workspace
  paths.
- The Sandbox advertisement is disabled by default and can be scoped to one
  private interface. The Harness performs a bounded scan only after the user
  enables discovery and requests a scan; it also supports an optional interface
  address and preserves manual endpoint entry.
- Treat every discovery record as untrusted. The user chooses a discovered node
  and supplies its per-node bearer token and approval secret. The Harness
  connects to the DNS-SD endpoint hostname, authenticates `/node/info`, and
  verifies the returned node ID and friendly hostname against the selected
  advertisement before saving the connection.
- Discovery does not register, authorize, select a run target, or dispatch a
  tool. A run remains bound to the user's explicit target and fails closed if
  that target becomes unavailable.
- Use HTTPS for credentials and tool traffic when a trusted certificate is
  configured and the Harness can validate the DNS-SD endpoint hostname. Plain
  HTTP over Wi-Fi is unencrypted; a spoofed advertisement can capture a bearer token
  before identity verification. The UI must require explicit acknowledgement
  before sending credentials over discovered HTTP, and documentation limits it
  to a trusted private LAN. mDNS provides neither authentication nor encryption.
- Do not add broad subnet scanning, automatic pairing codes, NAT traversal, or
  cloud relay as part of local discovery.

## Consequences

- Discovery works without public DNS or internet access when devices share a
  link that passes multicast and peer-to-peer traffic.
- Wi-Fi client isolation, multicast filtering, and host firewalls can prevent
  discovery. mDNS generally does not cross routers or VLANs. Manual endpoint
  entry remains the fallback.
- Advertised capability data is only a hint until the authenticated Sandbox
  response is checked. A spoofed record cannot itself authorize actions, but
  users must verify device identity before providing credentials.
- Deterministic unit and CI integration tests can cover record parsing, expiry,
  explicit connection, identity mismatch, and no-auto-selection. A separate
  test across independently networked devices is still required to claim
  physical Wi-Fi/LAN validation.

## Alternatives considered

- **Broad subnet scanning:** rejected because it probes unrelated devices, does
  not provide a stable service identity, and is unnecessary for same-link
  service discovery.
- **Manual endpoint entry only:** retained as a fallback, but does not address
  the usability gap for local devices.
- **Pairing codes:** deferred until there is authenticated issuance, expiry,
  revocation, and secure secret storage.
- **Cloud relay or NAT traversal:** deferred because it introduces a remote
  control plane, connectivity dependencies, and a separate authentication and
  threat-model problem.
