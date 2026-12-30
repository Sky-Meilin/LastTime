from skyos.core import ROOT,SPEC,valid
def audit(root=ROOT):
    return {'missing':[n for k in SPEC for n in SPEC[k] if not valid(root,n,k=='dirs')]}
