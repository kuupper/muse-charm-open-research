"""Strict status handling for the four read-only fields. No device operations."""
import re
patterns = {
    'product': r'product\s*:\s*(solvang)',
    'is-userspace': r'is-userspace\s*:\s*(no|yes)',
    'unlocked': r'unlocked\s*:\s*(no|yes)',
    'get_unlock_ability': r'(?:(?:get_unlock_ability|unlock ability)\s*[:=]\s*)?(0|1)'
}
def parse(field,rc,output):
    if rc!=0 or re.search(r'\b(?:FAILED|FAIL|ERROR|unknown|unsupported|denied|not found)\b',output,re.I):
        raise ValueError('device or host rejected status')
    valid=[]
    for line in output.splitlines():
        s=re.sub(r'^\s*\(bootloader\)\s*','',line).strip()
        if not s or re.fullmatch(r'(?:Finished\. Total time: [\d.]+s|OKAY(?:\s*\[\s*[\d.]+s\])?|total time: [\d.]+s)',s,re.I):continue
        m=re.fullmatch(patterns[field],s,re.I)
        if not m:raise ValueError('unrecognized response, withheld')
        valid.append([m[1].lower(),s])
    if len(valid)!=1:raise ValueError('missing or ambiguous response')
    return dict(value=valid[0][0],normalized_reply=valid[0][1],host_status=rc,device_failure_marker=False)
if __name__=='__main__':
    assert parse('get_unlock_ability',0,'(bootloader) get_unlock_ability: 0\nOKAY [  0.002s]\nFinished. Total time: 0.004s')['value']=='0'
    assert parse('unlocked',0,'unlocked: no')['value']=='no'
    for rc,v in [(0,'FAILED (remote: GetVar Variable Not found)\n0'),(1,'0'),(0,'0\n1'),(0,''),(0,'unexpected\n0'),(0,'0.001s'),(0,'0\n0')]:
        try:parse('get_unlock_ability',rc,v)
        except ValueError:pass
        else:raise AssertionError('misclassification')
    print('2 status cases and 7 rejection cases passed')
