import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.audit import audit
report=audit()
print(report)
sys.exit(bool(report['missing']))
