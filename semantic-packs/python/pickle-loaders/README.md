# Python pickle-loader packs

These packs declare and summarise the loaders that reconstruct Python objects
with pickle from the file they are given, for BrokkAi/bifrost-packs#446:

- `bifrost.security.python.process-input-to-joblib-load`
- `bifrost.security.python.process-input-to-pandas-read-pickle`
- `bifrost.security.python.process-input-to-numpy-load-pickle` (CVE-2019-6446)

| Pack | Activates on | Signature | Checked at |
| --- | --- | --- | --- |
| `bifrost.python-numpy-1-10-0-declarations`, `-summaries` | `pkg:pypi/numpy` `>=1.10.0, <1.16.3` | `numpy.load(file, mmap_mode=, allow_pickle=, fix_imports=, encoding=)`, `allow_pickle` defaults to `True` | 30 tags, v1.10.0 to v1.16.2 |
| `bifrost.python-numpy-1-16-3-declarations`, `-summaries` | `pkg:pypi/numpy` `>=1.16.3, <1.23.5` | the same, `allow_pickle` defaults to `False` | 43 tags, v1.16.3 to v1.23.4 |
| `bifrost.python-numpy-1-23-5-declarations`, `-summaries` | `pkg:pypi/numpy` `>=1.23.5, <2.6.0` | adds `*, max_header_size=` | 48 tags, v1.23.5 to v2.5.5 |
| `bifrost.python-pandas-1-0-0-declarations`, `-summaries` | `pkg:pypi/pandas` `>=1.0.0, <1.2.0` | `pandas.read_pickle(filepath_or_buffer, compression=)` | 12 tags, v1.0.0 to v1.1.5 |
| `bifrost.python-pandas-1-2-0-declarations`, `-summaries` | `pkg:pypi/pandas` `>=1.2.0, <3.2.0` | adds `storage_options=` | 48 tags, v1.2.0 to v3.1.2 |
| `bifrost.python-joblib-0-7-0-declarations`, `-summaries` | `pkg:pypi/joblib` `>=0.7.0, <1.5.0` | `joblib.load(filename, mmap_mode=)` | 42 tags, 0.7.0 to 1.4.2 |
| `bifrost.python-joblib-1-5-0-declarations`, `-summaries` | `pkg:pypi/joblib` `>=1.5.0, <1.7.0` | adds `ensure_native_byte_order=` | 5 tags, 1.5.0 to 1.6.0 |

`research/python-pickle-loaders/genpacks.py` writes all fourteen packs; run it
with `--check` to confirm they are current, and with `--verify-source <dir>`
(a directory holding numpy, pandas and joblib clones) to parse the loader at
every release tag of each range. That check compares each tag's formals with
the declared signature and, for numpy, the `allow_pickle` default.

Each range has one declarations pack and one summaries pack, both with one
shard, because the pinned pack producer refuses an authored model whose shards
activate on different ranges. Record ids carry the range
(`member.python.numpy-1-10-0.numpy.load`); the numpy rule keeps only the
1.10.0 record for its omitted-`allow_pickle` sink.

The summary of each loader is complete: one escape of the file argument and no
transfers. The pandas summaries also declare a possible `bifrost.network_io`
effect, because `read_pickle` fetches URL arguments (through `urlopen` in its
common I/O layer, and fsspec from 1.2.0). Without it, an effect-boundary policy
could pass a call that reaches the network. The loaded object comes from the file's bytes, not from the path
value, so no transfer to the return is claimed. Without the summary the taint
run stays incomplete at the sink call; with it the fixtures end
`proven_by_summary`.

Releases before the first range are not claimed: numpy before 1.10.0 had no
`allow_pickle`, pandas before 1.0.0 named the argument `path`, and joblib
before 0.7.0 had no `numpy_pickle.load`. Each pack has its own job in
`native-generation.json`, and `packs/v0.25.0` delivers all fourteen.
