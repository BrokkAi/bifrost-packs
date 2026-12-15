import json, sys
def F(name, optional=False, named=False):
    d={"name":name}
    if optional: d["optional"]=True
    if named: d["passing_mode"]="named_only"
    return d
def s(id_, path, sym, recv, formals, transfers=None):
    return {"id":id_,"target":{"path":path,"symbol":sym,"has_receiver":recv,"parameter_count":len(formals),"formals":formals},
            "completeness":"complete","covers_overrides":False,"locations":[],"transfers":transfers or [],"effects":[]}
TP="tarfile.pyi"; ZP="zipfile/__init__.pyi"
RECV_RET=[{"input":{"kind":"receiver"},"exit_kind":"normal","output":{"kind":"normal_return"}}]
sums=[
 s("summary.python.tarfile.open",TP,"tarfile.open(name, mode, fileobj, bufsize, format, tarinfo, dereference, ignore_zeros, encoding, errors, pax_headers, debug, errorlevel, compresslevel, preset)",False,
   [F("name",True),F("mode",True),F("fileobj",True),F("bufsize",True)]+[F(n,True,True) for n in ("format","tarinfo","dereference","ignore_zeros","encoding","errors","pax_headers","debug","errorlevel","compresslevel","preset")]),
 s("summary.python.tarfile.tarfile.init",TP,"tarfile.TarFile.__init__(name, mode, fileobj, format, tarinfo, dereference, ignore_zeros, encoding, errors, pax_headers, debug, errorlevel, copybufsize, stream)",True,
   [F(n,True) for n in ("name","mode","fileobj","format","tarinfo","dereference","ignore_zeros","encoding","errors","pax_headers","debug","errorlevel","copybufsize")]+[F("stream",True,True)]),
 s("summary.python.zipfile.zipfile.init",ZP,"zipfile.ZipFile.__init__(file, mode, compression, allowZip64, compresslevel, strict_timestamps, metadata_encoding)",True,
   [F("file"),F("mode",True),F("compression",True),F("allowZip64",True),F("compresslevel",True),F("strict_timestamps",True,True),F("metadata_encoding",True,True)]),
 s("summary.python.tarfile.tarfile.enter",TP,"tarfile.TarFile.__enter__()",True,[],RECV_RET),
 s("summary.python.tarfile.tarfile.extractall",TP,"tarfile.TarFile.extractall(path, members, numeric_owner, filter)",True,
   [F("path",True),F("members",True),F("numeric_owner",True,True),F("filter",True,True)]),
 s("summary.python.tarfile.tarfile.extract",TP,"tarfile.TarFile.extract(member, path, set_attrs, numeric_owner, filter)",True,
   [F("member"),F("path",True),F("set_attrs",True),F("numeric_owner",True,True),F("filter",True,True)]),
 s("summary.python.tarfile.tarfile.getmembers",TP,"tarfile.TarFile.getmembers()",True,[]),
 s("summary.python.zipfile.zipfile.enter",ZP,"zipfile.ZipFile.__enter__()",True,[],RECV_RET),
 s("summary.python.zipfile.zipfile.extractall",ZP,"zipfile.ZipFile.extractall(path, members, pwd)",True,[F("path",True),F("members",True),F("pwd",True)]),
 s("summary.python.zipfile.zipfile.extract",ZP,"zipfile.ZipFile.extract(member, path, pwd)",True,[F("member"),F("path",True),F("pwd",True)]),
]
pack={"schema_version":14,"pack_id":"bifrost.python-archive-summaries","version":"0.1.0",
 "producer":{"name":"bifrost-reviewed-python-models","version":"0.1.0"},"language":"python","ecosystem":"python",
 "compatibility":{"toolchains":[{"name":"cpython","requirement":">=3.10.0, <3.15.0"}]},
 "provenance":{"source":"Python standard-library reference and pinned Typeshed stubs for tarfile and zipfile","revision":"Typeshed 1620e225476597f34177351ef913dc8390dade30; CPython v3.13.5; reviewed archive extraction summaries"},
 "license":"PSF-2.0","completeness":"complete","safety":{"generated_code_only":False,"review_required":False},
 "shards":[{"id":"summaries.python-archive-extraction","activation":[{"toolchain":{"name":"cpython","version":">=3.10.0, <3.15.0"},"targets":[]}],
   "payload":{"kind":"procedure_summaries","summaries":sums}}]}
json.dump(pack,open(sys.argv[1],'w'),indent=2); open(sys.argv[1],'a').write('\n')
