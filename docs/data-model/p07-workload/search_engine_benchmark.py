#!/usr/bin/env python3
"""Disposable, synthetic-only PostgreSQL FTS vs OpenSearch benchmark.

P-07-007 adds a like-for-like TCP endpoint probe and separate protocol readiness metrics.

The corpus is derived deterministically from the approved P-07 profile. Search text is
synthetic and exists only to exercise the two engines with identical documents.
No HLA production schema, data, IAM adapter, or deployment is touched.
"""
from __future__ import annotations
import concurrent.futures, json, os, statistics, time, threading, urllib.request, urllib.error, subprocess, re, socket
from http.client import HTTPConnection
from psycopg.conninfo import conninfo_to_dict
from urllib.parse import urlsplit
from pathlib import Path

import psycopg

PG_DSN = os.environ["PG_DSN"]
OS_URL = os.environ.get("OS_URL", "http://localhost:9200").rstrip("/")
INDEX = "hla-p07-benchmark"
_OS_PARSED = urlsplit(OS_URL)
_OS_HOST = _OS_PARSED.hostname or "localhost"
_OS_PORT = _OS_PARSED.port or (443 if _OS_PARSED.scheme == "https" else 80)
_PG_INFO = conninfo_to_dict(PG_DSN)
_PG_HOST = _PG_INFO.get("host") or "localhost"
_PG_PORT = int(_PG_INFO.get("port") or 5432)
_os_http_local = threading.local()
_METRIC_LOCK = threading.Lock()
_METRICS = {
    engine: {"connection_attempts": 0, "successful_connections": 0, "reconnects": 0,
             "retries": 0, "timeouts": 0, "connection_errors": 0,
             "connection_setup_ms": [], "transport_tcp_connect_ms": [], "client_ready_ms": [],
             "transport_probe_attempts": 0, "transport_probe_successes": 0,
             "transport_probe_timeouts": 0, "transport_probe_errors": 0}
    for engine in ("postgresql", "opensearch")
}
def record_metric(engine, key, value=1):
    with _METRIC_LOCK:
        if key in ("connection_setup_ms", "transport_tcp_connect_ms", "client_ready_ms"):
            _METRICS[engine][key].append(round(value, 3))
        else:
            _METRICS[engine][key] += value

def probe_tcp_connect(engine, host, port):
    """Measure a standalone TCP handshake to the engine endpoint, identically for both."""
    record_metric(engine, "transport_probe_attempts")
    started = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=60):
            elapsed = (time.perf_counter() - started) * 1000
        record_metric(engine, "transport_probe_successes")
        record_metric(engine, "transport_tcp_connect_ms", elapsed)
        return elapsed
    except (TimeoutError, socket.timeout):
        record_metric(engine, "transport_probe_timeouts")
        record_metric(engine, "transport_probe_errors")
        raise
    except OSError:
        record_metric(engine, "transport_probe_errors")
        raise

def connect_pg(reconnect=False):
    record_metric("postgresql", "connection_attempts")
    if reconnect:
        record_metric("postgresql", "reconnects")
    try:
        probe_tcp_connect("postgresql", _PG_HOST, _PG_PORT)
        client_started = time.perf_counter()
        conn = psycopg.connect(PG_DSN, connect_timeout=60)
        ready_ms = (time.perf_counter()-client_started)*1000
        record_metric("postgresql", "successful_connections")
        record_metric("postgresql", "client_ready_ms", ready_ms)
        # Keep the legacy field as an alias for compatibility with prior artifact readers.
        record_metric("postgresql", "connection_setup_ms", ready_ms)
        return conn
    except (TimeoutError, socket.timeout):
        record_metric("postgresql", "timeouts")
        record_metric("postgresql", "connection_errors")
        raise
    except Exception:
        record_metric("postgresql", "connection_errors")
        raise

def prepare_os_connection(reconnect=False):
    conn = getattr(_os_http_local, "conn", None)
    if conn is not None and conn.sock is not None:
        return conn
    was_connected_before = conn is not None
    record_metric("opensearch", "connection_attempts")
    if reconnect or was_connected_before:
        record_metric("opensearch", "reconnects")
    conn = HTTPConnection(_OS_HOST, _OS_PORT, timeout=60)
    try:
        probe_tcp_connect("opensearch", _OS_HOST, _OS_PORT)
        client_started = time.perf_counter()
        conn.connect()
        # A completed root request validates HTTP readiness, not only TCP socket creation.
        conn.request("GET", "/")
        ready_response = conn.getresponse()
        ready_response.read()
        if ready_response.status >= 400:
            raise RuntimeError(f"OpenSearch HTTP readiness check failed: {ready_response.status}")
        ready_ms = (time.perf_counter()-client_started)*1000
        _os_http_local.conn = conn
        record_metric("opensearch", "successful_connections")
        record_metric("opensearch", "client_ready_ms", ready_ms)
        record_metric("opensearch", "connection_setup_ms", ready_ms)
        return conn
    except (TimeoutError, socket.timeout):
        record_metric("opensearch", "timeouts")
        record_metric("opensearch", "connection_errors")
        _os_http_local.conn = None
        raise
    except Exception:
        record_metric("opensearch", "connection_errors")
        _os_http_local.conn = None
        raise

BATCH = 1000
VOCAB = {
    "en": ["knowledge", "science", "learning", "evidence", "research", "history", "system", "content"],
    "ru": ["знание", "наука", "обучение", "свидетельство", "исследование", "история", "система", "контент"],
    "de": ["wissen", "wissenschaft", "lernen", "beleg", "forschung", "geschichte", "system", "inhalt"],
}
QUERIES = [("en", "knowledge"), ("en", "science"), ("ru", "знание"), ("ru", "наука"),
           ("de", "wissen"), ("de", "forschung")]

def http(method, path, body=None, content_type="application/json"):
    data = None if body is None else (body if isinstance(body, bytes) else json.dumps(body).encode())
    req = urllib.request.Request(OS_URL + path, data=data, method=method,
                                 headers={"Content-Type": content_type})
    with urllib.request.urlopen(req, timeout=60) as res:
        raw = res.read()
        return json.loads(raw) if raw else {}

def make_docs():
    # Fixed-size workload, deliberately smaller than the full corpus initially.
    # The approved full corpus is generated and retained separately as its own evidence.
    for i in range(100_000):
        locale = ("en", "ru", "de")[i % 3]
        words = VOCAB[locale]
        # Every document gets two deterministic known terms and neutral filler.
        a, b = words[(i // 3) % len(words)], words[(i // 7 + 2) % len(words)]
        yield {
            "id": f"doc-{i:06d}", "locale": locale,
            # Keep locale, publication state and visibility statistically independent.
            "publication_state": ("Published", "Draft", "Retracted")[(i // 3) % 3],
            "visibility": ("Public", "Private", "Restricted")[(i // 7) % 3],
            "is_current": i % 5 != 0,
            "body": f"{a} {b} {a} synthetic document {i:06d}",
        }

def setup_pg(conn):
    with conn.cursor() as cur:
        cur.execute("DROP TABLE IF EXISTS p07_search_bench")
        cur.execute("""CREATE UNLOGGED TABLE p07_search_bench(
            id text PRIMARY KEY, locale text NOT NULL, publication_state text NOT NULL,
            visibility text NOT NULL, is_current boolean NOT NULL, body text NOT NULL,
            search_vector tsvector GENERATED ALWAYS AS
              (to_tsvector('simple', coalesce(body,''))) STORED)""")
        cur.execute("CREATE INDEX p07_search_bench_fts ON p07_search_bench USING GIN(search_vector)")
    conn.commit()

def load_pg(conn, docs):
    with conn.cursor() as cur:
        cur.executemany("""INSERT INTO p07_search_bench
          (id,locale,publication_state,visibility,is_current,body)
          VALUES (%(id)s,%(locale)s,%(publication_state)s,%(visibility)s,%(is_current)s,%(body)s)""", docs)
    conn.commit()

def setup_os():
    try: http("DELETE", "/" + INDEX)
    except urllib.error.HTTPError as e:
        if e.code != 404: raise
    http("PUT", "/" + INDEX, {"settings":{"number_of_shards":1,"number_of_replicas":0},
         "mappings":{"properties":{"id":{"type":"keyword"},"locale":{"type":"keyword"},
         "publication_state":{"type":"keyword"},"visibility":{"type":"keyword"},
         "is_current":{"type":"boolean"},"body":{"type":"text"}}}})
    deadline=time.time()+120
    while time.time()<deadline:
        try:
            if http("GET","/_cluster/health").get("status") in ("yellow","green"): return
        except Exception: pass
        time.sleep(2)
    raise RuntimeError("OpenSearch did not become healthy")

def load_os(docs):
    for start in range(0,len(docs),BATCH):
        chunk=docs[start:start+BATCH]
        lines=[]
        for d in chunk:
            lines.append(json.dumps({"index":{"_index":INDEX,"_id":d["id"]}}))
            lines.append(json.dumps(d))
        response = http("POST","/_bulk?refresh=false",("\n".join(lines)+"\n").encode(),"application/x-ndjson")
        if response.get("errors"):
            failures = [item for item in response.get("items", []) if any(v.get("error") for v in item.values())]
            raise RuntimeError(f"OpenSearch bulk indexing reported {len(failures)} failed items: {failures[:3]}")
    http("POST",f"/{INDEX}/_refresh",{})

def pg_search(conn, locale, term):
    with conn.cursor() as cur:
        cur.execute("""SELECT id FROM p07_search_bench
          WHERE search_vector @@ plainto_tsquery('simple', %s)
            AND locale=%s AND publication_state='Published'
            AND visibility='Public' AND is_current=true LIMIT 20""",(term,locale))
        return [r[0] for r in cur.fetchall()]

def os_search(locale, term):
    q={"size":20,"query":{"bool":{"must":[{"match":{"body":term}}],
       "filter":[{"term":{"locale":locale}},{"term":{"publication_state":"Published"}},
                 {"term":{"visibility":"Public"}},{"term":{"is_current":True}}]}}}
    for attempt in range(2):
        conn=prepare_os_connection()
        try:
            conn.request("POST",f"/{INDEX}/_search",body=json.dumps(q),
                         headers={"Content-Type":"application/json"})
            response=conn.getresponse()
            raw=response.read()
            if response.status>=400:
                raise RuntimeError(f"OpenSearch HTTP {response.status}: {raw[:400]!r}")
            return [x["_id"] for x in json.loads(raw)["hits"]["hits"]]
        except (TimeoutError, socket.timeout):
            record_metric("opensearch", "timeouts")
            record_metric("opensearch", "connection_errors")
            try: conn.close()
            except Exception: pass
            _os_http_local.conn=None
            if attempt == 1: raise
            record_metric("opensearch", "retries")
            prepare_os_connection(reconnect=True)
        except OSError:
            record_metric("opensearch", "connection_errors")
            try: conn.close()
            except Exception: pass
            _os_http_local.conn=None
            if attempt == 1: raise
            record_metric("opensearch", "retries")
            prepare_os_connection(reconnect=True)

def summarize(values):
    values=sorted(values)
    if not values: return {"requests":0,"errors":0}
    def pct(p): return round(values[min(len(values)-1, int((len(values)-1)*p))],3)
    return {"requests":len(values),"p50_ms":pct(.50),"p95_ms":pct(.95),"p99_ms":pct(.99),
            "mean_ms":round(statistics.mean(values),3),"min_ms":round(values[0],3),
            "max_ms":round(values[-1],3)}

def docker_service_ids():
    raw=subprocess.run(["docker","ps","--format","{{.ID}} {{.Image}}"],check=True,
                       capture_output=True,text=True).stdout
    found={}
    for line in raw.splitlines():
        parts=line.split(maxsplit=1)
        if len(parts)!=2: continue
        cid,image=parts
        if image.startswith("postgres:17"): found["postgresql"]=cid
        if image.startswith("opensearchproject/opensearch:2.19.1"): found["opensearch"]=cid
    if set(found)!={"postgresql","opensearch"}:
        raise RuntimeError(f"Could not identify both benchmark service containers: {found}")
    return found

def restart_services():
    ids=docker_service_ids()
    subprocess.run(["docker","restart",ids["postgresql"],ids["opensearch"]],
                   check=True,capture_output=True,text=True,timeout=180)
    deadline=time.time()+240
    while time.time()<deadline:
        states={}
        for name,cid in ids.items():
            raw=subprocess.run(["docker","inspect","--format",
                "{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}",cid],
                check=True,capture_output=True,text=True).stdout.strip()
            states[name]=raw
        if all(v=="healthy" for v in states.values()): return
        time.sleep(3)
    raise RuntimeError(f"Benchmark containers did not become healthy after restart: {states}")

def resource_sampler():
    stop=threading.Event()
    samples=[]
    def sample():
        while not stop.wait(1):
            try:
                raw=subprocess.run(["docker","stats","--no-stream","--format",
                    "{{.Name}}|{{.CPUPerc}}|{{.MemUsage}}|{{.MemPerc}}"],
                    capture_output=True,text=True,timeout=15,check=True).stdout
                for line in raw.splitlines():
                    parts=line.split("|")
                    if len(parts)==4:
                        samples.append({"container":parts[0],"cpu_percent":parts[1],
                                        "memory_usage":parts[2],"memory_percent":parts[3]})
            except Exception as exc:
                samples.append({"sampling_error":str(exc)[:240]})
    thread=threading.Thread(target=sample,daemon=True)
    thread.start()
    return stop,thread,samples

def resource_summary(samples):
    by_container={}
    for item in samples:
        if "container" not in item: continue
        row=by_container.setdefault(item["container"],{"samples":0,"cpu_percent_max":0.0,
                                                        "memory_percent_max":0.0,"memory_bytes_max":0,
                                                        "memory_usage_max":""})
        row["samples"]+=1
        try: row["cpu_percent_max"]=max(row["cpu_percent_max"],float(item["cpu_percent"].rstrip("%")))
        except Exception: pass
        try: row["memory_percent_max"]=max(row["memory_percent_max"],float(item["memory_percent"].rstrip("%")))
        except Exception: pass
        token=item["memory_usage"].split("/")[0].strip()
        match=re.match(r"^([0-9.]+)(B|KiB|MiB|GiB|TiB)$",token)
        if match:
            factor={"B":1,"KiB":1024,"MiB":1024**2,"GiB":1024**3,"TiB":1024**4}[match.group(2)]
            size=int(float(match.group(1))*factor)
            if size>row["memory_bytes_max"]:
                row["memory_bytes_max"]=size
                row["memory_usage_max"]=token
    return {"sampling_interval_seconds":1,"containers":by_container,
            "sampling_errors":[x["sampling_error"] for x in samples if "sampling_error" in x]}

def measure_batch(fn,n,prepare=None):
    values=[]
    for i in range(n):
        locale,term=QUERIES[i%len(QUERIES)]
        if prepare is not None: prepare()
        t=time.perf_counter(); fn(locale,term); values.append((time.perf_counter()-t)*1000)
    return values

def run_concurrent(engine,workers,requests_per_worker):
    latencies=[]
    errors=[]
    lock=threading.Lock()
    barrier=threading.Barrier(workers)
    total=workers*requests_per_worker
    started=time.perf_counter()
    def worker(worker_id):
        conn=None
        try:
            # Both clients establish one persistent connection per worker before
            # the synchronized request phase; connection setup is measured separately.
            if engine=="postgresql": conn=connect_pg()
            else: prepare_os_connection()
            barrier.wait(timeout=180)
            for j in range(requests_per_worker):
                locale,term=QUERIES[(worker_id*requests_per_worker+j)%len(QUERIES)]
                t=time.perf_counter()
                try:
                    try:
                        if engine=="postgresql": pg_search(conn,locale,term)
                        else: os_search(locale,term)
                    except (psycopg.OperationalError, psycopg.InterfaceError) as exc:
                        record_metric("postgresql", "connection_errors")
                        if isinstance(exc, (TimeoutError, socket.timeout)):
                            record_metric("postgresql", "timeouts")
                        record_metric("postgresql", "retries")
                        if conn is not None:
                            try: conn.close()
                            except Exception: pass
                        conn=connect_pg(reconnect=True)
                        pg_search(conn,locale,term)
                    elapsed=(time.perf_counter()-t)*1000
                    with lock: latencies.append(elapsed)
                except (TimeoutError, socket.timeout) as exc:
                    record_metric(engine, "timeouts")
                    if engine == "postgresql": record_metric(engine, "connection_errors")
                    with lock: errors.append(str(exc)[:240])
                except Exception as exc:
                    with lock: errors.append(str(exc)[:240])
        except Exception as exc:
            try: barrier.abort()
            except Exception: pass
            with lock: errors.extend([str(exc)[:240]]*requests_per_worker)
        finally:
            if conn is not None: conn.close()
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(worker,range(workers)))
    elapsed=time.perf_counter()-started
    stats=summarize(latencies)
    stats.update({"workers":workers,"requests_target":total,"successes":len(latencies),
                  "errors":len(errors),"elapsed_seconds":round(elapsed,3),
                  "throughput_requests_per_second":round(len(latencies)/elapsed,2) if elapsed else 0,
                  "error_samples":errors[:10]})
    return stats

def pg_diagnostics(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT pg_relation_size('p07_search_bench'), pg_relation_size('p07_search_bench_fts')")
        table_bytes,index_bytes=cur.fetchone()
        cur.execute("""EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON)
          SELECT id FROM p07_search_bench
          WHERE search_vector @@ plainto_tsquery('simple', %s)
            AND locale=%s AND publication_state='Published'
            AND visibility='Public' AND is_current=true LIMIT 20""",QUERIES[0][::-1])
        plan=cur.fetchone()[0]
    return {"table_bytes":table_bytes,"gin_index_bytes":index_bytes,"explain_analyze":plan}

def os_diagnostics():
    stats=http("GET",f"/{INDEX}/_stats/store,docs,search,indexing")
    prim=stats["indices"][INDEX]["primaries"]
    total=stats["indices"][INDEX]["total"]
    nodes=http("GET","/_nodes/stats/os,process,jvm,fs,thread_pool")
    node_summary={}
    for nid,node in nodes.get("nodes",{}).items():
        node_summary[nid]={"cpu_percent":node.get("process",{}).get("cpu",{}).get("percent"),
          "heap_used_bytes":node.get("jvm",{}).get("mem",{}).get("heap_used_in_bytes"),
          "heap_max_bytes":node.get("jvm",{}).get("mem",{}).get("heap_max_in_bytes"),
          "search_thread_pool":node.get("thread_pool",{}).get("search",{})}
    return {"document_count":prim.get("docs",{}).get("count"),
      "store_bytes":prim.get("store",{}).get("size_in_bytes"),
      "search_query_total":total.get("search",{}).get("query_total"),
      "search_query_time_ms":total.get("search",{}).get("query_time_in_millis"),
      "index_total":total.get("indexing",{}).get("index_total"),"nodes":node_summary}

def main():
    docs=list(make_docs())
    conn=connect_pg()
    # The official postgres image does not accept max_connections as an initdb flag.
    # Persist it with ALTER SYSTEM, then restart the disposable service before tests.
    conn.autocommit=True
    with conn.cursor() as cur:
        cur.execute("ALTER SYSTEM SET max_connections = '600'")
    conn.close()
    restart_services()
    conn=connect_pg(reconnect=True)
    setup_pg(conn); setup_os()
    load_pg(conn,docs); load_os(docs)
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM p07_search_bench")
        pg_count=cur.fetchone()[0]
    os_count=http("GET",f"/{INDEX}/_count")["count"]
    assert pg_count==len(docs),f"PostgreSQL loaded {pg_count}, expected {len(docs)}"
    assert os_count==len(docs),f"OpenSearch loaded {os_count}, expected {len(docs)}"
    query_counts=[]
    for locale,term in QUERIES:
        pg_ids=pg_search(conn,locale,term); os_ids=os_search(locale,term)
        assert pg_ids and os_ids,f"No eligible hits for {locale}/{term}"
        query_counts.append({"locale":locale,"term":term,
                             "postgresql_hits":len(pg_ids),"opensearch_hits":len(os_ids)})
        with conn.cursor() as cur:
            cur.execute("""SELECT count(*) FROM p07_search_bench WHERE id=ANY(%s)
              AND NOT(locale=%s AND publication_state='Published'
              AND visibility='Public' AND is_current=true)""",(pg_ids,locale))
            assert cur.fetchone()[0]==0,"PostgreSQL ACL filter leak"
        bad=http("POST",f"/{INDEX}/_search",{"size":0,"query":{"bool":{
          "must":[{"ids":{"values":os_ids}}],"must_not":[{"bool":{"filter":[
          {"term":{"locale":locale}},{"term":{"publication_state":"Published"}},
          {"term":{"visibility":"Public"}},{"term":{"is_current":True}}]}}]}}})
        assert bad["hits"]["total"]["value"]==0,"OpenSearch ACL filter leak"

    stop,sampler,samples=resource_sampler()
    cold={"postgresql":[],"opensearch":[]}
    warm={"postgresql":[],"opensearch":[]}
    try:
        # Each cold repeat restarts both disposable service containers, clearing
        # process caches while retaining the already indexed synthetic corpus.
        for repeat in range(5):
            restart_services()
            try: conn.close()
            except Exception: pass
            stale_http=getattr(_os_http_local,"conn",None)
            if stale_http is not None:
                try: stale_http.close()
                except Exception: pass
                _os_http_local.conn=None
            conn=connect_pg(reconnect=True)
            prepare_os_connection(reconnect=True)
            for locale,term in QUERIES:
                t=time.perf_counter(); pg_search(conn,locale,term)
                cold["postgresql"].append((time.perf_counter()-t)*1000)
                prepare_os_connection()
                t=time.perf_counter(); os_search(locale,term)
                cold["opensearch"].append((time.perf_counter()-t)*1000)
            warm["postgresql"].extend(measure_batch(lambda l,t:pg_search(conn,l,t),100))
            warm["opensearch"].extend(measure_batch(os_search,100,prepare=prepare_os_connection))
        concurrency={
          "sustained_100": {
            "postgresql":run_concurrent("postgresql",100,10),
            "opensearch":run_concurrent("opensearch",100,10)},
          "burst_500": {
            "postgresql":run_concurrent("postgresql",500,1),
            "opensearch":run_concurrent("opensearch",500,1)}
        }
    finally:
        stop.set(); sampler.join(timeout=5)
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM p07_search_bench")
        assert cur.fetchone()[0]==len(docs),"PostgreSQL document count changed during test"
    assert http("GET",f"/{INDEX}/_count")["count"]==len(docs),"OpenSearch document count changed during test"
    pg_diag=pg_diagnostics(conn)
    os_diag=os_diagnostics()
    resource=resource_summary(samples)
    errors=sum(concurrency[profile][engine]["errors"]
               for profile in concurrency for engine in concurrency[profile])
    result={
      "run":"P07-SEARCH-ENGINE-BENCHMARK-007","status":"PASS" if errors==0 else "PARTIAL",
      "profile":{"documents":len(docs),"postgresql_indexed_documents":pg_count,
        "opensearch_indexed_documents":os_count,"synthetic_only":True,
        "locales":["en","ru","de"],"cold_repeats":5,"warm_repeats":5,
        "warm_requests_per_engine":500,"sustained_concurrency":100,
        "sustained_requests_per_engine":1000,"burst_concurrency":500,
        "burst_requests_per_engine":500},
      "correctness":{"acl_leakage":"0 observed for returned results",
        "all_locale_queries_nonempty":True,"query_hit_counts":query_counts,
        "document_counts_stable":True,"result_set_parity":"not asserted"},
      "latency":{"cold_service_restart_first_query":{
          "postgresql_fts":summarize(cold["postgresql"]),
          "opensearch":summarize(cold["opensearch"])},
        "warm_5_repeats":{
          "postgresql_fts":summarize(warm["postgresql"]),
          "opensearch":summarize(warm["opensearch"])}},
      "concurrency":concurrency,
      "connection_metrics":{
        engine:{**{k:v for k,v in _METRICS[engine].items()
                    if k not in ("connection_setup_ms","transport_tcp_connect_ms","client_ready_ms")},
          "transport_tcp_connect_latency":summarize(_METRICS[engine]["transport_tcp_connect_ms"]),
          "client_ready_latency":summarize(_METRICS[engine]["client_ready_ms"]),
          "connection_setup_latency":summarize(_METRICS[engine]["connection_setup_ms"])}
        for engine in ("postgresql","opensearch")},
      "latency_separation":{
        "query_latency_excludes_client_connection_setup":True,
        "connection_setup_latency_reported_separately":True,
        "transport_probe":"standalone TCP connect probe to each engine endpoint, same socket.create_connection implementation; probe socket is closed before the actual client connection",
        "client_readiness":"PostgreSQL psycopg.connect including PostgreSQL startup/authentication; OpenSearch persistent HTTPConnection plus successful GET / readiness response",
        "client_model":"one eager persistent connection per worker for each engine; sequential phases reuse one connection",
        "driver_protocol_differences":"remain explicit; TCP probe is the comparable network baseline, client readiness is protocol-specific and directional"
      },
      "diagnostics":{"postgresql":pg_diag,"opensearch":os_diag},
      "resource_observations":resource,
      "limitations":[
        "Cold repeats restart disposable engine containers; host page cache is not explicitly purged.",
        "The synthetic corpus is 100k search documents, not the full entities/relations/revisions/actors dataset.",
        "PostgreSQL simple text configuration is a baseline; Russian morphology and relevance are not evaluated.",
        "No production ACL adapter, HLA schema, write/revocation propagation or numeric SLO is tested.",
        "Results are environment-specific and do not select an engine.",
        "Driver/protocol implementations differ; connection lifecycle is aligned but not identical at transport level."
      ]}
    Path("artifacts").mkdir(exist_ok=True)
    Path("artifacts/p07-search-benchmark-result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
    conn.close()

if __name__=="__main__": main()
