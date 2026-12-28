# recordshredding

[English](README.md) | **简体中文**

## 为什么做 recordshredding

在数据分析与高频时序场景中，存储格式一直存在一对核心矛盾：

- **列式存储（如 Parquet）计算快、插入慢**：同一列数据连续存放，向量化扫描、列裁剪和压缩效率极高；但写入时必须整块攒批、重编码、重写文件，无法做到低延迟实时追加，且写完前通常不可读。
- **行式存储（如传统日志/行存数据库）插入快、计算慢**：每条记录顺序追加，写入延迟极低；但做聚合、筛选或特征计算时，必须把整行读入内存再拆列，缓存命中率低、I/O 放大严重。

`recordshredding` 正是为了打破这一取舍——**同时兼顾行式的实时低延迟追加，与列式的零拷贝向量化计算**。

### 核心原理

1. **写入即拆列（Columnar Shredding）**
   写入时直接按固定 Schema 拆列，顺序写入 64 字节对齐的 `mmap` 或匿名共享内存列式页；只需顺序拷贝并推进原子行水位，无需锁表或重写历史数据。
2. **读取即列式、零拷贝直算（Zero-Copy Arrow）**
   热数据在内存中即 Arrow 对齐的连续列缓冲，读端通过同一条 Arrow C Stream 透明合并热冷两层，热页零反序列化、零拷贝。
   - **搭配 [ringstate](https://jitrs.github.io/ringstate-docs/)，实现「存算一体 + 流批一体」**：`recordshredding` 负责热冷统一存储，[ringstate](https://jitrs.github.io/ringstate-docs/) 直接在列式流上完成实时增量与历史批量计算。
   - **开放对接 Arrow 生态**：同时零拷贝直连 **PyArrow、Polars、DuckDB、Pandas** 等引擎。
3. **单写多读（SWMR）与进程内/跨进程共享**
   - **进程内**：单写多读共享同一块列式内存，免队列序列化与多份副本，低延迟、低内存占用。
   - **跨进程**：写进程、计算进程与查询进程直接映射同一份热数据，借由 OS 页缓存共享物理内存，免二次转发且天然隔离进程故障域。
   - **写锁保障**：写入端通过操作系统独占文件锁（进程退出或崩溃自动释放）与进程内互斥锁确保单写者安全，避免双写冲突；读端全程无锁，按原子水位并发读取，读写互不阻塞。

## 性能实测

- **硬件**：AMD Ryzen 9 9950X3D (16C / 32T) / 128 GiB RAM / Samsung SSD 9100 PRO 2TB NVMe
- **系统**：Linux 6.12 (`x86_64`) / Python 3.12.16
- **数据集**：50,000 行 × 50 标的 × 3 列（原始 Arrow `1.14 MiB`，Python 峰值内存 `2.29 MiB`）
- **复现命令**：`pytest tests/test_perf_smoke.py -s`

### 存储、读取与冷归档吞吐

| 场景 | 行数 | 耗时 | 吞吐 | 说明 |
| :--- | ---: | ---: | ---: | :--- |
| 纯内存批量写入 | 50,000 | 4.70 ms | 10.64 M rows/s | 匿名共享内存 |
| 纯内存零拷贝全量读取 | 50,000 | 0.47 ms | 105.96 M rows/s | Arrow Table |
| 纯内存单标的 + 时间窗裁剪 | 101 | 0.02 ms | 5.70 M rows/s | 10% 窗口下推 |
| 磁盘热段批量写入 | 50,000 | 4.89 ms | 10.23 M rows/s | 无 `fsync` |
| 磁盘热段持久化检查点 | 50,000 | 11.54 ms | 4.33 M rows/s | `checkpoint()` + `fsync` |
| 磁盘热段零拷贝全量读取 | 50,000 | 0.92 ms | 54.55 M rows/s | Arrow Table |
| 冷热混合全量读取 | 55,000 | 2.11 ms | 26.05 M rows/s | 同分区冷 + 热合并 |
| 导出 Parquet (Zstd) | 55,000 | 11.36 ms | 4.84 M rows/s | `36.4 KiB`（相对原始 Arrow **35.4×** 压缩） |
| 导出 Vortex (Zstd) | 55,000 | 17.19 ms | 3.20 M rows/s | `114.7 KiB`（相对原始 Arrow **11.2×** 压缩） |
| 导出 Feather | 55,000 | 3.02 ms | 18.22 M rows/s | `1.30 MiB` |

### 存算一体特征计算对比（5 项窗口 + 截面指标：`ma5 / ma20 / sd20 / z20 / cs_z`）

| 模式与引擎 | 行数 | 耗时 | 吞吐 | 相对加速 |
| :--- | ---: | ---: | ---: | :--- |
| **批量 50,000 行（纯内存）** · [ringstate](https://jitrs.github.io/ringstate-docs/) Batch | 50,000 | **10.55 ms** | **4.74 M rows/s** | **2.6× DuckDB / 1.5× Polars** |
| **批量 50,000 行（纯内存）** · Polars Window | 50,000 | 15.87 ms | 3.15 M rows/s | — |
| **批量 50,000 行（纯内存）** · DuckDB Window | 50,000 | 27.85 ms | 1.80 M rows/s | — |
| **流式 200 ticks × 50 标的** · [ringstate](https://jitrs.github.io/ringstate-docs/) `step` | 10,000 | **14.93 ms** | **669.8 K rows/s** | **44.8× DuckDB / 27.0× Polars** |
| **流式 200 ticks × 50 标的** · [ringstate](https://jitrs.github.io/ringstate-docs/) Batch | 10,000 | 125.82 ms | 79.5 K rows/s | 5.3× DuckDB / 3.2× Polars |
| **流式 200 ticks × 50 标的** · Polars Window | 10,000 | 403.24 ms | 24.8 K rows/s | — |
| **流式 200 ticks × 50 标的** · DuckDB Window | 10,000 | 669.58 ms | 14.9 K rows/s | — |

## 四种存储与分层模式

| 模式 | 对应入口 | 磁盘刷盘 | 冷归档 (Parquet / Vortex / Feather) | 适用场景 |
| :--- | :--- | :---: | :---: | :--- |
| **1. 纯内存模式** | `in_memory()` | 无（零磁盘 I/O） | 无 | 实时特征计算、进程内高速缓存、临时流式分析 |
| **2. 内存 + 刷盘** | `open()` / `write()` | 有（`mmap` 映射） | 无 | 需崩溃恢复与跨进程实时共享读写的低延迟热库 |
| **3. 纯内存 + 冷数据导出** | `in_memory()` + `export()` | 无（零热盘 I/O） | 有（按需导出） | 运行期纯内存零盘噪，阶段结束或换日直接落冷文件 |
| **4. 内存 + 刷盘 + 冷数据** | `open()` + `promote()` / `compact()` | 有（活跃分区） | 有（历史分区） | 生产级全生命周期存储：热区高吞吐可恢复、冷区高压缩、查询热冷合一 |

## 安装与 30 秒上手

环境要求：Python `>= 3.11`，`pyarrow >= 21.0`。

```bash
pip install recordshredding
```

25 行体验 **实时写入 → 未封口热数据零拷贝直算多指标 [ringstate](https://jitrs.github.io/ringstate-docs/) 公式 → 一键转冷归档**：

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
    # 1. 实时写入即拆列：无需等封口，每写一笔立刻零拷贝直算 4 项实时指标
    for i, px in enumerate((100.0, 101.2, 100.8, 102.5, 103.1, 104.0), start=1):
        store.append({"ts_ns": [i * 1000], "symbol": ["S1"], "price": [px]}, series="S1")
        out = engine.eval(store.read(series="S1"))
        latest = {k: round(out[k][-1].as_py(), 3) for k in ("ma5", "vol5", "z5", "ewm3") if out[k][-1].as_py() is not None}
        print(f"tick={i} | live rows={out.num_rows} | {latest}")

    # 2. 封口并一键转冷 Parquet（查询接口不变，自动热冷合一）
    store.seal()
    store.promote(delete_source=True)
```

## 四阶段持久化控制

| 阶段 | 方法 | 行为说明 |
| :---: | :--- | :--- |
| **Stage 1** | `append()` | 写入列式内存页并推进原子水位，读端立即可见（微秒级） |
| **Stage 2** | `flush()` | 触发 OS 异步回写脏页，非阻塞立刻返回 |
| **Stage 3** | `checkpoint()` | 提交崩溃一致的落盘屏障，适合安全 ACK 上游消息 |
| **Stage 4** | `seal()` | 同步刷盘并封口为不可变段，随后可 `promote()` 转冷或 `compact()` 合并 |

## 生产级完整示例

以下均为可直接运行的常驻服务示例（启动时建立长生命周期 `Store` 句柄并持续复用，避免高频反复打开/关闭）：

| 示例 | 涵盖场景 |
| :--- | :--- |
| [01_intraday_memory_cache.py](examples/01_intraday_memory_cache.py) | 盘中纯内存实时缓存（零热盘 I/O）+ 收盘统一导出 Parquet / Vortex / Feather |
| [02_market_data_service.py](examples/02_market_data_service.py) | 常驻行情服务 + 四阶段持久化（`flush`/`checkpoint`/`seal`）+ 换日归档昨日不中断今日热写 |
| [03_ringstate_unified_engine.py](examples/03_ringstate_unified_engine.py) | [ringstate](https://jitrs.github.io/ringstate-docs/) 存算一体 + 流批一体（在线 `StreamEngine` 写内存特征库 + 盘后 `BatchEngine` 同源回放） |
| [04_arrow_ecosystem_reader.py](examples/04_arrow_ecosystem_reader.py) | 常驻分析读服务零拷贝对接 [ringstate](https://jitrs.github.io/ringstate-docs/) Batch / Polars / DuckDB / PyArrow / Pandas |
| [05_dual_table_service.py](examples/05_dual_table_service.py) | **双表分离**：常驻持有原始表与特征表 + PyArrow 实时 `join` 关联读取 |
| [06_wide_table_service.py](examples/06_wide_table_service.py) | **双表合一**：逐 tick 经 [ringstate](https://jitrs.github.io/ringstate-docs/) 计算后合成单宽表写入 + 按列裁剪读取 |
| [07_live_multitimeframe_e2e.py](examples/07_live_multitimeframe_e2e.py) | **多标的 E2E**：单条 tick → [ringstate](https://jitrs.github.io/ringstate-docs/) `LiveEngine.put` 实时指标 → 每秒对齐 `commit_at`/`flush` → `15s`/`1m`/`5m`/`15m`/`1h` 多周期实表与指标存盘 |

## 常见问题

- **为什么写入不是 `async`？**
  Stage 1 `append()` 是微秒级 `mmap` 内存写，套 `async` 调度开销反而远高于写入本身；Stage 2 `flush()` 已是非阻塞异步回写；在 `asyncio` 服务中，高频 `append()`/`flush()` 直接同步调用，低频 `checkpoint()`/`seal()`/`promote()`/`export()` 用 `asyncio.to_thread(...)` 丢给后台线程即可。
- **可以在循环里反复 `open()` / `close()` 吗？**
  不建议。生产服务应在启动时 `open()` / `in_memory()` 一次并长期复用 `Store` 句柄，退出时统一 `close()`。
- **为什么热文件固定要求 `.rshd` 后缀？**
  单文件热数据强制使用小写 `.rshd` 后缀（拒绝自定义后缀），以与多分区数据集目录及冷归档文件严格区分。

## 许可与第三方声明

本包分发的二进制组件所包含的第三方开源许可声明详见 [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)。
