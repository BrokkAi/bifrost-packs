# Go standard library pack applicability

These floors cover released Go 1 versions, not prereleases or a complete standard
library. The declaration packs certify only their listed declarations. The model
provenance remains the authoring revision; it is not the applicability floor.
The [Go 1 compatibility promise](https://go.dev/doc/go1compat) supports the
published declarations subject to its documented exceptions. The source links
below are immutable release tags. See the model files for the exact fact list.

- **bytes-declarations, 1.0:** `TrimSpace` is in [bytes.go](https://github.com/golang/go/blob/go1/src/pkg/bytes/bytes.go).
- **database-sql-declarations, 1.0:** DB, Tx, Stmt, Result and their modeled Exec signatures are in [sql.go](https://github.com/golang/go/blob/go1/src/pkg/database/sql/sql.go).
- **path-filepath, 1.0:** Join is in [path.go](https://github.com/golang/go/blob/go1/src/pkg/path/filepath/path.go).
- **compress-gzip and declarations, 1.4:** [gunzip.go](https://github.com/golang/go/blob/go1.4/src/compress/gzip/gunzip.go) contains NewReader, Close and Multistream. NewReader retains its input reader in the returned reader; Close and Multistream operate on the reader. Compare [1.26](https://github.com/golang/go/blob/go1.26.0/src/compress/gzip/gunzip.go).
- **crypto-x509 and declarations, 1.1:** [pem_decrypt.go](https://github.com/golang/go/blob/go1.1/src/pkg/crypto/x509/pem_decrypt.go) shows IsEncryptedPEMBlock reading the block's headers, requiring a non-nil argument, as in [1.26](https://github.com/golang/go/blob/go1.26.0/src/crypto/x509/pem_decrypt.go).
- **crypto-tls-declarations, 1.15:** [common.go](https://github.com/golang/go/blob/go1.15/src/crypto/tls/common.go) has every field of `Config` and `ConnectionState` in the base shard; `VerifyConnection` sets the floor. Later fields are in the shards listed below.
- **encoding-gob and declarations, 1.0:** [decoder.go](https://github.com/golang/go/blob/go1/src/pkg/encoding/gob/decoder.go), [encoder.go](https://github.com/golang/go/blob/go1/src/pkg/encoding/gob/encoder.go), and [type.go](https://github.com/golang/go/blob/go1/src/pkg/encoding/gob/type.go) show the decoder and encoder retain their reader and writer, Encode and EncodeValue pass values to the encoder, and Register and RegisterName register types. Compare [1.26 decoder](https://github.com/golang/go/blob/go1.26.0/src/encoding/gob/decoder.go) and [encoder](https://github.com/golang/go/blob/go1.26.0/src/encoding/gob/encoder.go).
- **encoding-pem and declarations, 1.0:** Decode returns a block on successful decoding and nil when no block is found; its result contract identifies non-null as success, not an unconditional non-null result. See [1.0](https://github.com/golang/go/blob/go1/src/pkg/encoding/pem/pem.go) and [1.26](https://github.com/golang/go/blob/go1.26.0/src/encoding/pem/pem.go).
- **errors and declarations, 1.13:** [wrap.go](https://github.com/golang/go/blob/go1.13/src/errors/wrap.go) implements Is and As; Is returning false does not establish a nil error. The As true-edge write models the documented contract; custom As enforcement has the same gap from 1.13 to [1.26](https://github.com/golang/go/blob/go1.26.0/src/errors/wrap.go). [1.20](https://github.com/golang/go/blob/go1.20/src/errors/wrap.go) adds tree traversal, but these facts do not encode traversal order.
- **io and declarations, 1.16:** [io.go](https://github.com/golang/go/blob/go1.16/src/io/io.go) reads data from the input in ReadAll and stores the input reader in LimitReader; ReadSeekCloser and ReadAll set the floor. Compare [1.26](https://github.com/golang/go/blob/go1.26.0/src/io/io.go).
- **log and declarations, 1.0:** Logger and package Fatal, Fatalf and Fatalln exit; Panic, Panicf and Panicln panic, so none has normal continuation. See [1.0](https://github.com/golang/go/blob/go1/src/pkg/log/log.go) and [1.26](https://github.com/golang/go/blob/go1.26.0/src/log/log.go).
- **net and declarations, 1.0:** [dial.go](https://github.com/golang/go/blob/go1/src/pkg/net/dial.go) and [net.go](https://github.com/golang/go/blob/go1/src/pkg/net/net.go) provide Dial, DialTimeout, Listen and the Conn and Listener interfaces; the modeled successful results are non-nil and the member contracts describe those interfaces.
- **net-http and declarations, 1.0:** [server.go](https://github.com/golang/go/blob/go1/src/pkg/net/http/server.go) contains the modeled registration and serving APIs. The existing task_spawn fact approximates handler registration: serving later invokes handlers in service goroutines, but registration alone does not spawn a task (bifrost-dev#17703). This is the same in [1.26](https://github.com/golang/go/blob/go1.26.0/src/net/http/server.go). NewServeMux allocates a mux. Get has a definite network-I/O effect, an existing approximation: malformed URLs can fail before network I/O in both [1.0](https://github.com/golang/go/blob/go1/src/pkg/net/http/client.go) and [1.26](https://github.com/golang/go/blob/go1.26.0/src/net/http/client.go). Serve and ListenAndServe similarly model a task spawn even when no connection is accepted. The [1.22 pattern change](https://github.com/golang/go/blob/go1.22.0/src/net/http/pattern.go) does not alter these facts.
- **net-url and declarations, 1.0:** Parse and ParseRequestURI return nil on error and a non-nil URL on success in [1.0](https://github.com/golang/go/blob/go1/src/pkg/net/url/url.go) and [1.26](https://github.com/golang/go/blob/go1.26.0/src/net/url/url.go).
- **os and os-declarations, 1.16:** [file.go](https://github.com/golang/go/blob/go1.16/src/os/file.go), [tempfile.go](https://github.com/golang/go/blob/go1.16/src/os/tempfile.go), [stat.go](https://github.com/golang/go/blob/go1.16/src/os/stat.go), [error.go](https://github.com/golang/go/blob/go1.16/src/os/error.go), and [exec.go](https://github.com/golang/go/blob/go1.16/src/os/exec/exec.go) cover Create, CreateTemp, Open, OpenFile, Stat, Lstat, File.Stat, IsNotExist, Exit and ExitError.ExitCode. Successful file and stat results are non-nil; Exit does not return; IsNotExist on nil is false. CreateTemp sets the floor; compare [1.26](https://github.com/golang/go/blob/go1.26.0/src/os/tempfile.go).
- **sync-atomic and declarations, 1.23:** [doc.go](https://github.com/golang/go/blob/go1.23.0/src/sync/atomic/doc.go) and [type.go](https://github.com/golang/go/blob/go1.23.0/src/sync/atomic/type.go) describe load, store and read-modify-write operations, including And and Or introduced in 1.23. Typed atomics and the clarified memory model appeared by [1.19](https://github.com/golang/go/blob/go1.19/src/sync/atomic/type.go); compare [1.26](https://github.com/golang/go/blob/go1.26.0/src/sync/atomic/type.go).
- **testing, 1.18:** T, B and F Fatal, Fatalf, FailNow, Skip, Skipf and SkipNow have no normal continuation: they call FailNow or SkipNow and runtime.Goexit. T.Run, Parallel and Cleanup are declarations only; their implementations are in [testing.go](https://github.com/golang/go/blob/go1.18/src/testing/testing.go), with F in [fuzz.go](https://github.com/golang/go/blob/go1.18/src/testing/fuzz.go). Compare [1.26](https://github.com/golang/go/blob/go1.26.0/src/testing/testing.go). F sets the whole-pack floor.

## Fields and methods added after the floor

A pack's floor is the oldest release that has its base declarations. A field or
method that Go added later is in its own shard, which activates only from a release
that has every member in it. Releases come from Go's `api/go1*.txt` files.

| Pack | Shard | Members |
| --- | --- | --- |
| net-http-declarations | `>=1.8` | `Request.PostForm` (1.1), `Response.TLS` (1.3), `Request.Cancel` (1.5), `Request.Response`, `Response.Uncompressed`, `Request.Context` and `WithContext` (1.7), `Request.GetBody` (1.8) |
| net-http-declarations | `>=1.14` | `Request.Clone` and `Header.Clone` (1.13), `Header.Values` (1.14) |
| net-http-declarations | `>=1.23` | `Request.Pattern` |
| net-url-declarations | `>=1.15` | `URL.RawPath` (1.5), `ForceQuery` (1.7), `RawFragment` (1.15) |
| net-url-declarations | `>=1.19` | `URL.OmitHost` |
| crypto-tls-declarations | `>=1.21` | `Config.UnwrapSession`, `WrapSession` |
| crypto-tls-declarations | `>=1.23` | `Config.EncryptedClientHelloConfigList`, `EncryptedClientHelloRejectionVerify`; `ConnectionState.ECHAccepted` |
| crypto-tls-declarations | `>=1.25` | `Config.EncryptedClientHelloKeys` (1.24), `GetEncryptedClientHelloKeys`; `ConnectionState.CurveID` |
| crypto-tls-declarations | `>=1.26` | `ConnectionState.HelloRetryRequest` |

A shard can start later than some of its members to keep the number of shards small.
Between the two releases those members stay undeclared, which leaves a result
unresolved, not wrong.

Signatures in the summary and declaration packs spell empty-interface parameters as `any`, which the standard library sources before Go 1.18 spell `interface{}`. Activation from the go.mod `go` line with no `go` on PATH, the case these floors are for, does not read GOROOT sources. Matching against the sources of an installed Go 1.13 to 1.17 toolchain has not been checked.
