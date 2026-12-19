#!/usr/bin/env python3
"""Small photo album for Kubernetes fundamentals. No external services."""
import argparse
from datetime import datetime, timezone
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import json
import os
from pathlib import Path
import re
import secrets
import socket
import sqlite3
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent
VERSION = (ROOT/'VERSION').read_text().strip()
PREVIEW = False
MODE = os.environ.get('STORAGE_MODE','stateless')
DATA_DIR = Path(os.environ.get('DATA_DIR',str(ROOT/'.data')))
MAX_UPLOAD = 8 * 1024 * 1024
Image.MAX_IMAGE_PIXELS = 20_000_000
ACCENT = os.environ.get('ACCENT_COLOR','#27675b')
if not re.fullmatch(r'#[0-9a-fA-F]{6}',ACCENT): ACCENT='#27675b'
if MODE not in ('stateless','persistent'): raise SystemExit('STORAGE_MODE must be stateless or persistent')

def connect():
    return sqlite3.connect(DATA_DIR/'photos.db',timeout=10)

def initialize():
    if MODE=='persistent':
        DATA_DIR.mkdir(parents=True,exist_ok=True)
        with connect() as db:
            db.execute('CREATE TABLE IF NOT EXISTS photos (id TEXT PRIMARY KEY, title TEXT NOT NULL, original_name TEXT NOT NULL, created_at TEXT NOT NULL, image BLOB NOT NULL, width INTEGER NOT NULL, height INTEGER NOT NULL)')

def info():
    return dict(version=VERSION,layout='editorial' if VERSION=='v2' else 'grid',preview=PREVIEW,
        album_title=os.environ.get('ALBUM_TITLE','나의 작은 사진첩'),
        album_description=os.environ.get('ALBUM_DESCRIPTION','일상에서 발견한 좋아하는 순간들을 모아요.'),
        accent_color=ACCENT,environment=os.environ.get('APP_ENV','development'),
        instance=socket.gethostname(),pod_name=os.environ.get('POD_NAME') or socket.gethostname(),
        pod_uid=os.environ.get('POD_UID') or None,storage_mode=MODE,
        upload_enabled=MODE=='persistent',upload_password_required=bool(os.environ.get('UPLOAD_PASSWORD')),
        max_upload_bytes=MAX_UPLOAD,server_time=datetime.now(timezone.utc).isoformat())

def photos():
    seeds=json.loads((ROOT/'static/samples/catalog.json').read_text())
    uploaded=[]
    if MODE=='persistent':
        with connect() as db:
            for row in db.execute('SELECT id,title,created_at,width,height FROM photos ORDER BY created_at DESC,id DESC'):
                photo_id,title,created,width,height=row
                uploaded.append(dict(id=photo_id,title=title,created_at=created,width=width,height=height,url=f'/media/{photo_id}.jpg',sample=False))
    return dict(photos=uploaded+seeds,uploaded_count=len(uploaded),sample_count=len(seeds))

class BadUpload(Exception): pass

class Handler(BaseHTTPRequestHandler):
    def send(self,status,data,mime='application/json; charset=utf-8'):
        payload=json.dumps(data,ensure_ascii=False).encode() if isinstance(data,dict) else data
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(payload)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        try:self.wfile.write(payload)
        except (BrokenPipeError,ConnectionResetError):pass

    def do_GET(self):
        from urllib.parse import urlsplit
        path=urlsplit(self.path).path
        try:
            if path=='/api/info': return self.send(200,info())
            if path=='/api/photos':return self.send(200,photos())
            static={'/':('index.html','text/html; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8')}
            if path in static:
                name,mime=static[path]
                return self.send(200,(ROOT/'static'/name).read_bytes(),mime)
            if re.fullmatch(r'/samples/sample-[1-6]\.jpg',path):
                return self.send(200,(ROOT/'static'/path[1:]).read_bytes(),'image/jpeg')
            m=re.fullmatch(r'/media/([0-9a-f]{32})\.jpg',path)
            if m and MODE=='persistent':
                with connect() as db:row=db.execute('SELECT image FROM photos WHERE id=?',(m[1],)).fetchone()
                if row:return self.send(200,row[0],'image/jpeg')
            return self.send(404,dict(error='사진이나 페이지를 찾을 수 없습니다.'))
        except (sqlite3.Error,OSError):return self.send(503,dict(error='사진을 읽지 못했습니다. 저장 경로와 권한을 확인하세요.'))

    def read_upload(self):
        if self.headers.get('Transfer-Encoding'):raise BadUpload('지원하지 않는 업로드 방식입니다.')
        try:length=int(self.headers.get('Content-Length','0'))
        except ValueError:raise BadUpload('올바른 파일 크기를 보내주세요.')
        if length<=0:raise BadUpload('사진을 선택해주세요.')
        if length>MAX_UPLOAD+65536:return None
        ctype=self.headers.get('Content-Type','')
        if not ctype.lower().startswith('multipart/form-data;'):raise BadUpload('사진 업로드 폼으로 보내주세요.')
        if '\r' in ctype or '\n' in ctype:raise BadUpload('잘못된 요청입니다.')
        self.connection.settimeout(15)
        body=self.rfile.read(length)
        if len(body)!=length:raise BadUpload('파일 전송이 완료되지 않았습니다.')
        msg=BytesParser(policy=policy.default).parsebytes(('Content-Type: '+ctype+'\r\nMIME-Version: 1.0\r\n\r\n').encode()+body)
        if not msg.is_multipart() or msg.defects:raise BadUpload('업로드 형식을 확인해주세요.')
        fields={};image=None;filename='photo'
        for part in msg.iter_parts():
            name=part.get_param('name',header='content-disposition')
            payload=part.get_payload(decode=True) or b''
            if name=='photo':
                if image is not None:raise BadUpload('사진은 한 장씩 올려주세요.')
                image=payload;filename=part.get_filename() or 'photo'
            elif name in ('title','password'):
                if len(payload)>1024:raise BadUpload('입력 내용이 너무 깁니다.')
                fields[name]=payload.decode('utf-8',errors='replace')
        if image is None or not image:raise BadUpload('사진을 선택해주세요.')
        if len(image)>MAX_UPLOAD:return None
        return image,filename,fields

    def do_POST(self):
        if self.path!='/api/photos':return self.send(404,dict(error='찾을 수 없는 경로입니다.'))
        if MODE!='persistent':return self.send(409,dict(error='사진 추가는 저장 실습 모드에서 사용할 수 있습니다.'))
        try:
            upload=self.read_upload()
            if upload is None:return self.send(413,dict(error='사진은 8MB 이하로 올려주세요.'))
            raw,filename,fields=upload
            required=os.environ.get('UPLOAD_PASSWORD','')
            if required and not secrets.compare_digest(fields.get('password','').encode(),required.encode()):
                return self.send(403,dict(error='사진 추가 암호를 확인해주세요.'))
            title=fields.get('title','').strip() or Path(filename.replace('\\','/')).stem or '새로운 순간'
            if len(title)>80:raise BadUpload('사진 제목은 80자 이하로 입력해주세요.')
            with warnings.catch_warnings():
                warnings.simplefilter('error',Image.DecompressionBombWarning)
                with Image.open(BytesIO(raw)) as im:
                    if im.format not in ('JPEG','PNG','WEBP'):raise BadUpload('JPG, PNG, WebP 사진을 선택해주세요.')
                    im.load()
                    if im.width*im.height>20_000_000:raise BadUpload('사진 해상도가 너무 큽니다.')
                    im=ImageOps.exif_transpose(im).convert('RGB')
                    im.thumbnail((2400,2400))
                    width,height=im.size
                    output=BytesIO();im.save(output,format='JPEG',quality=88)
            photo_id=secrets.token_hex(16);created=datetime.now(timezone.utc).isoformat()
            with connect() as db:db.execute('INSERT INTO photos VALUES (?,?,?,?,?,?,?)',(photo_id,title,Path(filename.replace('\\','/')).name,created,output.getvalue(),width,height))
            self.send(201,dict(photo=dict(id=photo_id,title=title,url=f'/media/{photo_id}.jpg',created_at=created,width=width,height=height,sample=False)))
        except (BadUpload,UnidentifiedImageError,Image.DecompressionBombError,Image.DecompressionBombWarning,ValueError):
            self.send(400,dict(error='사진과 입력값을 확인해주세요. JPG·PNG·WebP, 최대 8MB를 지원합니다.'))
        except (sqlite3.Error,OSError):self.send(503,dict(error='사진을 저장하지 못했습니다. 저장 공간과 권한을 확인하세요.'))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--preview-version',choices=['v1','v2'])
    parser.add_argument('--port',type=int,default=int(os.environ.get('PORT','8080')))
    parser.add_argument('--host',default=os.environ.get('HOST','127.0.0.1'))
    args=parser.parse_args()
    if args.preview_version:VERSION=args.preview_version;PREVIEW=True
    initialize()
    print(f'Photo Gallery {VERSION} | {MODE} | http://{args.host}:{args.port}',flush=True)
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()
