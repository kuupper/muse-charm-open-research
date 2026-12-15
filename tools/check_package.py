"""Inspect names and conventional Android OTA text metadata in local ZIP files. No extraction, device access or network."""
import argparse,hashlib,json,re,zipfile
from pathlib import Path,PurePosixPath
WANT=['dcp.mbn','adsp.mdt','adsp_dtb.mdt','lpai_wm_edbv0_1.mdt','lpai_am_p1.mdt']
STEMS=tuple(n.split('.')[0] for n in WANT)
METADATA='META-INF/com/android/metadata'
KEYS={'pre-device','pre-build','pre-build-incremental','post-build','post-build-incremental','ota-type'}
def digest(stream):
    h=hashlib.sha256()
    for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def labels(z):
    keys={};bad=[]
    allrows=[i for i in z.infolist() if i.filename==METADATA]
    if len(allrows)>1:return {},['duplicate metadata']
    if not allrows:return {},[]
    i=allrows[0]
    if i.file_size>131072 or i.flag_bits&1:return {},['metadata outside supported limits']
    try:
        with z.open(i) as f:b=f.read(131073)
        if len(b)>131072:return {},['oversized metadata']
        lines=b.decode('utf-8').splitlines()
    except (UnicodeDecodeError,zipfile.BadZipFile,OSError,RuntimeError,NotImplementedError) as ex:
        return {},[type(ex).__name__]
    for line in lines:
        name,sep,val=line.partition('=')
        if name not in KEYS:continue
        if not sep or not val or len(val)>1024 or name in keys:
            bad.append('ambiguous '+name);continue
        keys[name]=val
    return keys,bad
def inventory(items):
    names=[PurePosixPath(s).name.casefold() for s in items]
    parts=[name for name in names if name.split('.')[0] in STEMS and re.fullmatch(r'.*\.b[0-9]{2,3}',name)]
    aliases=[n for n in names if n in ('lpai_wm.mdt','lpai_am.mdt','adsp.mbn','adsp_dtb.mbn') or n.startswith('novatek_ts_fw')]
    imgs=[n for n in names if n in ('boot.img','vendor_boot.img','init_boot.img','recovery.img','dtbo.img','system.img','super.img','vendor.img','vbmeta.img','payload.bin')]
    return dict(primary_names=sorted(set(names)&set(WANT)),missing_primary_names=sorted(set(WANT)-set(names)),segment_names=sorted(set(parts)),related_names=sorted(set(aliases)),packaging_names=sorted(set(imgs)))
def check(path):
    with path.open('rb') as f:h=digest(f)
    r=dict(bytes=path.stat().st_size,sha256=h,verified_official_origin=False,
           decision='No installation decision. Names, hashes and text metadata alone cannot verify compatibility, completeness or authenticity.')
    if not zipfile.is_zipfile(path):
        return dict(r,kind='not a ZIP',names=inventory([path.name]))
    with zipfile.ZipFile(path) as z:
        items=[i.filename for i in z.infolist() if not i.is_dir()]
        keys,bad=labels(z)
        product=keys.get('pre-device','').split('|')
        declared='unknown' if bad or not keys.get('pre-device') else ('solvang listed' if 'solvang' in product else 'solvang not listed')
        return dict(r,kind='ZIP',files=len(items),names=inventory(items),text_metadata=keys,
            warnings=bad,declared_target=declared,has_source_build_constraints=bool(keys.keys()&{'pre-build','pre-build-incremental'}),
            standard_payload_at_root='payload.bin' in items,
            scope='Top-level archive directory and standard text metadata only. No unpacking of payloads, nested images or partitions. No full versus incremental claim.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('local_file',type=Path)
    print(json.dumps(check(p.parse_args().local_file),indent=2))
