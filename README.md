# recordshredding

**English** | [简体中文](README_CN.md)

## Why recordshredding

Analytics and high-frequency time-series workloads face a fundamental storage trade-off:

- **Columnar storage (e.g., Parquet) computes fast but inserts slowly**: contiguous column layout gives high vectorized scan speed, column pruning, and compression, but writes require batching, re-encoding, and rewriting files—making low-latency live appends impractical and leaving data unreadable until closed.
- **Row-oriented storage (e.g., logs / row stores) inserts fast but computes slowly**: sequential appends achieve low write latency, but aggregations, filters, and feature pipelines must read entire rows and shred them into columns in memory, causing poor cache locality and read amplification.

`recordshredding` eliminates this trade-off—**combining row-store real-time append latency with columnar zero-copy vectorized compute**.

### Core Principles

1. **Columnar Shredding on Write**
   Incoming records are shredded by fixed schema at write time into pre-allocated, 64-byte-aligned `mmap` or anonymous shared-memory columnar pages. Appends perform sequential memory copies and advance atomic row watermarks—no table locks, no rewriting historical data.
2. **Zero-Copy Columnar Reads (Apache Arrow)**
   Hot data sits in memory in Arrow-aligned contiguous column buffers, and cold archives stream columnar batches natively. Readers merge hot and cold tiers transparently over a single Arrow C Stream with zero deserialization or value-buffer copies on hot pages.
   - **Unified storage + compute and stream + batch with [ringstate](https://jitrs.github.io/ringstate-docs/)**: `recordshredding` handles low-latency hot/cold storage while [ringstate](https://jitrs.github.io/ringstate-docs/) runs live incremental and historical batch calculations directly on the columnar stream.
   - **Open Arrow ecosystem**: zero-copy interop with **PyArrow, Polars, DuckDB, and Pandas**.
3. **Single-Writer Multi-Reader (SWMR) & In-Process / Cross-Process Sharing**
   - **In-process**: one writer and multiple readers share the same columnar memory pages—no queue serialization or per-consumer copies, keeping latency and peak RAM low.
   - **Cross-process**: ingestion, live feature compute, and ad-hoc query processes map the same hot files via the OS page cache, eliminating socket/broker re-serialization while isolating process failure domains.
   - **Write-lock safety**: OS-level exclusive file locks (automatically released on exit or crash) and in-process mutexes enforce single-writer safety without ever blocking wait-free readers.

## Performance Benchmarks

- **Hardware**: AMD Ryzen 9 9950X3D (16C / 32T) / 128 GiB RAM / Samsung SSD 9100 PRO 2TB NVMe
- **OS & Runtime**: Linux 6.12 (`x86_64`) / Python 3.12.16
- **Dataset**: 50,000 rows × 50 series × 3 cols (raw Arrow `1.14 MiB`, Python peak RAM `2.29 MiB`)
- **Reproduce**: `pytest tests/test_perf_smoke.py -s`

### Storage, Zero-Copy Reads & Cold Export

| Scenario | Rows | Latency | Throughput | Notes |
| :--- | ---: | ---: | ---: | :--- |
| In-Memory Batch Append | 50,000 | 4.70 ms | 10.64 M rows/s | Anonymous shared memory |
| In-Memory Zero-Copy Full Read | 50,000 | 0.47 ms | 105.96 M rows/s | Arrow Table |
| In-Memory Series + Time Window | 101 | 0.02 ms | 5.70 M rows/s | 10% window pushdown |
| On-Disk Hot Batch Append | 50,000 | 4.89 ms | 10.23 M rows/s | No `fsync` |
| On-Disk Durable Checkpoint | 50,000 | 11.54 ms | 4.33 M rows/s | `checkpoint()` + `fsync` |
| On-Disk Zero-Copy Full Read | 50,000 | 0.92 ms | 54.55 M rows/s | Arrow Table |
| Hybrid Cold + Hot Full Read | 55,000 | 2.11 ms | 26.05 M rows/s | Same partition merged |
| Export Parquet (Zstd) | 55,000 | 11.36 ms | 4.84 M rows/s | `36.4 KiB` (**35.4×** vs raw Arrow) |
| Export Vortex (Zstd) | 55,000 | 17.19 ms | 3.20 M rows/s | `114.7 KiB` (**11.2×** vs raw Arrow) |
| Export Feather | 55,000 | 3.02 ms | 18.22 M rows/s | `1.30 MiB` |

### Unified Storage + Compute (5 Window & Cross-Section Features: `ma5 / ma20 / sd20 / z20 / cs_z`)

| Mode & Engine | Rows | Latency | Throughput | Speedup |
| :--- | ---: | ---: | ---: | :--- |
| **Batch 50,000 rows (In-Memory)** · [ringstate](https://jitrs.github.io/ringstate-docs/) Batch | 50,000 | **10.55 ms** | **4.74 M rows/s** | **2.6× DuckDB / 1.5× Polars** |
| **Batch 50,000 rows (In-Memory)** · Polars Window | 50,000 | 15.87 ms | 3.15 M rows/s | — |
| **Batch 50,000 rows (In-Memory)** · DuckDB Window | 50,000 | 27.85 ms | 1.80 M rows/s | — |
| **Streaming 200 ticks × 50 series** · [ringstate](https://jitrs.github.io/ringstate-docs/) `step` | 10,000 | **14.93 ms** | **669.8 K rows/s** | **44.8× DuckDB / 27.0× Polars** |
| **Streaming 200 ticks × 50 series** · [ringstate](https://jitrs.github.io/ringstate-docs/) Batch | 10,000 | 125.82 ms | 79.5 K rows/s | 5.3× DuckDB / 3.2× Polars |
| **Streaming 200 ticks × 50 series** · Polars Window | 10,000 | 403.24 ms | 24.8 K rows/s | — |
| **Streaming 200 ticks × 50 series** · DuckDB Window | 10,000 | 669.58 ms | 14.9 K rows/s | — |

## Four Storage & Tiering Modes

| Mode | Entry Point | Hot Disk Flush | Cold Archive (Parquet / Vortex / Feather) | Best For |
| :--- | :--- | :---: | :---: | :--- |
| **1. Pure In-Memory** | `in_memory()` | No (zero disk I/O) | No | Live feature compute, in-process caches, ephemeral streaming analytics |
| **2. Memory + Disk Flush** | `open()` / `write()` | Yes (`mmap`) | No | Low-latency hot stores requiring crash recovery and cross-process sharing |
| **3. In-Memory + Cold Export** | `in_memory()` + `export()` | No (zero hot disk I/O) | Yes (on demand) | Zero disk overhead intraday, direct cold archive export at end-of-day |
| **4. Memory + Disk + Cold Tiering** | `open()` + `promote()` / `compact()` | Yes (active partitions) | Yes (historical partitions) | Full production lifecycle: crash-safe hot ingest, compressed cold storage, unified queries |

## Installation & 30-Second Quick Start

Requires Python `>= 3.11` and `pyarrow >= 21.0`.

```bash
pip install recordshredding
```

25 lines showing **live append → immediate zero-copy multi-indicator [ringstate](https://jitrs.github.io/ringstate-docs/) compute before sealing → one-line cold Parquet promotion**:

```python
import recordshredding as rshd
import ringstate as rs
from recordshredding import ColumnDef, ColumnTypeFixedStr, ColumnTypeFloat64, ColumnTypeInt64, SchemaDef

schema = SchemaDef(
    columns=[
        ColumnDef("ts_ns", ColumnTypeInt64(), False),
        ColumnDef("symbol", ColumnTypeFixedStr(16), False),
        ColumnDef("price", ColumnTypeFloat64(), False),
    ],
    key_column="ts_ns",
)
engine = rs.BatchEngine.compile("""
schema { ts_ns: Int64, symbol: String, price: Float64 }
key entity = "symbol"
key time = "ts_ns"
export ma5 = rolling_mean($price, 5).over("symbol")
export vol5 = rolling_std($price, 5).over("symbol")
export z5 = ($price - ma5) / (vol5 + 1e-9)
export ewm3 = ewm_mean($price, span=3).over("symbol")
""")

with rshd.open("./data/ticks", schema=schema) as store:
    # 1. Shred on write: live rows are immediately readable zero-copy for 4 live indicators
    for i, px in enumerate((100.0, 101.2, 100.8, 102.5, 103.1, 104.0), start=1):
        store.append({"ts_ns": [i * 1000], "symbol": ["S1"], "price": [px]}, series="S1")
        out = engine.eval(store.read(series="S1"))
        latest = {k: round(out[k][-1].as_py(), 3) for k in ("ma5", "vol5", "z5", "ewm3") if out[k][-1].as_py() is not None}
        print(f"tick={i} | live rows={out.num_rows} | {latest}")

    # 2. Seal and atomically promote to Zstd Parquet (same query API merges hot + cold)
    store.seal()
    store.promote(delete_source=True)
```

## Four-Stage Durability Control

| Stage | Method | Behavior |
| :---: | :--- | :--- |
| **Stage 1** | `append()` | Writes columnar memory pages and advances atomic watermarks; immediately visible (microsecond latency) |
| **Stage 2** | `flush()` | Schedules asynchronous OS dirty-page writeback; returns immediately without blocking |
| **Stage 3** | `checkpoint()` | Commits a crash-consistent durability barrier; safe to ACK upstream messages |
| **Stage 4** | `seal()` | Flushes, truncates, and freezes an immutable segment ready for `promote()` / `compact()` |

## Production Examples

All scripts below are standalone, runnable long-lived service examples (open `Store` handles once at startup and reuse across the lifecycle):

| Example | Scenario |
| :--- | :--- |
| [01_intraday_memory_cache.py](examples/01_intraday_memory_cache.py) | Intraday pure in-memory cache (zero hot disk I/O) + end-of-day export to Parquet / Vortex / Feather |
| [02_market_data_service.py](examples/02_market_data_service.py) | Long-lived market data service + 4-stage durability + zero-downtime day rollover |
| [03_ringstate_unified_engine.py](examples/03_ringstate_unified_engine.py) | [ringstate](https://jitrs.github.io/ringstate-docs/) unified storage/compute & stream/batch (`StreamEngine` live + `BatchEngine` replay) |
| [04_arrow_ecosystem_reader.py](examples/04_arrow_ecosystem_reader.py) | Long-lived analytics reader with zero-copy [ringstate](https://jitrs.github.io/ringstate-docs/) Batch / Polars / DuckDB / PyArrow / Pandas |
| [05_dual_table_service.py](examples/05_dual_table_service.py) | **Dual-table separation**: raw + feature stores open together with live PyArrow `join` |
| [06_wide_table_service.py](examples/06_wide_table_service.py) | **Combined wide table**: per-tick [ringstate](https://jitrs.github.io/ringstate-docs/) compute merged into one wide store with column projection |
| [07_live_multitimeframe_e2e.py](examples/07_live_multitimeframe_e2e.py) | **Multi-symbol E2E**: single-tick [ringstate](https://jitrs.github.io/ringstate-docs/) `LiveEngine.put` → 1s aligned `commit_at`/`flush` → native `15s`/`1m`/`5m`/`15m`/`1h` resample tables persisted to disk |

## FAQ

- **Why are writes synchronous instead of `async`?**
  Stage 1 `append()` is a microsecond-level `mmap` memory write; coroutine scheduling overhead would dwarf the write itself. Stage 2 `flush()` is already non-blocking asynchronous writeback. In `asyncio` services, call `append()`/`flush()` directly and offload low-frequency `checkpoint()`/`seal()`/`promote()`/`export()` calls with `asyncio.to_thread(...)`.
- **Should I call `open()` / `close()` inside a loop?**
  No. Open `Store` once at service startup, reuse it for all appends/queries, and call `close()` on shutdown.
- **Why must hot segment files use the `.rshd` extension?**
  Single hot segment paths strictly require lowercase `.rshd` (custom extensions are rejected) to stay unambiguous from partitioned dataset directories and cold archive files.

## License & Third-Party Notices

Third-party open-source license notices for the distributed native binaries are listed in [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES).
