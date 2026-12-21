# WS-C — RT-01 Base ARM64 Image Package Inventory Evidence

**Document ID:** P07-WS-C-RT01-BASE-PACKAGE-INVENTORY-EVIDENCE  
**Version:** 1.0.0  
**Status:** EVIDENCE REQUIREMENTS ESTABLISHED — ACTUAL INVENTORY NOT VERIFIED — RT-01 OPEN  
**Date:** 2026-12-21  
**Scope:** Metadata-only evidence assessment for the owner-pinned Python base image; no image pull, layer download, package download or installation.

## 1. Question and pinned subject

RT-01 asks for the actual installed Debian package inventory of this exact platform-specific image:

- Image: `docker.io/library/python:3.13.18-slim-trixie`
- Platform: `linux/arm64/v8`
- ARM64 child manifest digest: `sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72`
- OCI index digest previously recorded by the parity audit: `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534`

The child digest, not a mutable tag or the multi-platform index alone, is the identity to which any accepted inventory evidence must bind.

## 2. Evidence already available — useful but insufficient

### 2.1 Registry manifest/config metadata

The existing metadata audit verified the OCI index digest, selected the unique `linux/arm64/v8` child, fetched the child manifest by digest, checked the registry `Docker-Content-Digest` and local manifest SHA-256, and inspected the small config blob for `os=linux` and `architecture=arm64`.

This proves image identity and platform metadata. An OCI manifest/config does not enumerate the installed Debian package database and therefore cannot close RT-01.

### 2.2 Docker Hub layer-history view

Docker Hub exposes a layer-history page for the exact ARM64 child digest. It reports the matching child digest, architecture, layer sizes and command history. The displayed history includes the Debian base layer and Python image build layers, but it is not a complete, authoritative `dpkg` inventory. Layer commands do not prove the final installed package set after package cleanup and autoremove.

Source: [Docker Hub — exact ARM64 child digest and layer history](https://hub.docker.com/layers/arm64v8/python/3.13-slim-trixie/images/sha256-fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72).

### 2.3 Upstream Dockerfile

The Docker Official Image source at immutable upstream commit `152874b138f0b1c4699fbdcb52b174608cfbfff5` shows that the slim Trixie image starts from `debian:trixie-slim`, installs runtime dependencies (`ca-certificates`, `netbase`, `tzdata`), temporarily installs Python build dependencies, marks packages automatic/manual, and purges automatically removable packages after building Python.

Source: [docker-library/python — 3.13/slim-trixie/Dockerfile at commit 152874b](https://github.com/docker-library/python/blob/152874b138f0b1c4699fbdcb52b174608cfbfff5/3.13/slim-trixie/Dockerfile).

This is strong evidence of the intended build procedure, not the final package inventory. The result also depends on the Debian base image resolved at build time, the package repository state, dependency resolution, and the effect of `apt-mark` / `apt-get purge --auto-remove`. The Dockerfile alone cannot establish the final package versions or prove which packages survived in the pinned child image.

### 2.4 Existing Debian dependency closures

The 18-package libpq closure and 21-package CA-enabled closure were both resolved with an intentionally empty installed-package status. They are conservative reference closures, not the base image's installed inventory and not a base-aware delta. Their contents must not be used as a substitute for RT-01.

## 3. Acceptable metadata-only evidence for RT-01

RT-01 can be closed without downloading image layers only if a complete package inventory already exists as a separately retrievable metadata artifact and is cryptographically bound to the exact ARM64 child digest.

Preferred evidence, in order:

1. **Producer-published, digest-bound SBOM or package manifest** (SPDX or CycloneDX) for the exact child digest. It must enumerate Debian OS packages, not only application/Python dependencies; include package name, version and architecture; identify the image digest and platform; state the generation method/tool and timestamp; and provide a verifiable signature, provenance statement or equivalent trusted publisher binding.
2. **Trusted registry/security-scanner SBOM** for the exact child digest, provided the report exposes the complete OS package list and versions, clearly identifies the scanned child digest/platform, records scanner/tool version and scan time, and can be independently retrieved and hashed. A vulnerability summary or package count alone is insufficient.
3. **Existing upstream build attestation or CI artifact** that contains the final post-build package inventory for this exact digest and can be linked to the official image build provenance. A build recipe, base-image SBOM, or unbound artifact is insufficient.

For any candidate artifact, preserve the raw source response/file, retrieval URL and timestamp, exact subject digest/platform, publisher or scanner identity, signature/attestation verification result, artifact SHA-256, and a normalized package list. Do not silently combine inventories from different architectures, tags, index digests or image revisions.

### Required inventory fields

At minimum, the accepted machine-readable record must contain:

- `package` (Debian binary package name);
- `version` (full Debian version, including epoch/revision);
- `architecture` (`arm64` or `all`);
- inventory subject (exact child manifest digest and `linux/arm64/v8`);
- evidence producer, tool/version, generation timestamp and provenance/signature status.

For RT-02 readiness, additional package-manager state is desirable and may be mandatory depending on the resolver: installed status, manual/automatic mark, held state, and relevant APT source/preferences state. These are not guaranteed to be present in a conventional SBOM.

## 4. Evidence that does not close RT-01

The following are explicitly insufficient on their own:

- OCI index, child manifest, config blob, image labels or layer digests;
- Dockerfile/source repository or package-install command history;
- Docker Hub layer sizes, vulnerability totals, package counts, or a scanner page that does not expose a complete digest-bound package/version/architecture list;
- Debian snapshot package indexes or empty-status dependency closure;
- package lists for the mutable tag, another platform, another child digest, or a parent Debian image;
- Python `uv.lock`, `pip freeze`, or Python dependency export (these do not describe Debian OS packages);
- inferred package inventory based on the Dockerfile's declared runtime dependencies.

## 5. Decision path under the current no-pull/no-install boundary

1. Search for an existing SBOM, package manifest or attestation already published for the exact child digest. This may use registry/API metadata and small attestation artifacts only; it must not fetch image config/layer filesystem content beyond the already approved manifest/config metadata.
2. Verify the artifact's subject digest, platform, completeness, provenance/signature and artifact hash.
3. If it passes every requirement in §3, record the normalized inventory and close RT-01 by owner acceptance; preserve all raw evidence.
4. If no qualifying artifact exists, record the search result as **NO QUALIFYING DIGEST-BOUND INVENTORY FOUND** and keep RT-01 OPEN. Do not infer the inventory from upstream build instructions.
5. The remaining deterministic route would require a separately authorized read-only inspection of the exact image's package database (or an equivalent independently controlled inventory extraction). That would require obtaining image filesystem content and is outside the current no-image-pull boundary. No such inspection is authorized by this document.

A future read-only inventory inspection, if separately authorized, should capture `dpkg-query -W` output with full package/version/architecture fields, `/var/lib/dpkg/status`, and `apt-mark showmanual` / automatic-state information, all from the exact pinned child digest, with the command transcript and artifact hashes. It must not run `apt-get update`, install, remove, upgrade or otherwise mutate packages. This is a future fallback, not an action performed here.

## 6. RT-01 disposition

**RT-01 remains OPEN.** The evidence requirements are now explicit, but the reviewed materials do not contain a complete, trusted package inventory bound to child digest `sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72`.

The upstream Dockerfile and Docker Hub layer-history page provide useful corroboration of the image's build lineage, but neither proves the final installed package inventory. No image layer was pulled or downloaded, no package archive was downloaded or installed, and no container or engine was started.

## 7. Explicit non-actions and relationship to RT-02

- No image pull, image build, image-layer download or filesystem extraction.
- No package archive download, package installation, removal or upgrade.
- No provisioning, container creation/startup, PostgreSQL/OpenSearch startup, endpoint test, candidate load or benchmark.
- No changes to Revision-007.

RT-02 remains **OPEN**. It depends on a qualifying RT-01 inventory plus the package-manager state and signed Debian snapshot metadata needed for a base-aware APT simulation. The existing empty-status 18/21-package closures remain reference baselines only.
