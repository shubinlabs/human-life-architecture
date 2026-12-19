# WS-C ARM64 dependency audit

- Source commit: 51c97d9becdf06fe0c9953ef86edc607a4e159bb
- Runner: Linux / ARM64
- Python: Python 3.13.18
- uv: uv 0.10.0
- Installation: uv sync --locked --no-install-project --no-build — SUCCESS
- Build policy: binary distributions only; source builds disabled
- PostgreSQL extensions: none
- OpenSearch plugins: none

## Resolved dependency tree

~~~text
opensearch-py v3.2.0
├── certifi v2026.11.20
├── events v0.5
├── opensearch-protobufs v1.2.0
│   ├── grpcio v1.86.1
│   │   └── typing-extensions v4.16.0
│   └── protobuf v7.37.1
├── python-dateutil v4.0.0
│   └── tzdata v2026.6
├── requests v2.34.2
│   ├── certifi v2026.11.20
│   ├── charset-normalizer v3.5.3
│   ├── idna v3.22
│   └── urllib3 v2.8.1
└── urllib3 v2.8.1
psycopg v3.3.10
psycopg-pool v3.3.4
└── typing-extensions v4.16.0
~~~
