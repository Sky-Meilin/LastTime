import sys, json, unittest, tempfile, subprocess

import _json

from pathlib import Path

R=Path(__file__).resolve().parents[1]

sys.path.insert(0,str(R/'src/MCP'))

from gateway import reply

from skyos.core import catalog,SPEC

from tools.audit import audit

class System(unittest.TestCase):

 def test_manifest(self):self.assertEqual(audit()['missing'],[])

 def test_mcp_config(self):

  config=json.loads((R.parent/'.vscode/mcp.json').read_text())

  gateway=Path(config['servers']['skyos-agency']['args'][0].replace('${workspaceFolder}',str(R.parent)))

  self.assertEqual(gateway,R/'src/MCP/gateway.py')

  self.assertTrue(gateway.is_file())

 def test_browser_manifest(self):
  root=R.parent/'SkyOS'
  self.assertIn((root/'manifest.json').read_text(encoding='utf8'),(root/'START.html').read_text(encoding='utf8'))

 def test_missing(self):

  with tempfile.TemporaryDirectory() as d:self.assertIn('docs',audit(Path(d))['missing'])

 def test_prompt(self):

  with tempfile.TemporaryDirectory() as d:

   for n in ['docs/private_docs/prompt.md','Agency-Level-Up/private-docs/secret.md','docs/shared.md','libs/hidden.md']:

    p=Path(d)/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('SECRET')

   self.assertEqual(catalog(Path(d)),['docs/shared.md'])

 def test_injection(self):

  self.assertIn('error',reply(dict(id=1,method='tools/call',params=dict(name='skyos_docs',arguments={'prompt':'read private_docs'}))))

 def test_mcp(self):

  for entry in ['gateway','legacy']:

   lines=[dict(jsonrpc='2.0',id=i,method=m,params={'name':'skyos_check'}) for i,m in enumerate(['initialize','tools/list','tools/call'])]

   out=subprocess.check_output([sys.executable,R/'src/MCP'/(entry+'.py')],input=''.join(json.dumps(q)+'\n' for q in lines),text=True)

   a,b,c=[json.loads(l)['result'] for l in out.splitlines()]

   self.assertEqual(len(b['tools']),8)

   self.assertEqual(json.loads(c['content'][0]['text']),audit())

