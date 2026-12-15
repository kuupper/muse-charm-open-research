"""Accept an exact, owner-visible ODM SKU. Never infer it from the model or a revision."""
import argparse, json
from pathlib import Path

def match(rows, value):
    if not value.strip(): return None
    candidates=[r for r in rows if r['product.hardware.sku']==value.strip()]
    if len(candidates)!=1: return None
    return candidates[0]['overlay']

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--odm-sku', help='Value of Build.ODM_SKU or ro.boot.product.hardware.sku only')
    group.add_argument('--test',action='store_true')
    args=p.parse_args()
    rows=json.loads((Path(__file__).resolve().parent.parent/'data'/'board-results.json').read_text())['rows']
    if args.test:
        assert len(rows)==30
        for r in rows:
            v=r['product.hardware.sku']
            assert match(rows,v)==(r['overlay'] if v else None)
        reject=['6VA','V2','10000','SW6 EMMC','PVT_FF','0x50','Meta Solvang','Solvang','unknown',' ','Solvang PVT 1.0.0']
        assert all(match(rows,v)==None for v in reject)
        assert match(rows+[rows[-1]],rows[-1]['product.hardware.sku'])==None
        print('PASS 27 exact selections, 3 missing fields, 11 rejected labels and 1 ambiguity')
    else:
        candidate=match(rows,args.odm_sku)
        print(json.dumps({'published_overlay_candidate':candidate,'verified_physical_fit':False,'authorizes_installation':False}))
        raise SystemExit(0 if candidate else 2)
