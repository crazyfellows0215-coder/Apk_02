# Sixth Sense online updates

This directory is the update channel used by Sixth Sense Mobile starting with 1.21-dev171.

- `latest.json`: current stable-channel manifest.
- Future launcher releases may be published as one HTTPS file or as SHA-256-verified base64 chunks.
- The launcher verifies the complete SHA-256, compiles the downloaded Python file, checks its reported version, backs up the current launcher, then restarts locally.
- Save files, image cache, and EasyGen settings are not update payloads.

Do not point the manifest at untrusted launcher files.
