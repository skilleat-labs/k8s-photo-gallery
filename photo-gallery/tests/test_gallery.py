from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
import unittest
from urllib.error import HTTPError,URLError
from urllib.request import Request,urlopen
from PIL import Image

SOURCE=Path(__file__).resolve().parents[1]
def image_bytes():
 b=BytesIO();Image.new('RGB',(32,24),'#5c8e7e').save(b,'PNG');return b.getvalue()
def multipart(raw=None,title='첫 번째 사진',password='',filename='test.png'):
 boundary='GalleryTestBoundary'
 parts=[]
 for name,value in [('title',title),('password',password)]:
  parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
 parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="photo"; filename="{filename}"\r\nContent-Type: image/png\r\n\r\n'.encode()+(image_bytes() if raw is None else raw)+b'\r\n')
 parts.append(f'--{boundary}--\r\n'.encode())
 return b''.join(parts),f'multipart/form-data; boundary={boundary}'
class Server:
 def __init__(self,root,data,mode,**env):
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));self.port=sock.getsockname()[1]
  self.url=f'http://127.0.0.1:{self.port}'
  self.proc=subprocess.Popen(['python3',str(root/'app.py')],env={**os.environ,'HOST':'127.0.0.1','PORT':str(self.port),'STORAGE_MODE':mode,'DATA_DIR':str(data),**env},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  for _ in range(100):
   if self.proc.poll() is not None:raise RuntimeError('Gallery exited at startup')
   try:self.get('/api/info');return
   except (OSError,URLError):time.sleep(.03)
  self.close();raise RuntimeError('Gallery startup timed out')
 def request(self,path,body=None,ctype=None):
  req=Request(self.url+path,data=body,headers={'Content-Type':ctype} if ctype else {})
  try:
   with urlopen(req,timeout=10) as r:raw=r.read();return r.status,json.loads(raw) if r.headers.get_content_type()=='application/json' else raw
  except HTTPError as e:return e.code,json.loads(e.read())
 def get(self,path):return self.request(path)
 def upload(self,**kwargs):return self.request('/api/photos',*multipart(**kwargs))
 def close(self):
  if self.proc.poll() is None:self.proc.terminate();self.proc.wait(timeout=5)
class GalleryTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'app';self.data=Path(self.tmp.name)/'data'
  shutil.copytree(SOURCE,self.root,ignore=shutil.ignore_patterns('.data','__pycache__'));self.apps=[]
 def tearDown(self):
  for app in self.apps:app.close()
  self.tmp.cleanup()
 def run_app(self,mode='persistent',**env):
  app=Server(self.root,self.data,mode,**env);self.apps.append(app);return app
 def test_upload_list_and_media_survive_restart_and_v2(self):
  a=self.run_app();status,result=a.upload(title='나의 여행');self.assertEqual(status,201)
  photo=result['photo'];self.assertEqual(photo['title'],'나의 여행')
  image=a.get(photo['url'])[1];self.assertTrue(image.startswith(b'\xff\xd8'))
  for _ in range(3):self.assertEqual(a.get('/api/photos')[1]['uploaded_count'],1)
  a.close();(self.root/'VERSION').write_text('v2\n');a=self.run_app()
  self.assertEqual(a.get('/api/info')[1]['layout'],'editorial')
  self.assertEqual(a.get('/api/photos')[1]['uploaded_count'],1)
  self.assertEqual(a.get(photo['url'])[1],image)
 def test_password_is_enforced_and_never_exposed(self):
  a=self.run_app(UPLOAD_PASSWORD='dummy-password')
  info=a.get('/api/info')[1];self.assertTrue(info['upload_password_required']);self.assertNotIn('dummy-password',json.dumps(info))
  self.assertEqual(a.upload(password='wrong')[0],403)
  self.assertEqual(a.upload(password='dummy-password')[0],201)
 def test_stateless_has_only_samples_and_no_writes(self):
  a=self.run_app('stateless');self.assertEqual(a.get('/api/photos')[1]['sample_count'],6)
  self.assertEqual(a.get('/api/photos')[1]['uploaded_count'],0)
  self.assertEqual(a.upload()[0],409);self.assertFalse(self.data.exists())
 def test_new_storage_does_not_keep_uploaded_photos(self):
  a=self.run_app();self.assertEqual(a.upload()[0],201);a.close()
  shutil.rmtree(self.data);a=self.run_app()
  self.assertEqual(a.get('/api/photos')[1]['uploaded_count'],0)
  self.assertEqual(len(a.get('/api/photos')[1]['photos']),6)
 def test_invalid_formats_oversize_and_traversal_are_rejected(self):
  a=self.run_app()
  self.assertEqual(a.upload(raw=b'<svg onload="alert(1)"></svg>',filename='fake.png')[0],400)
  self.assertEqual(a.upload(raw=b'x'*(8*1024*1024+1))[0],413)
  self.assertEqual(a.get('/../app.py')[0],404)
  self.assertEqual(a.get('/media/../../../photos.db')[0],404)
  self.assertEqual(a.get('/api/photos')[1]['uploaded_count'],0)
 def test_parallel_uploads_and_unicode_titles(self):
  a=self.run_app()
  with ThreadPoolExecutor(max_workers=4) as pool:results=list(pool.map(lambda n:a.upload(title=f'사진 {n}'),range(8)))
  self.assertTrue(all(status==201 for status,_ in results));self.assertEqual(a.get('/api/photos')[1]['uploaded_count'],8)
 def test_configuration_and_static_assets(self):
  a=self.run_app(ALBUM_TITLE='여행 사진첩',ALBUM_DESCRIPTION='여행의 순간',ACCENT_COLOR='invalid')
  info=a.get('/api/info')[1];self.assertEqual(info['album_title'],'여행 사진첩');self.assertEqual(info['accent_color'],'#27675b')
  for path in ['/','/app.js','/style.css','/samples/sample-1.jpg']:self.assertEqual(a.get(path)[0],200)
if __name__=='__main__':unittest.main()
