"""Three independently downloaded pinned archives; inventory only, never execute."""
import hashlib,json,shutil,sys,tempfile
from pathlib import Path
from verify_trial import inventory

def main(source):
    names={'packreceipt':'packreceipt','digitwitness':'digitwitness-duration-unit','handoffcut':'handoffcut'}
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        for repo in names:shutil.copyfile(source/(repo+'.zip'),root/(repo+'.zip'))
        shutil.copyfile(root/'packreceipt.zip',root/'中文 renamed.ZIP')
        (root/'unknown.zip').write_bytes(b'invented nonmatching bytes')
        (root/'nested').mkdir();shutil.copyfile(root/'handoffcut.zip',root/'nested'/'ignored.zip')
        def hashes():return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir() if p.is_file()}
        before=hashes();complete=inventory(root,list(names.values()));missing=inventory(root,[*names.values(),'batchreceipt-personal-archive'])
        assert complete['status']=='complete' and set(complete['available_trials'])==set(names.values())
        assert len(complete['duplicate_archives'])==1 and len(complete['files'])==5
        assert missing['status']=='missing' and missing['missing_required_trials']==['batchreceipt-personal-archive']
        (root/'folder.zip').mkdir();partial=inventory(root,[*names.values(),'batchreceipt-personal-archive']);assert partial['status']=='partial'
        assert before==hashes()
        return {'complete':complete,'missing':missing,'partial':partial,'source_unchanged':True}
if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1])),sort_keys=True,indent=2))
