# GTA VI payload catalog for PS5 Payload Manager

Custom [pldmgr](https://github.com/itsPLK/ps5-payload-manager) source that tracks the latest
[ZiZc3/VI-Patch](https://github.com/ZiZc3/VI-Patch) and [Lilpez/LPZ-Framegen](https://github.com/Lilpez/LPZ-Framegen) releases (binaries are downloaded straight from
upstream; SHA-256 pinned). A GitHub Action refreshes it every 3 hours.

Add in Payload Manager → Settings → Manage Sources:

```
https://raw.githubusercontent.com/Ben-tal/ps5-vipatch-pldmgr-repo/main/payloads.json
```
