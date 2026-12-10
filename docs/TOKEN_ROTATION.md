# Token Rotation — CDT-AutoCAD

> Status: procedure only. There is no known compromise; rotate only when the
> owner orders it, or immediately if host access is suspected.

## 1. The two credentials (do not confuse them)

| Credential | What it unlocks | Where it lives (`.227`) |
| --- | --- | --- |
| `CDT_AUTOCAD_AUTH_TOKEN` | Gateway/client → provider HTTP/supervisor transport | `~/.config/slnctrz-cdt/autocad.env` (`EnvironmentFile`, mode `0600`) + gateway registration (owner console) |
| Runtime token (`secrets/runtime-auth`) | Provider → workstation agent on `192.168.1.171:8057` | `~/.local/share/slnctrz-providers/cdt-autocad/v0.4.2/secrets/runtime-auth` **and** `v0.4.3/secrets/runtime-auth` (mode `0600`; the two copies must stay byte-identical) |

The runtime token is also relayed on the Windows host via DPAPI
(`scripts/autocad_mcp_relay.py` reads it through a `SecureString`); the agent
itself is started with `--token-file <private-file>` (see
`OPERATIONS_RUNBOOK.md` §12). The runtime binding
(`state/pilot-binding.json`, generation id) is **not** a credential and does
not change on rotation.

## 2. Preconditions

- Pending recovery is zero and no mutation is in flight (`system_status`).
- Never rotate during a live session; rotation takes effect at the next
  service/agent restart, and live is restarted only on the owner's order.
- Never write a token value into the repository, a log, a chat message, a
  command line, or a URL. Generate it into the private file directly.

## 3. Rotate the provider HTTP token

1. Generate a new token into a private file (mode `0600`), e.g. with
   `python3 -c "import secrets; print(secrets.token_urlsafe(32))"` writing
   stdout to the file — do not paste the value anywhere else.
2. Update the gateway registration (owner console) **and** `autocad.env` to
   the new value.
3. Restart the provider service (owner order only) and verify
   `system_status` answers with the new token.
4. Negative check: the old token must now fail authentication.

## 4. Rotate the runtime token

1. Generate the new token as above.
2. On the Windows workstation (owner action on `.171`), replace the agent's
   `--token-file` content and re-encrypt the DPAPI relay secret if one is
   stored there.
3. Replace **both** `.227` copies (`v0.4.2` and `v0.4.3`
   `secrets/runtime-auth`) with the identical new bytes, mode `0600`.
   Verify with `cmp` (exit code only — never print the token or its hash).
4. Restart the workstation agent and the `.227` provider (owner order only),
   then verify `system_status` and `native_integrity_status`. The binding
   generation in `pilot-binding.json` stays valid across a token rotation;
   if the first heartbeat reports a generation mismatch, stop and reconcile
   per `OPERATIONS_RUNBOOK.md` §12 instead of retrying.

## 5. Why environment variables are second choice

A token passed via a bare environment variable is readable from
`/proc/<pid>/environ` by any local user able to read the provider process
environ (threat-model row T18). Prefer the token file / `EnvironmentFile`
(mode `0600`) on any shared host, and treat any suspected host access as a
rotation trigger.
