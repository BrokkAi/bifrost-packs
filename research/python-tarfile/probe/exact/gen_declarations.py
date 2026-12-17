import json, sys
def t(id_, name, kind, path, sym, alias=False):
    d={"id":id_,"name":name,"type_kind":kind,"visibility":"public","locator":{"kind":"artifact","path":path,"symbol":sym}}
    if alias: d["aliases"]=[name]
    return d
def P(name, ty, optional=False, named=False):
    d={"name":name,"type":{"kind":"named","name":ty}}
    if optional: d["optional"]=True
    if named: d["passing_mode"]="named_only"
    return d
def m(id_, owner, name, kind, static, params, ret, path, sym, exact=None):
    d={"id":id_,"owner":owner,"name":name,"member_kind":kind,"visibility":"public","is_static":static,
       "signature":{"parameters":params,"returns":{"kind":"named","name":ret}},"callable_family_complete":True,
       "locator":{"kind":"artifact","path":path,"symbol":sym}}
    if exact: d["exact_return_classes"]=[{"kind":"named","name":exact}]
    return d
TP="tarfile.pyi"; ZP="zipfile/__init__.pyi"
types=[t("type.python.tarfile","tarfile","module",TP,"tarfile",True),
       t("type.python.tarfile.tarfile","tarfile.TarFile","class",TP,"TarFile"),
       t("type.python.tarfile.tarinfo","tarfile.TarInfo","class",TP,"TarInfo"),
       t("type.python.zipfile","zipfile","module",ZP,"zipfile",True),
       t("type.python.zipfile.zipfile","zipfile.ZipFile","class",ZP,"ZipFile")]
TF="type.python.tarfile.tarfile"; ZF="type.python.zipfile.zipfile"
O="builtins.object"
members=[
 m("member.python.tarfile.open","type.python.tarfile","open","function",True,
   [P("name",O,True),P("mode","builtins.str",True),P("fileobj",O,True),P("bufsize","builtins.int",True),
    P("format","builtins.int",True,True),P("tarinfo",O,True,True),P("dereference","builtins.bool",True,True),
    P("ignore_zeros","builtins.bool",True,True),P("encoding","builtins.str",True,True),P("errors","builtins.str",True,True),
    P("pax_headers",O,True,True),P("debug","builtins.int",True,True),P("errorlevel","builtins.int",True,True),
    P("compresslevel","builtins.int",True,True),P("preset","builtins.int",True,True)],
   "tarfile.TarFile",TP,"tarfile.open(name, mode, fileobj, bufsize, format, tarinfo, dereference, ignore_zeros, encoding, errors, pax_headers, debug, errorlevel, compresslevel, preset)","tarfile.TarFile"),
 m("member.python.tarfile.tarfile.init",TF,"__init__","method",False,
   [P("name",O,True),P("mode","builtins.str",True),P("fileobj",O,True),P("format","builtins.int",True),P("tarinfo",O,True),
    P("dereference","builtins.bool",True),P("ignore_zeros","builtins.bool",True),P("encoding","builtins.str",True),
    P("errors","builtins.str",True),P("pax_headers",O,True),P("debug","builtins.int",True),P("errorlevel","builtins.int",True),
    P("copybufsize","builtins.int",True),P("stream","builtins.bool",True,True)],
   "builtins.NoneType",TP,"tarfile.TarFile.__init__(name, mode, fileobj, format, tarinfo, dereference, ignore_zeros, encoding, errors, pax_headers, debug, errorlevel, copybufsize, stream)"),
 m("member.python.tarfile.tarfile.enter",TF,"__enter__","method",False,[],"tarfile.TarFile",TP,"tarfile.TarFile.__enter__()","tarfile.TarFile"),
 m("member.python.tarfile.tarfile.extractall",TF,"extractall","method",False,
   [P("path",O,True),P("members",O,True),P("numeric_owner","builtins.bool",True,True),P("filter",O,True,True)],
   "builtins.NoneType",TP,"tarfile.TarFile.extractall(path, members, numeric_owner, filter)"),
 m("member.python.tarfile.tarfile.extract",TF,"extract","method",False,
   [P("member",O),P("path",O,True),P("set_attrs","builtins.bool",True),P("numeric_owner","builtins.bool",True,True),P("filter",O,True,True)],
   "builtins.NoneType",TP,"tarfile.TarFile.extract(member, path, set_attrs, numeric_owner, filter)"),
 m("member.python.tarfile.tarfile.getmembers",TF,"getmembers","method",False,[],"builtins.list",TP,"tarfile.TarFile.getmembers()"),
 m("member.python.zipfile.zipfile.init",ZF,"__init__","method",False,
   [P("file",O),P("mode","builtins.str",True),P("compression","builtins.int",True),P("allowZip64","builtins.bool",True),
    P("compresslevel","builtins.int",True),P("strict_timestamps","builtins.bool",True,True),P("metadata_encoding","builtins.str",True,True)],
   "builtins.NoneType",ZP,"zipfile.ZipFile.__init__(file, mode, compression, allowZip64, compresslevel, strict_timestamps, metadata_encoding)"),
 m("member.python.zipfile.zipfile.enter",ZF,"__enter__","method",False,[],"zipfile.ZipFile",ZP,"zipfile.ZipFile.__enter__()","zipfile.ZipFile"),
 m("member.python.zipfile.zipfile.extractall",ZF,"extractall","method",False,
   [P("path",O,True),P("members",O,True),P("pwd","builtins.bytes",True)],"builtins.NoneType",ZP,"zipfile.ZipFile.extractall(path, members, pwd)"),
 m("member.python.zipfile.zipfile.extract",ZF,"extract","method",False,
   [P("member",O),P("path",O,True),P("pwd","builtins.bytes",True)],"builtins.str",ZP,"zipfile.ZipFile.extract(member, path, pwd)"),
]
pack={"schema_version":16,"pack_id":"bifrost.python-archive-declarations","version":"0.1.0",
 "producer":{"name":"bifrost-reviewed-python-models","version":"0.1.0"},"language":"python","ecosystem":"python",
 "compatibility":{"toolchains":[{"name":"cpython","requirement":">=3.10.0, <3.15.0"}]},
 "provenance":{"source":"Python standard-library reference and typeshed","revision":"Typeshed 1620e225476597f34177351ef913dc8390dade30; CPython v3.13.5; reviewed tarfile and zipfile archive extraction declarations"},
 "license":"Apache-2.0","completeness":"partial","safety":{"generated_code_only":False,"review_required":False},
 "shards":[{"id":"declarations.python-archive-extraction","activation":[{"toolchain":{"name":"cpython","version":">=3.10.0, <3.15.0"},"targets":[]}],
   "payload":{"kind":"declaration_facts","types":types,"members":members,"relations":[]}}]}
json.dump(pack,open(sys.argv[1],'w'),indent=2); open(sys.argv[1],'a').write('\n')
