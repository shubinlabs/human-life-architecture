# WS-C — RT-01 Base ARM64 Image Package Inventory Evidence

**Document ID:** P07-WS-C-RT01-BASE-PACKAGE-INVENTORY-EVIDENCE  
**Version:** 1.1.0  
**Status:** DIGEST-BOUND SPDX SBOM + SLSA PROVENANCE VERIFIED; PACKAGE INVENTORY INCOMPLETE — RT-01 OPEN  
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

### 2.5 Registry-published BuildKit attestations — verified candidate, not yet sufficient

A metadata-only registry audit retrieved the pinned OCI index and its ARM64 attestation manifest, then fetched only the two referenced in-toto attestation blobs. No runnable image manifest layer was downloaded.

Verified chain:

- OCI index: `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534`.
- ARM64 child: `sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72`.
- Attestation manifest: `sha256:17b9711d097eae6e1c428e319ae2461e695bbe2e67e708675f9ebabef06345a9`.
- The index descriptor has `vnd.docker.reference.type=attestation-manifest`, `vnd.docker.reference.digest` equal to the pinned child digest, `platform=unknown/unknown`, and official-images architecture annotation `arm64v8`.
- The attestation manifest contains two `application/vnd.in-toto+json` layers.

**SPDX SBOM layer**

- Predicate: `https://spdx.dev/Document`; SPDX version 2.3.
- Blob: `sha256:a2c7cfa7d9c4df5c8c16723199ed4c12a63b4d6455870c28b4a9557ae89d64e9`; 2,179,103 bytes.
- SBOM creation time: `2026-12-19T03:15:23Z`.
- Creators: Docker, Inc; `docker-scout-1.30.0`; `buildkit-0.16.0-tianon`.
- The SBOM in-toto subject includes the exact pinned ARM64 child digest.

Package-list assessment:

- 169 SPDX package records in total.
- 148 Debian PURL records, representing 122 unique Debian package/version PURLs (26 additional records are duplicate PURL entries).
- All 148 Debian PURL records expose package name and version.
- Among the 122 unique Debian PURLs, 74 explicitly identify `arm64`, 13 identify `all`, and 35 omit an architecture qualifier.
- The SBOM also contains Python/generic package records and an SPDX document-root record; it is not exclusively a Debian package list.

The SBOM therefore provides substantial package/version evidence, but does **not** meet the required package/architecture completeness threshold as currently encoded. The 35 unique PURLs without architecture cannot be silently assigned `arm64` or `all`. The SBOM also does not provide a `dpkg-query` status snapshot, manual/automatic marks, held state, or an explicit completeness assertion for the installed dpkg database.

**SLSA provenance layer**

- Predicate: `https://slsa.dev/provenance/v0.2`.
- Blob: `sha256:a40f565335962907fe193e31984d0022f6808944203dbc62f8d69a904cbe785f`; 25,196 bytes.
- Builder ID: `https://github.com/docker-library`.
- Build type: `https://mobyproject.org/buildkit@v1`.
- Source: `https://github.com/docker-library/python.git`, commit `152874b138f0b1c4699fbdcb52b174608cfbfff5`, entry point `3.13/slim-trixie/Dockerfile`.
- Five materials are recorded, including the Debian base image, BuildKit frontend and source commit.
- Provenance metadata marks parameters, environment and materials complete; `reproducible=false`.
- Its in-toto subject also includes the exact pinned ARM64 child digest.

Both in-toto blobs passed their descriptor size and SHA-256 checks; both statement subjects match the pinned child digest. The index, child and attestation manifest digests were independently checked against the registry response and local response bytes.

**Trust limitation:** the retrieved statements are in-toto JSON payloads, not a separately verified DSSE/cosign signature. This audit verifies the registry digest chain, subject binding and declared builder/source provenance; it does not claim an independent publisher-signature or transparency-log verification.

Machine-readable evidence:

- GitHub Actions run: [50896678619](https://github.com/shubinlabs/human-life-architecture/actions/runs/50896678619) — SUCCESS.
- Artifact: [p07-rt01-arm64-registry-attestation-evidence](https://github.com/shubinlabs/human-life-architecture/actions/runs/50896678619/artifacts/17479192017), ID `17479192017`.
- Artifact ZIP SHA-256: `d15c46f4e3e47326ee28af9f2aa5726484adb9d1530cc4e566757b08673fb1af`.
- The artifact contains the raw OCI index, attestation manifest, both in-toto payloads, the normalized package summary and manifest chain.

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
4. If a digest-bound candidate exists but fails completeness or provenance checks, preserve it as partial evidence, enumerate the missing fields, and keep RT-01 OPEN. Do not infer missing architecture or installed status from upstream build instructions. If no candidate exists, record **NO QUALIFYING DIGEST-BOUND INVENTORY FOUND**.
5. The remaining deterministic route would require a separately authorized read-only inspection of the exact image's package database (or an equivalent independently controlled inventory extraction). That would require obtaining image filesystem content and is outside the current no-image-pull boundary. No such inspection is authorized by this document.

A future read-only inventory inspection, if separately authorized, should capture `dpkg-query -W` output with full package/version/architecture fields, `/var/lib/dpkg/status`, and `apt-mark showmanual` / automatic-state information, all from the exact pinned child digest, with the command transcript and artifact hashes. It must not run `apt-get update`, install, remove, upgrade or otherwise mutate packages. This is a future fallback, not an action performed here.

## 2.6 Debian Snapshot source-to-binary architecture crosswalk — metadata-only

A second metadata-only audit queried the Debian Snapshot machine-readable API for all 35 unique Debian package/version PURLs without an architecture qualifier.

- Workflow: [GitHub Actions run 50898966959](https://github.com/shubinlabs/human-life-architecture/actions/runs/50898966959), SUCCESS.
- Workflow commit: `056779223121c63349490638de907c01f1df60c3`; workflow file Git blob SHA: `cbce3226cbcdea72fb46574bd883338e2fc74a22`.
- Artifact: `17479563145`; ZIP SHA-256: `4e699a9dbb059754295d5ef928d3ebb1700b61c2c87b1ad2bf7ab56dfe35b437`.
- Normalized `architecture-resolution.json` SHA-256: `d8395d877a6b87bf24708a7321ad8f6bb6bf9488119e7d9427f2159612879d6d`.
- All 35 source-package `/mr/package/{name}/{version}/binpackages` endpoints returned HTTP 200 and yielded 1,149 source-to-binary candidate records.
- The corresponding `/mr/binary/{name}/` lookup returned HTTP 200 for 13 names and HTTP 404 for 22 names; 11 exact binary-version matches were identified.
- For 11 of the 35 SBOM names, the source package also publishes a binary package with the same name. The exact same-name binary-version records expose multiple architectures (8–20 architectures per exact version), including `arm64`; this does not uniquely identify the architecture installed in the pinned image.
- For the other 24 names, the source package maps to differently named binary packages. The mapping does not establish which of those binary packages, if any, is installed in the image.
- The audit preserved 70 raw JSON API responses and hashes. It did not download `.deb` files or image layers. No Debian Release/InRelease signature verification was performed as part of this API crosswalk.

**Assessment:** the crosswalk clarifies source-to-binary naming and confirms that ARM64 builds exist for some exact same-name binary versions, but it cannot determine the installed binary package set or installed architecture for the pinned image. It therefore does not close the 35 missing qualifiers or supply dpkg status, manual/automatic marks, or held state. No SBOM architecture qualifiers have been rewritten or inferred.

## 6. RT-01 disposition — historical metadata-only assessment, superseded by §2.7

At the metadata-only checkpoint documented in this section, RT-01 remained OPEN because the registry SBOM did not expose installed dpkg state and the 35 unqualified PURLs had not yet been resolved. That was the correct disposition at that time; it is **not the current RT-01 status**.

The owner subsequently authorized a narrowly scoped read-only inspection of the exact pinned ARM64 child digest, including the necessary OCI layer downloads. The inspection and SBOM reconciliation are recorded in §2.7 below. On that later evidence, RT-01 is **CLOSED — INSTALLED INVENTORY VERIFIED**. The 35 unqualified PURLs are source-package references, not installed binary packages missing architecture qualifiers.

The earlier trust limitation remains: the in-toto statements were digest-bound and their subject digests verified, but no separate DSSE/cosign publisher signature or transparency-log verification is claimed. This provenance limitation does not negate the independently verified installed dpkg inventory.

RT-02 is separately **CLOSED — BASE-AWARE APT SIMULATION VERIFIED**; see §7 and the base-aware simulation record in `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md` §8. Runtime recipe readiness remains NOT BUILD-READY pending the other WS-C gates.
## 2.7 Read-only inspection of the exact pinned ARM64 package database

The owner explicitly authorized read-only inspection of the package database for the exact pinned ARM64 child digest, including download of the necessary OCI layers, without running the image, installing packages or provisioning. The inspection completed successfully.

- Workflow: [GitHub Actions run 50899714792](https://github.com/shubinlabs/human-life-architecture/actions/runs/50899714792), SUCCESS; workflow commit `f630625dc5172fb06058f4961cde647b5a3ab46d`; workflow blob `fd6941ffde60014d99157e96ecc0b87e3ca1be47`.
- Artifact: `17481295994`; ZIP SHA-256 `ab75a4a30cf55fa9c3356256fe7c64b1b4b9b022e503d82051d9d7221905c985`.
- Pinned OCI index digest verified: `sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534`.
- Pinned child manifest digest verified: `sha256:fef1bf0551bb3484ded65b80d46c43ac63aad610c92c162baccf0350554ece72`; config reports `linux/arm64`. Four layer blobs were downloaded and each digest and size verified. Only selected package-database paths were reconstructed; no arbitrary root filesystem extraction or image execution occurred.
- Dpkg status contains 87 records, all `install ok installed`: 74 `arm64` and 13 `all`. `status` and `status-old` are byte-identical (SHA-256 `fe4cce1f787a07f532c4eec2f1d22af33d52b8ed54495e48beb3c1875c3eb870`).
- APT `extended_states` is present (SHA-256 `0b4e49a4a831504a83c4fb788151a7dde6d98b472211c3504d6e24e0d0200146`): 60 installed records carry `Auto-Installed: 1`; 27 installed records are not listed as auto. The latter are reported as not-auto-marked, without asserting a separate explicit manual flag. No hold selections were found in dpkg status.
- Durable normalized inventory: `evidence/WS_C_RT01_PINNED_ARM64_DPKG_INVENTORY_V1.json`; SHA-256 `c9a46a7339f0324e2a1108242ef0fce832925fa4b8fd68f675ec17e0dae54d8f`. It records all 87 installed package/version/architecture rows and APT mark state. The original artifact also preserves the selected raw package-database files and per-layer digests.

### Reconciliation with the digest-bound SPDX SBOM

- SPDX contains 169 package records, 148 Debian PURL rows and 122 unique Debian PURLs (26 duplicate rows).
- The 122 unique Debian PURLs divide into 87 architecture-qualified binary-package PURLs and 35 architecture-unqualified source-package PURLs.
- All 87 installed dpkg package/version/architecture tuples match the 87 qualified binary PURLs exactly: no installed binary package is missing from that set, and no extra qualified binary PURL remains unmatched.
- All 35 unqualified source-package PURLs map through the previously captured Debian Snapshot source-to-binary crosswalk to at least one exact-version binary package present in the installed dpkg inventory. These 35 entries are source-package references, not 35 installed binary packages with missing architecture qualifiers.
- Therefore, the earlier “35 missing architecture qualifiers” interpretation is corrected: the installed binary inventory is complete and architecture-consistent with the SBOM. Source-package PURLs retain no architecture qualifier by design.

**RT-01 assessment:** the pinned child digest, installed dpkg package/version/architecture inventory, APT auto-mark state and hold state are now evidenced and reconciled against the SBOM. RT-01 is eligible for closure; RT-02 remains OPEN and must be handled as a separate base-aware APT simulation workstream.

## 7. Explicit non-actions and relationship to RT-02

- No image build, provisioning, container/engine startup or image command execution. For the owner-approved RT-01 inspection in §2.7, the four exact pinned OCI layer blobs were downloaded and only selected dpkg/APT database files were reconstructed in a disposable runner.
- No package archive download, package installation, removal or upgrade.
- No provisioning, container creation/startup, PostgreSQL/OpenSearch startup, endpoint test, candidate load or benchmark.
- No changes to Revision-007.

RT-01 is **CLOSED — INSTALLED INVENTORY VERIFIED** on the basis of §2.7. RT-02 is now **CLOSED — BASE-AWARE APT SIMULATION VERIFIED**: the exact installed package state was used to resolve a 10-package incremental ARM64 plan from the signed Debian Snapshot metadata; see `WS_C_DEBIAN_ARM64_LIBPQ5_DEPENDENCY_CLOSURE_V1.md` §8. No package archive was downloaded or installed. The original empty-status 18/21-package closures remain conservative reference baselines only.
