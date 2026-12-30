# recordshredding

**English** | [简体中文](https://github.com/jitrs/recordshredding-docs/blob/main/README_CN.md)

## Why recordshredding

Analytics and high-frequency time-series workloads face a fundamental storage trade-off:

- **Columnar storage (e.g., Parquet) computes fast but inserts slowly**: contiguous column layout gives high vectorized scan speed, column pruning, and compression, but writes require batching, re-encoding, and rewriting files—making low-latency live appends impractical and leaving data unreadable until closed.
- **Row-oriented storage (e.g., logs / row stores) inserts fast but computes slowly**: sequential appends achieve low write latency, but aggregations, filters, and feature pipelines must read entire rows and shred them into columns in memory, causing poor cache locality and read amplification.

`recordshredding` is a columnar **embedded database / storage engine** built to eliminate this trade-off—**combining row-store real-time append latency with columnar zero-copy vectorized compute**.

## Cross-Platform Four-Tier Storage (Memory + SSD + HDD + NAS)

Natively spans four storage tiers across Linux and Windows, with unified lazy zero-copy Arrow C Stream reads (`batches()` / `read()`), partition-level shadowing (nearest tier wins, zero duplicate reads), column projection, and Parquet RowGroup `min`/`max` pruning:

| Tier | Medium | Format & Layout | Access Mode | Parameter |
| :--- | :--- | :--- | :--- | :--- |
| **L0 Hot (Live)** | RAM (In-Memory) | Anonymous shared memory (`.rshd` layout) | Read / Write (zero disk I/O) | `rshd.in_memory()` |
| **L1 Hot (Disk)** | SSD / NVMe | `<active_root>/<partition>/<seg>.rshd` | Read / Write (`mmap`, 4-stage durability) | `rshd.open(path)` |
| **L2 Cold** | HDD | `<cold_root>/<partition>/*.parquet` (+ `.committed`) | Read / Write (`promote()` / `compact()`) | `cold_root=...` |
| **L3 Archive** | NAS / Archive Drive | `<tier_root>/<partition>/<series>[-<digits>].parquet` | Strictly Read-Only (zero writes, no `.committed` required) | `read_only_tiers=[...]` |

## Performance Benchmarks

| Scenario | Rows | Latency | Throughput | Notes |
| :--- | ---: | ---: | ---: | :--- |
| In-Memory Batch Append | 50,000 | 4.70 ms | 10.64 M rows/s | Live append (anonymous shared memory) |
| In-Memory Streaming Append (200 × 100 rows) | 20,000 | 2.47 ms | 8.09 M rows/s | High-frequency small-batch append |
| On-Disk Hot Batch Append | 50,000 | 4.89 ms | 10.23 M rows/s | Live append (`mmap`, no `fsync`) |
| In-Memory Zero-Copy Full Read | 50,000 | 0.47 ms | 105.96 M rows/s | Zero-copy Arrow Table |
| On-Disk Zero-Copy Full Read | 50,000 | 0.92 ms | 54.55 M rows/s | Zero-copy Arrow Table |
| In-Memory Series + Time Window | 101 | 0.02 ms | 5.70 M rows/s | 10% window pushdown |
| [ringstate](https://jitrs.github.io/ringstate-docs/) Batch Compute (5 features, In-Memory) | 50,000 | 10.55 ms | 4.74 M rows/s | `ma5/ma20/sd20/z20/cs_z` |
| [ringstate](https://jitrs.github.io/ringstate-docs/) Batch Compute (5 features, On-Disk) | 50,000 | 8.55 ms | 5.85 M rows/s | `ma5/ma20/sd20/z20/cs_z` |
| [ringstate](https://jitrs.github.io/ringstate-docs/) Streaming `step` (200 ticks) | 10,000 | 14.93 ms | 669.8 K rows/s | Incremental 5 features/tick |

- **Hardware**: AMD Ryzen 9 9950X3D (16C / 32T) / 128 GiB RAM / Samsung SSD 9100 PRO 2TB NVMe
- **OS & Runtime**: Linux 6.12 (`x86_64`) / Python 3.12.16
- **Dataset**: 50,000 rows × 50 series × 3 cols (raw Arrow `1.14 MiB`, Python peak RAM `2.29 MiB`)
- **Reproduce**: `pytest tests/test_perf_smoke.py -s` ([source](https://github.com/jitrs/recordshredding-docs/blob/main/tests/test_perf_smoke.py))

## Installation & 30-Second Quick Start

Requires Python `>= 3.11` and `pyarrow >= 21.0`.

```bash
pip install recordshredding ringstate
```

30 lines showing **live append → immediate zero-copy multi-indicator [ringstate](https://jitrs.github.io/ringstate-docs/) compute before sealing → one-line cold Parquet promotion**:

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

## Core Principles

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

## Four Storage & Tiering Modes

| Mode | Entry Point | Hot Disk Flush | Cold Archive (Parquet / Vortex / Feather) | Best For |
| :--- | :--- | :---: | :---: | :--- |
| **1. Pure In-Memory** | `in_memory()` | No (zero disk I/O) | No | Live feature compute, in-process caches, ephemeral streaming analytics |
| **2. Memory + Disk Flush** | `open()` / `write()` | Yes (`mmap`) | No | Low-latency hot stores requiring crash recovery and cross-process sharing |
| **3. In-Memory + Cold Export** | `in_memory()` + `export()` | No (zero hot disk I/O) | Yes (on demand) | Zero disk overhead intraday, direct cold archive export at end-of-day |
| **4. Memory + Disk + Cold Tiering** | `open()` + `promote()` / `compact()` | Yes (active partitions) | Yes (historical partitions) | Full production lifecycle: crash-safe hot ingest, compressed cold storage, unified queries |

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
| [01_intraday_memory_cache.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/01_intraday_memory_cache.py) | Intraday pure in-memory cache (zero hot disk I/O) + end-of-day export to Parquet / Vortex / Feather |
| [02_market_data_service.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/02_market_data_service.py) | Long-lived market data service + 4-stage durability + zero-downtime day rollover |
| [03_ringstate_unified_engine.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/03_ringstate_unified_engine.py) | [ringstate](https://jitrs.github.io/ringstate-docs/) unified storage/compute & stream/batch (`StreamEngine` live + `BatchEngine` replay) |
| [04_arrow_ecosystem_reader.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/04_arrow_ecosystem_reader.py) | Long-lived analytics reader with zero-copy [ringstate](https://jitrs.github.io/ringstate-docs/) Batch / Polars / DuckDB / PyArrow / Pandas |
| [05_dual_table_service.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/05_dual_table_service.py) | **Dual-table separation**: raw + feature stores open together with live PyArrow `join` |
| [06_wide_table_service.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/06_wide_table_service.py) | **Combined wide table**: per-tick [ringstate](https://jitrs.github.io/ringstate-docs/) compute merged into one wide store with column projection |
| [07_multithread_in_memory_swmr.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/07_multithread_in_memory_swmr.py) | **In-process multi-thread SWMR (zero disk I/O)**: 1 writer thread computes live [ringstate](https://jitrs.github.io/ringstate-docs/) indicators into `in_memory()` while 3 reader threads query concurrently |
| [08_live_multitimeframe_e2e.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/08_live_multitimeframe_e2e.py) | **Multi-thread + multi-timeframe + disk E2E**: 1 writer thread ([ringstate](https://jitrs.github.io/ringstate-docs/) `LiveEngine.put` → 1s `commit_at`/`flush` → 8 disk tables for `15s`/`1m`/`5m`/`15m`/`1h`) + 3 concurrent reader threads |
| [09_multiprocess_swmr_and_write_lock.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/09_multiprocess_swmr_and_write_lock.py) | **Multi-process SWMR + write-lock exclusion**: 1 writer + 2 concurrent readers on the same dataset while a contending 2nd writer is immediately rejected by `.writer.lock`, with clean takeover after exit |
| [10_tiered_lifecycle_memory_ssd_hdd_nas.py](https://github.com/jitrs/recordshredding-docs/blob/main/examples/10_tiered_lifecycle_memory_ssd_hdd_nas.py) | **Cross-platform 4-tier lifecycle (Memory + SSD + HDD + NAS)**: SSD hot flush + cross-drive `promote` to HDD + external read-only NAS archive migration + live `in_memory()` ingest + single unified streaming read across all 4 tiers |

## FAQ

- **Why are writes synchronous instead of `async`?**
  Stage 1 `append()` is a microsecond-level `mmap` memory write; coroutine scheduling overhead would dwarf the write itself. Stage 2 `flush()` is already non-blocking asynchronous writeback. In `asyncio` services, call `append()`/`flush()` directly and offload low-frequency `checkpoint()`/`seal()`/`promote()`/`export()` calls with `asyncio.to_thread(...)`.
- **Should I call `open()` / `close()` inside a loop?**
  No. Open `Store` once at service startup, reuse it for all appends/queries, and call `close()` on shutdown.
- **Why must hot segment files use the `.rshd` extension?**
  Single hot segment paths strictly require lowercase `.rshd` (custom extensions are rejected) to stay unambiguous from partitioned dataset directories and cold archive files.

## License & Third-Party Notices

Licensed under the [Apache License 2.0](https://github.com/jitrs/recordshredding-docs/blob/main/LICENSE).

Third-party open-source license notices for the distributed native binaries are listed in [THIRD_PARTY_NOTICES](https://github.com/jitrs/recordshredding-docs/blob/main/THIRD_PARTY_NOTICES).
