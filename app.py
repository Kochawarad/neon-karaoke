import os, sqlite3, secrets, re
from flask import Flask, request, jsonify, Response, send_file
import qrcode, io
app=Flask(__name__)
DB='party.db'
def db():
 c=sqlite3.connect(DB,timeout=10); c.row_factory=sqlite3.Row; return c
with db() as c:
 c.execute('CREATE TABLE IF NOT EXISTS rooms (id TEXT PRIMARY KEY, secret TEXT, queue TEXT DEFAULT "[]", current TEXT DEFAULT "")')
def video(s):
 m=re.search(r'(?:youtu\.be/|youtube(?:-nocookie)?\.com/(?:watch\?[^ ]*v=|embed/|shorts/))([\w-]{11})',s)
 return m.group(1) if m else (s if re.fullmatch(r'[\w-]{11}',s) else None)
@app.get('/')
def home(): return send_file('index.html')
@app.post('/api/room')
def room():
 d=request.json; r=d.get('room','party')[:40]; pw=d.get('password','')
 if len(pw)<6:return jsonify(error='รหัสผ่านอย่างน้อย 6 ตัว'),400
 import hashlib
 secret=hashlib.scrypt(pw.encode(),salt=r.encode(),n=16384,r=8,p=1).hex()
 with db() as c:
  row=c.execute('SELECT secret FROM rooms WHERE id=?',(r,)).fetchone()
  if row and row[0]!=secret:return jsonify(error='รหัสผ่านไม่ถูกต้อง'),403
  if not row:c.execute('INSERT INTO rooms(id,secret) VALUES(?,?)',(r,secret))
 return jsonify(room=r,token=secret)
@app.get('/api/state')
def state():
 import json
 with db() as c: row=c.execute('SELECT queue,current FROM rooms WHERE id=?',(request.args.get('room'),)).fetchone()
 return jsonify(queue=json.loads(row[0]),current=row[1]) if row else (jsonify(error='ไม่พบห้อง'),404)
@app.post('/api/action')
def action():
 import json
 d=request.json; r=d.get('room'); act=d.get('action')
 with db() as c:
  c.execute('BEGIN IMMEDIATE')
  row=c.execute('SELECT * FROM rooms WHERE id=?',(r,)).fetchone()
  if not row:return jsonify(error='ไม่พบห้อง'),404
  q=json.loads(row['queue']); cur=row['current']
  if act=='add':
   v=video(d.get('url',''))
   if not v:return jsonify(error='ลิงก์ YouTube ไม่ถูกต้อง'),400
   if len(q)>=300:return jsonify(error='คิวเต็ม'),400
   q.append(v)
   if not cur:cur=q.pop(0)
  elif act=='next':
   if d.get('token')!=row['secret']:return jsonify(error='เฉพาะเจ้าของห้อง'),403
   cur=q.pop(0) if q else ''
  elif act=='remove':
   if d.get('token')!=row['secret']:return jsonify(error='เฉพาะเจ้าของห้อง'),403
   i=int(d.get('index',-1))
   if 0<=i<len(q):q.pop(i)
  else:return jsonify(error='คำสั่งไม่ถูกต้อง'),400
  c.execute('UPDATE rooms SET queue=?,current=? WHERE id=?',(json.dumps(q),cur,r))
 return jsonify(ok=True)
@app.get('/qr')
def qr():
 url=request.host_url+'?room='+request.args.get('room','')
 img=qrcode.make(url); b=io.BytesIO(); img.save(b,format='PNG'); b.seek(0)
 return send_file(b,mimetype='image/png')
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.environ.get('PORT',8080)))
