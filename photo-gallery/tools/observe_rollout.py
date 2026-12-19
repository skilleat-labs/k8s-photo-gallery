"""Observe actual version/instance/errors through a Service during a rollout."""
import argparse
import json
import time
from urllib.request import Request,urlopen
from datetime import datetime,timezone
p=argparse.ArgumentParser()
p.add_argument('--url',default='http://gallery-service/api/info')
p.add_argument('--requests',type=int,default=80)
p.add_argument('--interval',type=float,default=.5)
a=p.parse_args()
for _ in range(a.requests):
 result={'time':datetime.now(timezone.utc).isoformat()}
 try:
  with urlopen(Request(a.url,headers={'Connection':'close','Cache-Control':'no-cache'}),timeout=2) as r:
   info=json.load(r);result.update(ok=True,version=info['version'],instance=info['instance'])
 except Exception as error:result.update(ok=False,error=type(error).__name__)
 print(json.dumps(result,ensure_ascii=False),flush=True)
 time.sleep(max(0,a.interval))
