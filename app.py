#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
رفيق البكالوريا v5 - تطبيق ويب في ملف واحد (Python 3 stdlib فقط، من غير إنترنت)
تشغيل:  python app.py   ثم افتح  http://127.0.0.1:8080
"""
import base64
import datetime
import errno
import gzip
import hashlib
import hmac
import json
import math
import os
import re
import secrets
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import html as _html
import urllib.error
import urllib.request
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlparse, quote, unquote

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.environ.get("DATA_DIR", "").strip()
if not DATA_DIR and os.path.isdir("/data") and os.access("/data", os.W_OK):
    DATA_DIR = "/data"   # الافتراضي على السيرفر (Railway volume)
if DATA_DIR:
    try:
        os.makedirs(os.path.join(DATA_DIR, "music"), exist_ok=True)
    except OSError as _e:
        print("!! DATA_DIR not writable:", DATA_DIR, _e)
DB = os.path.join(DATA_DIR, "bac_app.db") if DATA_DIR else os.environ.get("APP_DB", os.path.join(HERE, "bac_app.db"))

APP_VERSION = "3.8.1"
EXP_DAYS = 60          # كام يوم مصاريف بيبعتهم /api/boot (الباقي بيتطلب لما يتحتاج)

ICON192 = 'iVBORw0KGgoAAAANSUhEUgAAAMAAAADACAYAAABS3GwHAAADdklEQVR42u3dMVJqSxSGUTlFQBFZwHCcg7mBU3AsTMHAnDk4HaoMzTDWKkss6Kb3+ddKn+8G3ftjHy7qXaw3u9MdhJocAQIAAYAAQAAgABAACAAEAAIAAYAAQAAgABAACAAEAAIAAYAAQAAgABAACAAEAAIAAYAAQAAgABAA9LF0BG2tDvuL/v/PxxeH2NDCP5AxxqALQwAGXhACMPRiEIDBF4IADL0YBGDwhSAAgy8EARh8ITQwGX6bzwZw6YRug8nwk3w2MRvA4NsGsRvA8Duz2AAMv7OLfAQy+B6JYjeA4XemsQEYfmcbG4Dhd8axARh+Zx0bgOF35rEBGH5nHxuA4XcHHoHgAmU/CLvFK8/x4an8hW/f35r8uVU/KJsMP8l3Mjloku/GewCilQrAq787ig3A8IvAIxAkBuDV3xaIDcDwi8AjECQG4NXfFrABIDEAr/62gA0AiQF49bcFbAAQALQ13D+UPffHn1Y/kFLlMWi0H5yxAfAI5NWf1Du2AbABQABWI4F3bQNgA4AAQACeCcm6cxsAGwAEAAKALEtH0FfrX7Ge/N2mJTeAvwHKNcLdewTCBgABgABAACAAEAAIAAQAAgABgABAACAAqMzPA3Tm+/VtgG9G+3XZZN29RyBsABAACAAEAAJI+9sAMu/cBiCaD8Jm7Pjx+ut/294/OyAB5A3+z69JD2GYRyDvA/oN/yVfP7e79h4gePhvGYEAGGL40yMYKgCPQbcd3h4RjHbHNgDeBNsCXv17bIER79YGwAYAAXgMIvBObQBsAK8YpN6lDYAN4JWjrmt/M9u1/7zR79AGwAawBWyBxFf/MhtABO2HN3H4PQKJoMnwewSyBcpE0GL4K91VqQ0ggvOH+q/BPudrEu7IzwTbBtHKvQewBdxN/JtgEbiTa1msN7tT1UNfHfYmz/DnbQAQgEchd2ADiMDZewQSgTP3HkAEzjr+TbAInHF0ACJwtvEBiMCZ/kfpD8LO4cMygx+3AWwDZycAETgzj0AeiQy+DWAbOBsbwDYw+DaAi3cGNoBtYPAFEBuCwRdAZAgGXwBxMRh6AUSGYPAFEBeDoRdAVBAGXgARYRh0AUAzfi8QAgABgABAACAAEAAIAAQAAgABgABAACAAEAAIAAQAAgABgABAACAAEAAIAAQAAgABgABAACAAEAB08gU3+zT+W4J+YQAAAABJRU5ErkJggg=='
ICON512 = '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'

MANIFEST = json.dumps({
    "name": "F\u00f8x & \u011eok\u025br", "short_name": "F\u00f8x & \u011eok\u025br",
    "description": "\u0645\u0630\u0627\u0643\u0631\u0629 \u0648\u0645\u0635\u0631\u0648\u0641 \u0648\u0623\u0630\u0643\u0627\u0631 \u0648\u0643\u0648\u064a\u0632",
    "start_url": "/", "scope": "/", "display": "standalone",
    "orientation": "portrait", "lang": "ar", "dir": "rtl",
    "background_color": "#100c0a", "theme_color": "#100c0a",
    "id": "/", "categories": ["education", "productivity"],
    "shortcuts": [
        {"name": "مذاكرة", "url": "/?tab=study"},
        {"name": "مصروفك", "url": "/?tab=money"},
        {"name": "موسيقى", "url": "/?tab=music"},
        {"name": "ملاحظاتي", "url": "/?tab=notes"},
    ],
    "icons": [
        {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
    ],
}, ensure_ascii=False)

SW = """
const V='__V__';
const PRE=__PRE__;
const AU='fox-audio-1';
const AUMAX=45;
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(PRE.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V&&x!==AU).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
function auSay(m){try{self.clients.matchAll({includeUncontrolled:true}).then(function(cs){cs.forEach(function(c){c.postMessage(m)})})}catch(e){}}
async function auTrim(c){
 try{const ks=await c.keys();if(ks.length<=AUMAX)return;
  const rm=ks.slice(0,ks.length-AUMAX);for(let i=0;i<rm.length;i++)await c.delete(rm[i])}catch(e){}
}
function auFull(buf,ct){
 return new Response(buf,{status:200,headers:{'Content-Type':ct,'Content-Length':String(buf.byteLength),'Accept-Ranges':'bytes'}})
}
async function auRange(req,res){
 const buf=await res.arrayBuffer(),total=buf.byteLength;
 const ct=res.headers.get('content-type')||'audio/mpeg';
 const rh=req.headers.get('range');
 if(!rh||!total)return auFull(buf,ct);
 const m=/bytes=(\\d*)-(\\d*)/.exec(rh);
 let st=0,en=total-1;
 if(m){if(m[1])st=parseInt(m[1],10);if(m[2])en=parseInt(m[2],10)}
 if(!(en>=st)||st>=total)return auFull(buf,ct);
 en=Math.min(en,total-1);
 const part=buf.slice(st,en+1);
 return new Response(part,{status:206,statusText:'Partial Content',headers:{'Content-Type':ct,'Content-Length':String(part.byteLength),'Content-Range':'bytes '+st+'-'+en+'/'+total,'Accept-Ranges':'bytes'}})
}
async function auFetch(req,u){
 const key=u.pathname+u.search;
 const c=await caches.open(AU);
 const hit=await c.match(key);
 if(hit){try{return await auRange(req,hit)}catch(e){}}
 try{
  const full=await fetch(key,{cache:'no-store',credentials:'same-origin'});
  if(full.ok&&full.status===200&&full.body){
   const ct=full.headers.get('content-type')||'audio/mpeg';
   const cl=full.headers.get('content-length')||'';
   const te=full.body.tee();
   c.put(key,new Response(te[1],{status:200,headers:{'Content-Type':ct,'Content-Length':cl}})).then(function(){auTrim(c)}).catch(function(){});
   auSay({type:'song-saved',url:key});
   return await auRange(req,new Response(te[0],{status:200,headers:{'Content-Type':ct,'Content-Length':cl}}));
  }
  return full;
 }catch(e){return new Response('',{status:504,statusText:'offline'})}
}
self.addEventListener('message',e=>{
 const d=e.data||{};
 if(d.type==='SKIP_WAITING'){self.skipWaiting();return}
 if(d.type==='CACHE_SONGS'&&d.urls&&d.urls.length){
  e.waitUntil((async()=>{
   const c=await caches.open(AU);const n=d.urls.length;let i=0;
   for(let k=0;k<n;k++){
    const u=d.urls[k];i++;
    try{ if(!(await c.match(u))){ const r=await fetch(u,{cache:'no-store',credentials:'same-origin'});
      if(r.ok&&r.status===200) await c.put(u,r) } }catch(err){}
    auSay({type:'song-progress',done:i,total:n});
   }
   await auTrim(c);auSay({type:'songs-done',total:n});
  })());
 }
});
self.addEventListener('fetch',e=>{
 const r=e.request;
 if(r.method!=='GET')return;
 const u=new URL(r.url);
 if(u.origin!==location.origin)return;
 if(u.pathname.indexOf('/api/music/file/')===0){e.respondWith(auFetch(r,u));return}
 if(u.pathname.startsWith('/api/')||u.pathname==='/sw.js')return;
 if(r.mode==='navigate'){
  if(u.pathname==='/'||u.pathname==='/index.html')e.respondWith(caches.match('/').then(c=>c||fetch(r)));
  return;
 }
 if(u.pathname.startsWith('/a/')){
  e.respondWith(caches.match(r).then(c=>c||fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(x=>x.put(r,cp))}return res})));
  return;
 }
 e.respondWith(caches.open(V).then(async c=>{
  const m=await c.match(r);
  const net=fetch(r).then(res=>{if(res.ok&&res.type==='basic')c.put(r,res.clone());return res}).catch(()=>m);
  return m||net}));
});
"""
ITERS = 120_000
SESSION_DAYS = 30
USER_RE = re.compile(r"^[\w.\-]{3,32}$")
KEY_RE = re.compile(r"^[A-Za-z0-9_\-]{1,60}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
FAILS = {}
_RL = {}
_RL_LOCK = threading.Lock()


def rate_ok(key, limit, window):
    """محدد بسيط لمعدل الطلبات (في الذاكرة بس)."""
    now = time.time()
    with _RL_LOCK:
        arr = [t for t in _RL.get(key, ()) if now - t < window]
        ok = len(arr) < limit
        if ok:
            arr.append(now)
        _RL[key] = arr
        if len(_RL) > 4000:
            for k in list(_RL)[:1500]:
                _RL.pop(k, None)
        return ok

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL UNIQUE COLLATE NOCASE,
  display_name TEXT NOT NULL,
  salt TEXT NOT NULL, pw_hash TEXT NOT NULL, iters INTEGER NOT NULL,
  created TEXT NOT NULL DEFAULT (datetime('now')));
CREATE TABLE IF NOT EXISTS user_avatars(
  user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  mime TEXT NOT NULL, data BLOB NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(
  token_hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS upload_codes(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL,
  code TEXT NOT NULL UNIQUE,
  exp INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS user_settings(
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  k TEXT NOT NULL, v TEXT NOT NULL DEFAULT '',
  PRIMARY KEY(user_id,k));
CREATE TABLE IF NOT EXISTS lessons(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  subject TEXT NOT NULL, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0, due TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS expenses(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  amount REAL NOT NULL, cat TEXT NOT NULL DEFAULT 'أخرى', note TEXT NOT NULL DEFAULT '', at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS places(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name TEXT NOT NULL, cat TEXT NOT NULL DEFAULT 'أخرى', phone TEXT NOT NULL DEFAULT '',
  note TEXT NOT NULL DEFAULT '', rating INTEGER NOT NULL DEFAULT 5);
CREATE TABLE IF NOT EXISTS quiz_q(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
  subject TEXT NOT NULL, q TEXT NOT NULL, a TEXT NOT NULL, b TEXT NOT NULL, c TEXT NOT NULL, d TEXT NOT NULL,
  correct INTEGER NOT NULL, level INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS exams(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  subject TEXT NOT NULL, at TEXT NOT NULL,
  created TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE INDEX IF NOT EXISTS ix_ex_user ON exams(user_id,at);
CREATE TABLE IF NOT EXISTS mistakes(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  qid INTEGER NOT NULL DEFAULT 0,
  subject TEXT NOT NULL DEFAULT '', q TEXT NOT NULL,
  a TEXT NOT NULL DEFAULT '', b TEXT NOT NULL DEFAULT '', c TEXT NOT NULL DEFAULT '', d TEXT NOT NULL DEFAULT '',
  correct INTEGER NOT NULL DEFAULT 0, box INTEGER NOT NULL DEFAULT 0,
  wrong INTEGER NOT NULL DEFAULT 1, right INTEGER NOT NULL DEFAULT 0,
  due TEXT NOT NULL DEFAULT '', created TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE INDEX IF NOT EXISTS ix_mk_user ON mistakes(user_id,due);
CREATE INDEX IF NOT EXISTS ix_mk_q ON mistakes(user_id,qid);
CREATE TABLE IF NOT EXISTS scores(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  score INTEGER NOT NULL DEFAULT 0, correct INTEGER NOT NULL DEFAULT 0, total INTEGER NOT NULL DEFAULT 0,
  at TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS ix_sess_user ON sessions(user_id);
CREATE INDEX IF NOT EXISTS ix_les_user ON lessons(user_id);
CREATE INDEX IF NOT EXISTS ix_exp_user ON expenses(user_id,at);
CREATE INDEX IF NOT EXISTS ix_pl_user ON places(user_id);
CREATE INDEX IF NOT EXISTS ix_q_user ON quiz_q(user_id);
CREATE INDEX IF NOT EXISTS ix_sc_user ON scores(user_id);
CREATE INDEX IF NOT EXISTS ix_sc_score ON scores(score DESC);
CREATE TABLE IF NOT EXISTS tasks(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0,
  at TEXT NOT NULL DEFAULT '', pri INTEGER NOT NULL DEFAULT 2);
CREATE INDEX IF NOT EXISTS ix_task_user ON tasks(user_id, at);
CREATE TABLE IF NOT EXISTS notes(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  text TEXT NOT NULL,
  created TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE INDEX IF NOT EXISTS ix_nt_user ON notes(user_id,id DESC);
CREATE TABLE IF NOT EXISTS music(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  title TEXT NOT NULL, artist TEXT NOT NULL DEFAULT '',
  fname TEXT NOT NULL, size INTEGER NOT NULL DEFAULT 0,
  created TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE INDEX IF NOT EXISTS ix_mu_user ON music(user_id,id DESC);
CREATE TABLE IF NOT EXISTS playlists(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  created TEXT NOT NULL DEFAULT (datetime('now','localtime')));
CREATE INDEX IF NOT EXISTS ix_mpl_user ON playlists(user_id,id);
CREATE TABLE IF NOT EXISTS playlist_songs(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  pl_id INTEGER NOT NULL REFERENCES playlists(id) ON DELETE CASCADE,
  song_id INTEGER NOT NULL REFERENCES music(id) ON DELETE CASCADE,
  pos INTEGER NOT NULL DEFAULT 0,
  UNIQUE(pl_id,song_id));
CREATE INDEX IF NOT EXISTS ix_mps_pl ON playlist_songs(pl_id,pos);
"""

# (subject, q, a, b, c, d, correct_index, level)  - أسئلة عامة مشتركة بين كل المستخدمين
SEED_Q = [
    ("عربي", "ما إعراب كلمة «محمدٌ» في جملة: جاء محمدٌ؟", "فاعل", "مفعول به", "مبتدأ", "خبر", 0, 1),
    ("عربي", "أي الكلمات التالية جمع تكسير؟", "مسلمون", "رجال", "معلمات", "كاتبان", 1, 2),
    ("إنجليزي", "She ___ to school every day.", "go", "goes", "going", "gone", 1, 1),
    ("إنجليزي", "The opposite of «ancient» is:", "old", "modern", "huge", "weak", 1, 1),
    ("إنجليزي", "If I ___ rich, I would travel the world.", "am", "was", "were", "be", 2, 2),
    ("تاريخ", "من هو مؤسس الدولة المصرية الحديثة؟", "محمد علي باشا", "إبراهيم باشا", "الخديو إسماعيل", "سعد زغلول", 0, 1),
    ("تاريخ", "في أي عام قامت ثورة 23 يوليو؟", "1948", "1952", "1956", "1967", 1, 1),
    ("جغرافيا", "ما عاصمة السودان؟", "جوبا", "أسمرة", "الخرطوم", "نيالا", 2, 1),
    ("كيمياء", "الرمز الكيميائي لعنصر الصوديوم؟", "S", "So", "N", "Na", 3, 1),
    ("فيزياء", "وحدة قياس القوة في النظام الدولي؟", "جول", "نيوتن", "واط", "باسكال", 1, 1),
    ("فيزياء", "سرعة الضوء في الفراغ تقريبًا؟", "3×10^8 م/ث", "3×10^6 م/ث", "3×10^5 م/ث", "3×10^10 م/ث", 0, 2),
    ("أحياء", "العضية المسؤولة عن إنتاج الطاقة في الخلية؟", "الريبوسوم", "الميتوكوندريا", "النواة", "جهاز جولجي", 1, 1),
]

# ---------------------------------------------------------------- تحقق من المدخلات
def f_text(maxlen, minlen=0):
    def f(v):
        v = str(v if v is not None else "").strip()
        if len(v) < minlen:
            raise ValueError("في حقل ناقص")
        if len(v) > maxlen:
            raise ValueError("النص طويل قوي")
        return v
    return f


def f_int(lo, hi):
    def f(v):
        if isinstance(v, bool):
            v = int(v)
        v = int(v)
        if not lo <= v <= hi:
            raise ValueError("قيمة غير صحيحة")
        return v
    return f


def f_float(lo, hi):
    def f(v):
        v = float(v)
        if not math.isfinite(v) or not lo <= v <= hi:
            raise ValueError("قيمة غير صحيحة")
        return round(v, 2)
    return f


def f_date(optional):
    def f(v):
        v = str(v or "").strip()
        if not v and optional:
            return ""
        if not DATE_RE.match(v):
            raise ValueError("تاريخ غير صحيح")
        datetime.date.fromisoformat(v)
        return v
    return f


COLS = {
    "lessons": {"subject": f_text(60, 1), "title": f_text(200, 1), "done": f_int(0, 1), "due": f_date(True),
                "rev": f_int(0, 9), "nextrev": f_date(True)},
    "expenses": {"amount": f_float(0.01, 1e9), "cat": f_text(30), "note": f_text(200), "at": f_date(False)},
    "tasks": {"title": f_text(200, 1), "done": f_int(0, 1), "at": f_date(False), "pri": f_int(1, 3)},
    "places": {"name": f_text(100, 1), "cat": f_text(30), "phone": f_text(30), "note": f_text(300), "rating": f_int(1, 5)},
    "quiz_q": {"subject": f_text(60, 1), "q": f_text(300, 1), "a": f_text(150, 1), "b": f_text(150, 1),
               "c": f_text(150, 1), "d": f_text(150, 1), "correct": f_int(0, 3), "level": f_int(1, 3)},
    "scores": {"score": f_int(0, 100000), "correct": f_int(0, 100), "total": f_int(1, 100), "at": f_date(False)},
    "exams": {"subject": f_text(60, 1), "at": f_date(False)},
    "mistakes": {"qid": f_int(0, 10 ** 9), "subject": f_text(60), "q": f_text(300, 1),
                 "a": f_text(150), "b": f_text(150), "c": f_text(150), "d": f_text(150),
                 "correct": f_int(0, 3), "box": f_int(0, 9), "wrong": f_int(0, 100000),
                 "right": f_int(0, 100000), "due": f_date(True)},
}
REQ = {
    "lessons": {"subject", "title"}, "expenses": {"amount"}, "places": {"name"},
    "quiz_q": {"subject", "q", "a", "b", "c", "d", "correct"}, "scores": {"score", "total"},
    "tasks": {"title"}, "mistakes": {"q"}, "exams": {"subject", "at"},
}
ORDER = {
    "lessons": "done ASC, CASE WHEN due='' THEN 1 ELSE 0 END, due ASC, id DESC",
    "expenses": "at DESC, id DESC", "places": "id DESC", "quiz_q": "id DESC", "scores": "id DESC",
    "tasks": "done ASC, pri DESC, id DESC",
    "mistakes": "due ASC, id DESC",
    "exams": "at ASC, id ASC",
}


def defaults(table):
    today = datetime.date.today().isoformat()
    return {
        "lessons": {"done": 0, "due": "", "rev": 0, "nextrev": ""},
        "expenses": {"cat": "أخرى", "note": "", "at": today},
        "places": {"cat": "أخرى", "phone": "", "note": "", "rating": 5},
        "quiz_q": {"level": 1},
        "scores": {"correct": 0, "at": today},
        "tasks": {"done": 0, "at": today, "pri": 2},
        "mistakes": {"qid": 0, "subject": "", "a": "", "b": "", "c": "", "d": "",
                     "correct": 0, "box": 0, "wrong": 1, "right": 0, "due": today},
        "exams": {"at": today},
    }[table]


def clean(table, data, partial=False):
    if not isinstance(data, dict):
        raise ValueError("بيانات غير صحيحة")
    out = {}
    for col, fn in COLS[table].items():
        if col in data:
            out[col] = fn(data[col])
    if not partial:
        if REQ[table] - set(out):
            raise ValueError("في حقل ناقص")
        for k, v in defaults(table).items():
            out.setdefault(k, v)
        if table == "scores" and out["correct"] > out["total"]:
            raise ValueError("نتيجة غير صحيحة")
    if not out:
        raise ValueError("مفيش بيانات")
    return out


# ---------------------------------------------------------------- الباسورد والجلسات
def hash_pw(pw, salt=None, iters=ITERS):
    salt = salt or secrets.token_bytes(16)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), salt, iters)
    return base64.b64encode(salt).decode(), base64.b64encode(h).decode(), iters


def check_pw(pw, salt_b64, hash_b64, iters):
    h = hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), base64.b64decode(salt_b64), int(iters))
    return hmac.compare_digest(h, base64.b64decode(hash_b64))


DUMMY = hash_pw("dummy-password")


def fetch_json(url, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (RafiqApp)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def db():
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA busy_timeout=10000")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute("PRAGMA foreign_keys=ON")
    con.execute("PRAGMA temp_store=MEMORY")
    con.execute("PRAGMA cache_size=-8000")
    con.execute("PRAGMA mmap_size=33554432")
    con.execute("PRAGMA journal_size_limit=4194304")
    con.execute("PRAGMA wal_autocheckpoint=400")
    return con


SCHEMA_VERSION = 9


def migrate(con):
    """ترقية هادية لقاعدة البيانات القديمة (من غير ما تضيع أي داتا)."""
    v = con.execute("PRAGMA user_version").fetchone()[0]
    if v >= SCHEMA_VERSION:
        return
    con.executescript("""
        CREATE INDEX IF NOT EXISTS ix_les_due ON lessons(user_id,done,due);
        CREATE INDEX IF NOT EXISTS ix_mps_song ON playlist_songs(song_id);
        CREATE INDEX IF NOT EXISTS ix_sess_exp ON sessions(expires);
        DELETE FROM playlist_songs WHERE song_id NOT IN (SELECT id FROM music);
        DELETE FROM playlist_songs WHERE pl_id NOT IN (SELECT id FROM playlists);
        DELETE FROM sessions WHERE expires < strftime('%s','now');
        CREATE INDEX IF NOT EXISTS ix_mps_user ON playlist_songs(user_id,song_id);
        CREATE INDEX IF NOT EXISTS ix_q_subj ON quiz_q(user_id,subject);
        CREATE INDEX IF NOT EXISTS ix_task_done ON tasks(user_id,done,at);
        CREATE INDEX IF NOT EXISTS ix_mu_fname ON music(fname);
        CREATE INDEX IF NOT EXISTS ix_sc_user_score ON scores(user_id,score DESC);
        ANALYZE;
    """)
    try:
        con.execute("CREATE UNIQUE INDEX IF NOT EXISTS ux_pl_name ON playlists(user_id,name)")
    except sqlite3.IntegrityError:
        pass  # لو فيه ليستات مكررة قديمة سيبها زي ما هي
    lcols = {r[1] for r in con.execute("PRAGMA table_info(lessons)")}
    for cname, ddl in (("rev", "INTEGER NOT NULL DEFAULT 0"), ("nextrev", "TEXT NOT NULL DEFAULT ''")):
        if cname not in lcols:
            con.execute("ALTER TABLE lessons ADD COLUMN %s %s" % (cname, ddl))
    ncols = {r[1] for r in con.execute("PRAGMA table_info(notes)")}
    if "lesson" not in ncols:
        con.execute("ALTER TABLE notes ADD COLUMN lesson INTEGER NOT NULL DEFAULT 0")
    ucols = {r[1] for r in con.execute("PRAGMA table_info(users)")}
    for cname, ddl in (("phone", "TEXT NOT NULL DEFAULT ''"), ("email", "TEXT NOT NULL DEFAULT ''"),
                       ("bio", "TEXT NOT NULL DEFAULT ''"), ("avatar_ver", "INTEGER NOT NULL DEFAULT 0")):
        if cname not in ucols:
            con.execute("ALTER TABLE users ADD COLUMN %s %s" % (cname, ddl))
    con.execute("PRAGMA user_version=%d" % SCHEMA_VERSION)


# >>> curriculum_quiz >>>
_CQ_ROWS = [{'id': -1,
  'subject': 'عربي - العلم والضمير',
  'q': 'ما نوع النص في درس «العلم بين القانون والضمير»؟',
  'a': 'نص قصصي',
  'b': 'نص نثري أدبي',
  'c': 'نص شعري',
  'd': 'نص معلوماتي',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -2,
  'subject': 'عربي - العلم والضمير',
  'q': 'ما القضية الأساسية التي يعالجها درس «العلم بين القانون والضمير»؟',
  'a': 'تاريخ الاختراعات العلمية في أوروبا فقط',
  'b': 'قواعد الإعراب في اللغة العربية',
  'c': 'جغرافيا مصر وتوزيع السكان',
  'd': 'العلاقة بين العلم والقانون والضمير في حياة الإنسان',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -3,
  'subject': 'عربي - العلم والضمير',
  'q': 'من مؤلف نص «الخلق جوهر الفضيلة»؟',
  'a': 'إيليا أبو ماضي',
  'b': 'مصطفى لطفي المنفلوطي',
  'c': 'زكي نجيب محمود',
  'd': 'أحمد أمين',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -4,
  'subject': 'عربي - العلم والضمير',
  'q': 'ما الفكرة الرئيسة في نص «الخلق جوهر الفضيلة» للمنفلوطي؟',
  'a': 'الخلق التزام ظاهري بالسلوك الذي يقبله المجتمع',
  'b': 'الخلق أداء للواجب بدافع داخلي صادق لا خوفًا من عقاب',
  'c': 'الخلق مجموعة من العادات التي لا صلة لها بالضمير',
  'd': 'الخلق خوف من القانون وعقابه فقط',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -5,
  'subject': 'عربي - العلم والضمير',
  'q': 'من أي منظور ينظر الكاتب إلى موضوع الخلق في درس «الخلق جوهر الفضيلة»؟',
  'a': 'منظور قانوني تنظيمي',
  'b': 'منظور سياسي',
  'c': 'منظور اقتصادي',
  'd': 'منظور أخلاقي وجداني',
  'correct': 3,
  'level': 3,
  'own': False},
 {'id': -6,
  'subject': 'عربي - العلم والضمير',
  'q': 'من قائل قصيدة «العلم نور»؟',
  'a': 'زهير بن أبي سلمى',
  'b': 'أحمد شوقي',
  'c': 'إيليا أبو ماضي',
  'd': 'معروف الرصافي',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -7,
  'subject': 'عربي - العلم والضمير',
  'q': 'يدور النص الشعري «العلم نور» حول:',
  'a': 'الحنين إلى الأوطان البعيدة',
  'b': 'الفخر بالقبيلة والأنساب',
  'c': 'قيمة العلم وأثره في رقي الإنسان والأمم',
  'd': 'وصف الطبيعة في الريف المصري',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -8,
  'subject': 'عربي - سلطان الكلمة الرقمية',
  'q': 'ما نوع النص في درس «التقنية وصناعة الرأي العام»؟',
  'a': 'نص شعري',
  'b': 'نص نثري أدبي',
  'c': 'نص مسرحي',
  'd': 'نص معلوماتي',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -9,
  'subject': 'عربي - سلطان الكلمة الرقمية',
  'q': 'يتناول درس «التقنية وصناعة الرأي العام» أثر التقنية ووسائل التواصل في:',
  'a': 'تطوير الزراعة والري',
  'b': 'تعلم اللغات الأجنبية',
  'c': 'صناعة السيارات',
  'd': 'تشكيل الرأي العام وتوجيهه',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -10,
  'subject': 'عربي - سلطان الكلمة الرقمية',
  'q': 'من مؤلف نص «بين الذوق والعقل»؟',
  'a': 'محمود حسن إسماعيل',
  'b': 'زكي نجيب محمود',
  'c': 'المنفلوطي',
  'd': 'أحمد أمين',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -11,
  'subject': 'عربي - سلطان الكلمة الرقمية',
  'q': 'يعالج نص «بين الذوق والعقل» لدى أحمد أمين:',
  'a': 'قواعد الإملاء والترقيم',
  'b': 'أثر الهجرة في الشعر المهجري',
  'c': 'الموازنة بين دور العقل ودور الذوق في حياة الإنسان',
  'd': 'تاريخ الأدب العربي في العصر الجاهلي',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -12,
  'subject': 'عربي - سلطان الكلمة الرقمية',
  'q': 'من قائل النص الشعري «أثر الكلمة وحفظ اللسان»؟',
  'a': 'إيليا أبو ماضي',
  'b': 'أحمد شوقي',
  'c': 'معروف الرصافي',
  'd': 'صالح بن عبد القدوس',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -13,
  'subject': 'عربي - سلطان الكلمة الرقمية',
  'q': 'يؤكد الشاعر في «أثر الكلمة وحفظ اللسان» أن الكلمة:',
  'a': 'فعل له أثر باقٍ، وليست مجرد صوت يُقال',
  'b': 'لا قيمة لها في العلاقات الإنسانية',
  'c': 'أداة للعب فقط',
  'd': 'صوت يزول بمجرد النطق به',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -14,
  'subject': 'عربي - الإنسان وكرامته',
  'q': 'ما نوع النص في درس «حقوق الإنسان بين العالمية والخصوصية»؟',
  'a': 'نص قصصي',
  'b': 'نص نثري أدبي',
  'c': 'نص معلوماتي',
  'd': 'نص شعري',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -15,
  'subject': 'عربي - الإنسان وكرامته',
  'q': 'القضية التي يطرحها الدرس هي:',
  'a': 'تاريخ الحروب الصليبية',
  'b': 'التوازن بين عالمية حقوق الإنسان وخصوصية الثقافات',
  'c': 'شروط الإعراب والبناء',
  'd': 'تنظيم الوقت للمذاكرة',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -16,
  'subject': 'عربي - الإنسان وكرامته',
  'q': 'يدور درس «الحرية الفكرية» حول:',
  'a': 'حرية التجارة والأسواق',
  'b': 'حرية التفكير وحدودها ومسؤولية صاحبها',
  'c': 'الحريات الرياضية',
  'd': 'حرية السفر بين الدول',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -17,
  'subject': 'عربي - الإنسان وكرامته',
  'q': 'أي العبارات تعبّر عن الحرية الفكرية المسؤولة كما يقررها الدرس؟',
  'a': 'حرية في الماضي فقط ولا وجود لها اليوم',
  'b': 'حرية مقيدة بالمسؤولية واحترام حقوق الآخرين',
  'c': 'حرية بلا أي قيود أو مسؤولية',
  'd': 'حرية تخص فئة واحدة من الناس',
  'correct': 1,
  'level': 3,
  'own': False},
 {'id': -18,
  'subject': 'عربي - الإنسان وكرامته',
  'q': 'من قائل النص الشعري «يا أخي الإنسان»؟',
  'a': 'إيليا أبو ماضي',
  'b': 'صالح بن عبد القدوس',
  'c': 'معروف الرصافي',
  'd': 'أحمد شوقي',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -19,
  'subject': 'عربي - الإنسان وكرامته',
  'q': 'يدعو الشاعر في «يا أخي الإنسان» إلى:',
  'a': 'الانعزال عن الناس',
  'b': 'قيم إنسانية واسعة من المحبة والتسامح بين الناس',
  'c': 'الانتقام من المخالف',
  'd': 'التفاخر بالمال والمكانة',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -20,
  'subject': 'عربي - بناء الوعي',
  'q': 'ما نوع النص في درس «المرأة وبناء الدولة الحديثة»؟',
  'a': 'نص نثري أدبي',
  'b': 'نص مسرحي',
  'c': 'نص معلوماتي',
  'd': 'نص شعري',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -21,
  'subject': 'عربي - بناء الوعي',
  'q': 'يبرز الدرس دور المرأة في:',
  'a': 'بناء الدولة الحديثة والمشاركة في نهضتها',
  'b': 'الاقتصار على العمل المنزلي',
  'c': 'الأعمال الترفيهية فقط',
  'd': 'الابتعاد عن التعليم',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -22,
  'subject': 'عربي - بناء الوعي',
  'q': 'من مؤلفة النص في درس «مصر الحقيقة والمرأة المصرية»؟',
  'a': 'أحمد أمين',
  'b': 'لمي زيادة',
  'c': 'باحثة البادية',
  'd': 'زكي نجيب محمود',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -23,
  'subject': 'عربي - بناء الوعي',
  'q': 'يتناول النص قضية المرأة المصرية من خلال:',
  'a': 'وصف رحلة سياحية في مصر',
  'b': 'حديث الكاتبة عن باحثة البادية ودورها في قضية المرأة',
  'c': 'شرح قواعد النحو',
  'd': 'تحليل قصيدة جاهلية',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -24,
  'subject': 'عربي - بناء الوعي',
  'q': 'من قائل قصيدة «أهواك يا وطني»؟',
  'a': 'معروف الرصافي',
  'b': 'إيليا أبو ماضي',
  'c': 'أحمد شوقي',
  'd': 'محمود حسن إسماعيل',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -25,
  'subject': 'عربي - بناء الوعي',
  'q': 'يعبّر النص عن:',
  'a': 'حب الوطن والارتباط به والعمل من أجل رفعته',
  'b': 'الحنين إلى بلد أجنبي',
  'c': 'الانفصال عن قضايا الوطن',
  'd': 'الرغبة في الهجرة',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -26,
  'subject': 'عربي - فن التفاوض والقيادة',
  'q': 'ما نوع النص في درس «التفاوض… إستراتيجية القيادة الواعية»؟',
  'a': 'نص معلوماتي',
  'b': 'نص شعري',
  'c': 'نص نثري أدبي',
  'd': 'نص قصصي',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -27,
  'subject': 'عربي - فن التفاوض والقيادة',
  'q': 'يقدّم الدرس التفاوض بوصفه:',
  'a': 'أسلوبًا للتهرب من المسؤولية',
  'b': 'مهارة واستراتيجية للقيادة الواعية',
  'c': 'نشاطًا ترفيهيًا',
  'd': 'وسيلة للصراع الدائم',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -28,
  'subject': 'عربي - فن التفاوض والقيادة',
  'q': 'النص في درس «القيادة أمانة وعدل» مستلهم من فكر:',
  'a': 'الجاحظ',
  'b': 'ابن سينا',
  'c': 'ابن خلدون',
  'd': 'المتنبي',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -29,
  'subject': 'عربي - فن التفاوض والقيادة',
  'q': 'يقرر الدرس أن القيادة:',
  'a': 'عمل إداري فقط',
  'b': 'حق مكتسب بلا واجبات',
  'c': 'منصب للتسلط',
  'd': 'أمانة وعدل ورعاية للإنسان',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -30,
  'subject': 'عربي - فن التفاوض والقيادة',
  'q': 'النص الشعري «دعوة إلى السلام» مأخوذ من معلقة:',
  'a': 'امرئ القيس',
  'b': 'عنترة بن شداد',
  'c': 'زهير بن أبي سلمى',
  'd': 'طرفة بن العبد',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -31,
  'subject': 'عربي - فن التفاوض والقيادة',
  'q': 'يدعو الشاعر في النص إلى:',
  'a': 'السلام ونبذ الحرب وويلاتها',
  'b': 'الابتعاد عن القبيلة',
  'c': 'الاستمرار في القتال',
  'd': 'التفاخر بالحرب',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -32,
  'subject': 'عربي - الثقافة أسلوب حياة',
  'q': 'ما نوع النص في درس «المثقف في العصر الرقمي»؟',
  'a': 'نص معلوماتي',
  'b': 'نص شعري',
  'c': 'نص نثري أدبي',
  'd': 'نص مسرحي',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -33,
  'subject': 'عربي - الثقافة أسلوب حياة',
  'q': 'يبحث الدرس في:',
  'a': 'دور المثقف ومسؤوليته في العصر الرقمي',
  'b': 'أسماء الكواكب',
  'c': 'تاريخ الطباعة في أوروبا',
  'd': 'قواعد كتابة الهمزة',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -34,
  'subject': 'عربي - الثقافة أسلوب حياة',
  'q': 'من مؤلف نص «الثقافة أداة للحياة»؟',
  'a': 'المنفلوطي',
  'b': 'زكي نجيب محمود',
  'c': 'أحمد أمين',
  'd': 'لمي زيادة',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -35,
  'subject': 'عربي - الثقافة أسلوب حياة',
  'q': 'يقرر الكاتب أن الثقافة:',
  'a': 'أداة عملية لفهم الحياة وتطويرها',
  'b': 'ترف لا صلة له بالواقع',
  'c': 'زينة ومظهر اجتماعي',
  'd': 'معلومات يحفظها الطالب للامتحان',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -36,
  'subject': 'عربي - الثقافة أسلوب حياة',
  'q': 'من قائل قصيدة «غربة وحنين»؟',
  'a': 'إيليا أبو ماضي',
  'b': 'معروف الرصافي',
  'c': 'أحمد شوقي',
  'd': 'محمود حسن إسماعيل',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -37,
  'subject': 'عربي - الثقافة أسلوب حياة',
  'q': 'تعبّر القصيدة عن:',
  'a': 'الشكوى من الفقر',
  'b': 'وصف الطبيعة الصحراوية',
  'c': 'الحنين إلى الوطن والبعاد عنه',
  'd': 'الفخر بالانتصارات',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -38,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'من أركان الدولة الأساسية التي يحددها الدرس؟',
  'a': 'الموقع الجغرافي وحده',
  'b': 'أرض وشعب وسلطة حاكمة',
  'c': 'اللغة والدين فقط',
  'd': 'الجيش والمال فقط',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -39,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'من العوامل التي أسهمت في استمرار الدولة المصرية عبر العصور:',
  'a': 'تعدد العواصم في كل عصر',
  'b': 'موقع مصر الجغرافي ووحدة نهر النيل',
  'c': 'غياب المؤسسات في مصر',
  'd': 'انعزال مصر عن جيرانها',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -40,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'ارتبط قيام الدولة المصرية القديمة بـ:',
  'a': 'الغزو الروماني لمصر',
  'b': 'بناء السد العالي',
  'c': 'نهر النيل وتوحيد القطرين',
  'd': 'اكتشاف البترول',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -41,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'من صور مقاومة المصريين للاحتلال في العصور القديمة:',
  'a': 'الانسحاب من الدلتا',
  'b': 'ترك المدن للغزاة',
  'c': 'طرد الهكسوس من مصر',
  'd': 'التحالف مع الهكسوس',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -42,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'من أبرز التحولات التي مرت بها مصر في العصر الوسيط:',
  'a': 'دخول الإسلام وانتشار اللغة العربية',
  'b': 'تأميم قناة السويس',
  'c': 'الاحتلال البريطاني لمصر',
  'd': 'بناء السد العالي',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -43,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'أسهمت مصر في العصر الوسيط في:',
  'a': 'الثورة الصناعية في أوروبا',
  'b': 'احتلال فرنسا للجزائر',
  'c': 'التصدي للحملات الصليبية والمغول',
  'd': 'اكتشاف الأمريكتين',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -44,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'تعد بداية تولي محمد علي حكم مصر عام 1805 نقطة تحول في:',
  'a': 'انتهاء الاحتلال البريطاني',
  'b': 'نهاية العصر الفرعوني',
  'c': 'بداية العصر الوسيط',
  'd': 'بناء الدولة الحديثة في مصر',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -45,
  'subject': 'تاريخ - مصر بين الماضي والحاضر',
  'q': 'من مظاهر التحول في مصر خلال العصر الحديث:',
  'a': 'الاعتماد على الزراعة فقط',
  'b': 'منع الاتصال بالعالم الخارجي',
  'c': 'إلغاء التعليم نهائيًا',
  'd': 'إنشاء الجيش النظامي والمدارس والمصانع',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -46, 'subject': 'تاريخ - تحولات القوة وبناء الوعي', 'q': 'بدأ الاحتلال البريطاني لمصر عام:', 'a': '1952م', 'b': '1919م', 'c': '1973م', 'd': '1882م', 'correct': 3, 'level': 1, 'own': False},
 {'id': -47,
  'subject': 'تاريخ - تحولات القوة وبناء الوعي',
  'q': 'من سياسات الاحتلال البريطاني في مصر:',
  'a': 'إلغاء الجيش المصري نهائيًا',
  'b': 'منح المصريين الاستقلال الكامل عام 1882م',
  'c': 'إخراج بريطانيا من مصر عام 1900م',
  'd': 'إعلان الحماية البريطانية على مصر عام 1914م',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -48,
  'subject': 'تاريخ - تحولات القوة وبناء الوعي',
  'q': 'من أبرز صور المقاومة الشعبية للاحتلال في مصر:',
  'a': 'ثورة 1919م',
  'b': 'معركة عين جالوت',
  'c': 'افتتاح جامعة القاهرة',
  'd': 'بناء قناة السويس',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -49,
  'subject': 'تاريخ - تحولات القوة وبناء الوعي',
  'q': 'من نتائج ثورة 1919م في مصر:',
  'a': 'إلغاء التعليم المدني',
  'b': 'توحيد مصر والسودان تحت حكم أجنبي مباشر',
  'c': 'تصاعد الحركة الوطنية وتشكيل الوفد المصري',
  'd': 'انتهاء الاحتلال فورًا عام 1919م',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -50, 'subject': 'تاريخ - تحولات القوة وبناء الوعي', 'q': 'قامت ثورة 23 يوليو عام:', 'a': '1952م', 'b': '1973م', 'c': '1948م', 'd': '1967م', 'correct': 0, 'level': 1, 'own': False},
 {'id': -51,
  'subject': 'تاريخ - تحولات القوة وبناء الوعي',
  'q': 'من أبرز إنجازات ثورة 23 يوليو:',
  'a': 'إلغاء الجيش المصري',
  'b': 'إعادة الحماية البريطانية',
  'c': 'تأميم قناة السويس عام 1956م والإصلاح الزراعي',
  'd': 'وقف التعليم العام',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -52,
  'subject': 'تاريخ - تحولات القوة وبناء الوعي',
  'q': 'يقصد بالاستعمار الجديد:',
  'a': 'السيطرة الاقتصادية والثقافية غير المباشرة',
  'b': 'الاحتلال العسكري المباشر فقط',
  'c': 'المساعدات الإنسانية بين الدول',
  'd': 'التبادل التجاري المتكافئ',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -53,
  'subject': 'تاريخ - تحولات القوة وبناء الوعي',
  'q': 'من أهم أدوات الحفاظ على الهوية الوطنية في مواجهة الاستعمار الجديد:',
  'a': 'إلغاء دراسة التاريخ',
  'b': 'الوعي والتعليم والتمسك باللغة والثقافة',
  'c': 'رفض كل وسائل التقنية',
  'd': 'الانقطاع عن العالم',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -54,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'من الدول العربية التي واجهت الاحتلال الفرنسي:',
  'a': 'السودان',
  'b': 'اليمن',
  'c': 'الصومال',
  'd': 'الجزائر',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -55,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'واجهت ليبيا الاحتلال الإيطالي بمقاومة وطنية ارتبطت بـ:',
  'a': 'جمال عبد الناصر',
  'b': 'عمر المختار',
  'c': 'أحمد عرابي',
  'd': 'سعد زغلول',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -56,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'من الدول العربية التي واجهت الاحتلال الإسباني في شمال المغرب:',
  'a': 'العراق',
  'b': 'المغرب',
  'c': 'لبنان',
  'd': 'الكويت',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -57,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'من أشكال مقاومة الاحتلال البريطاني في العالم العربي:',
  'a': 'الاعتماد على الاحتلال في إدارة البلاد',
  'b': 'الهجرة الجماعية وترك الأوطان',
  'c': 'الثورات الشعبية والمظاهرات والحركات الوطنية',
  'd': 'رفض التعليم',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -58,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'من مرتكزات الدور المصري إقليميًّا ودوليًّا:',
  'a': 'الانعزال السياسي',
  'b': 'البعد عن الممرات المائية',
  'c': 'الموقع الجغرافي والثقل السكاني والتاريخ الحضاري',
  'd': 'قلة عدد السكان',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -59,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'ارتبط الدور المصري بعد عام 1952م بدعم:',
  'a': 'الانعزال عن القضايا العربية',
  'b': 'الاحتلال البريطاني في المنطقة',
  'c': 'حركات التحرر الوطني وسياسة عدم الانحياز',
  'd': 'المعسكرات الاستعمارية',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -60,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'من أوجه الدعم المصري لحركات التحرر الوطني:',
  'a': 'الانسحاب من المنظمات الدولية',
  'b': 'الدعم السياسي والإعلامي والعسكري',
  'c': 'الدعم الاقتصادي للاحتلال',
  'd': 'إغلاق الحدود أمام الثوار',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -61,
  'subject': 'تاريخ - مصر وقضايا التحرر الوطني',
  'q': 'من صور الدعم المصري لحركات التحرر في إفريقيا والعالم العربي:',
  'a': 'تدريب الثوار ودعمهم إعلاميًّا وسياسيًّا',
  'b': 'فرض قيود على الطلاب الوافدين',
  'c': 'التحالف مع الدول الاستعمارية',
  'd': 'منع بث الإذاعة عن قضايا التحرر',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -62,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'من أسباب الحرب العالمية الأولى:',
  'a': 'اكتشاف قارة أستراليا',
  'b': 'توقيع معاهدة السلام عام 1919م',
  'c': 'التنافس الاستعماري وسباق التسلح والتحالفات',
  'd': 'اختراع الطائرة',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -63,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'بدأت الحرب العالمية الأولى عام:',
  'a': '1945م',
  'b': '1918م',
  'c': '1939م',
  'd': '1914م',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -64,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'انتهت الحرب العالمية الأولى عام:',
  'a': '1918م',
  'b': '1914م',
  'c': '1945م',
  'd': '1939م',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -65,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'من نتائج الحرب العالمية الأولى:',
  'a': 'انتهاء الاستعمار الأوروبي نهائيًا',
  'b': 'معاهدة فرساي وإعادة رسم خريطة أوروبا',
  'c': 'قيام الأمم المتحدة عام 1914م',
  'd': 'توحيد أوروبا في دولة واحدة',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -66,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'بدأت الحرب العالمية الثانية عام:',
  'a': '1914م',
  'b': '1918م',
  'c': '1945م',
  'd': '1939م',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -67,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'من أسباب قيام الحرب العالمية الثانية:',
  'a': 'توحيد ألمانيا مع فرنسا',
  'b': 'نجاح عصبة الأمم في حفظ السلام',
  'c': 'سياسات التوسع النازية والفاشية وضعف عصبة الأمم',
  'd': 'انتهاء الاستعمار في آسيا',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -68,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'انتهت الحرب العالمية الثانية عام:',
  'a': '1952م',
  'b': '1939م',
  'c': '1945م',
  'd': '1918م',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -69,
  'subject': 'تاريخ - الحربان العالميتان والنظام الدولي',
  'q': 'الحرب الباردة تعني:',
  'a': 'صراع سياسي واقتصادي بين قطبين دون مواجهة عسكرية مباشرة',
  'b': 'حربًا بالمدافع في أوروبا',
  'c': 'حربًا أهلية في إفريقيا',
  'd': 'تحالفًا عسكريًّا بين الدول الكبرى',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -70, 'subject': 'تاريخ - مصر والقضية الفلسطينية', 'q': 'صدر وعد بلفور عام:', 'a': '1956م', 'b': '1936م', 'c': '1948م', 'd': '1917م', 'correct': 3, 'level': 1, 'own': False},
 {'id': -71, 'subject': 'تاريخ - مصر والقضية الفلسطينية', 'q': 'أُعلن قيام دولة إسرائيل عام:', 'a': '1917م', 'b': '1948م', 'c': '1967م', 'd': '1973م', 'correct': 1, 'level': 1, 'own': False},
 {'id': -72,
  'subject': 'تاريخ - مصر والقضية الفلسطينية',
  'q': 'أعلن جمال عبد الناصر تأميم قناة السويس عام:',
  'a': '1952م',
  'b': '1956م',
  'c': '1973م',
  'd': '1967م',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -73,
  'subject': 'تاريخ - مصر والقضية الفلسطينية',
  'q': 'العدوان الثلاثي على مصر عام 1956م شاركت فيه:',
  'a': 'الولايات المتحدة وروسيا والصين',
  'b': 'تركيا وإيران واليونان',
  'c': 'ألمانيا وإيطاليا واليابان',
  'd': 'بريطانيا وفرنسا وإسرائيل',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -74,
  'subject': 'تاريخ - مصر والقضية الفلسطينية',
  'q': 'بدأت حرب أكتوبر 1973م بـ:',
  'a': 'هجوم بحري على ميناء الإسكندرية',
  'b': 'عبور قناة السويس وتحطيم خط بارليف',
  'c': 'توقيع معاهدة السلام',
  'd': 'انسحاب القوات المصرية من سيناء',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -75,
  'subject': 'تاريخ - مصر والقضية الفلسطينية',
  'q': 'يعد نصر أكتوبر 1973م نقطة تحول لأنّه:',
  'a': 'أدى إلى إلغاء الجيش المصري',
  'b': 'أعاد الثقة في القدرة العربية على المواجهة وفتح طريق السلام',
  'c': 'أوقف التنمية في مصر',
  'd': 'أنهى الصراع العربي الإسرائيلي نهائيًا',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -76, 'subject': 'تاريخ - مصر والقضية الفلسطينية', 'q': 'عُقد مؤتمر كامب ديفيد عام:', 'a': '1973م', 'b': '1978م', 'c': '1967م', 'd': '1979م', 'correct': 1, 'level': 1, 'own': False},
 {'id': -77,
  'subject': 'تاريخ - مصر والقضية الفلسطينية',
  'q': 'توجت جهود السلام بعد حرب أكتوبر بتوقيع:',
  'a': 'معاهدة السلام المصرية الإسرائيلية عام 1979م',
  'b': 'معاهدة فرساي عام 1919م',
  'c': 'ميثاق الأمم المتحدة عام 1945م',
  'd': 'معاهدة لوزان عام 1923م',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -78,
  'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول',
  'q': 'السلام العالمي يعني:',
  'a': 'خلو العالم من الحروب مع تحقيق العدل والتنمية',
  'b': 'انتهاء الحروب في قارة واحدة فقط',
  'c': 'وقف التجارة بين الدول',
  'd': 'توقيع معاهدة بين دولتين',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -79,
  'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول',
  'q': 'تأسست عصبة الأمم بعد:',
  'a': 'ثورة 1919م',
  'b': 'الحرب العالمية الأولى',
  'c': 'الحرب العالمية الثانية',
  'd': 'حرب أكتوبر 1973م',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -80,
  'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول',
  'q': 'من تحديات تحقيق السلام العالمي:',
  'a': 'زيادة أعداد المدارس',
  'b': 'التعاون الدولي في البحث العلمي',
  'c': 'تطور وسائل الاتصال',
  'd': 'الحروب الأهلية والصراعات الإقليمية والتفاوت الاقتصادي',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -81,
  'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول',
  'q': 'من معوقات استقرار السلام في العالم:',
  'a': 'انتشار الأسلحة والنزاعات المسلحة',
  'b': 'تبادل البعثات الثقافية',
  'c': 'المساعدات التنموية',
  'd': 'توقيع اتفاقيات التعاون',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -82, 'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول', 'q': 'تأسست الأمم المتحدة عام:', 'a': '1919م', 'b': '1952م', 'c': '1939م', 'd': '1945م', 'correct': 3, 'level': 1, 'own': False},
 {'id': -83,
  'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول',
  'q': 'من المنظمات الإقليمية العربية التي تعمل على حفظ السلام:',
  'a': 'جامعة الدول العربية',
  'b': 'حلف وارسو',
  'c': 'منظمة حلف شمال الأطلسي',
  'd': 'الاتحاد الأوروبي',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -84,
  'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول',
  'q': 'تشارك مصر في قوات حفظ السلام التابعة لـ:',
  'a': 'حلف وارسو',
  'b': 'الاتحاد الأوروبي',
  'c': 'الأمم المتحدة',
  'd': 'منظمة التجارة العالمية',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -85,
  'subject': 'تاريخ - السلام العالمي بين الواقع والمأمول',
  'q': 'من أدوار مصر في دعم السلام العالمي:',
  'a': 'إغلاق قناة السويس أمام التجارة',
  'b': 'الانضمام إلى الأحلاف العسكرية ضد جيرانها',
  'c': 'الوساطة في النزاعات ودعم القضايا العربية والإفريقية',
  'd': 'الامتناع عن المشاركة في المنظمات الدولية',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -86,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'رتب المراحل الرئيسة في تطور تكنولوجيا المعلومات كما يعرضها الدرس:',
  'a': 'الحوسبة السحابية ثم الحواسيب الأولى ثم الإنترنت',
  'b': 'الحواسيب الأولى ثم الحوسبة السحابية ثم الإنترنت',
  'c': 'الإنترنت ثم الحواسيب الأولى ثم الحوسبة السحابية',
  'd': 'الحواسيب الأولى ثم الإنترنت ثم الحوسبة السحابية',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -87,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'من أمثلة التغيرات الاجتماعية التي أحدثتها تكنولوجيا المعلومات:',
  'a': 'اختفاء المدارس نهائيًّا',
  'b': 'توقف التجارة الدولية',
  'c': 'انتهاء استخدام النقود الورقية في العالم كله',
  'd': 'تغير طرق التواصل والعمل والتعلم والدفع',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -88,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'ما الذي يميز التعلم العميق عن التعلم الآلي التقليدي؟',
  'a': 'اقتصاره على الصور فقط',
  'b': 'الاستغناء عن البيانات تمامًا',
  'c': 'عدم الحاجة إلى تدريب',
  'd': 'استخدام شبكات عصبية متعددة الطبقات',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -89,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': '«الهلوسة» في الذكاء الاصطناعي التوليدي تعني:',
  'a': 'رفض النموذج الإجابة عن السؤال',
  'b': 'ترجمة النص إلى لغة أخرى',
  'c': 'إنتاج مخرجات تبدو مقنعة لكنها غير صحيحة',
  'd': 'توقف النموذج عن العمل',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -90,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'ما الإجراء المناسب للتحقق من مخرجات الذكاء الاصطناعي التوليدي؟',
  'a': 'إعادة السؤال بصيغة أقصر فقط',
  'b': 'قبول الإجابة لأن النموذج سريع',
  'c': 'مقارنة الإجابة بإجابة نموذج آخر فقط',
  'd': 'التحقق من المعلومات من مصادر موثوقة قبل الاعتماد عليها',
  'correct': 3,
  'level': 3,
  'own': False},
 {'id': -91,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'من تطبيقات الذكاء الاصطناعي في الصناعة:',
  'a': 'طباعة الكتب ورقياً فقط',
  'b': 'زراعة القطن يدويًّا',
  'c': 'نقل البضائع بالعربات',
  'd': 'الصيانة التنبؤية ومراقبة الجودة',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -92,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'يكون الإشراف البشري ضروريًّا على قرارات الذكاء الاصطناعي عندما:',
  'a': 'يكون أثر الخطأ أو القرار مرتفعًا',
  'b': 'يكون القرار بسيطًا ومتكررًا',
  'c': 'تكون البيانات كاملة ودقيقة',
  'd': 'يكون النظام جديدًا فقط',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -93,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'التحيز الخوارزمي يحدث أساسًا بسبب:',
  'a': 'سرعة الحواسيب المستخدمة',
  'b': 'طول فترة تدريب النموذج',
  'c': 'كثرة مستخدمي النظام',
  'd': 'بيانات تدريب غير ممثلة أو متحيزة',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -94,
  'subject': 'برمجة - تكنولوجيا المعلومات والمجتمع',
  'q': 'من المبادئ الأساسية لأخلاقيات الذكاء الاصطناعي في الدرس:',
  'a': 'العدالة والشفافية وحماية الخصوصية والمساءلة',
  'b': 'زيادة الأرباح فقط',
  'c': 'إلغاء دور الإنسان',
  'd': 'السرعة وقلة التكلفة فقط',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -95,
  'subject': 'برمجة - الأمن السيبراني',
  'q': 'ما دور التشفير في اتصالات HTTPS؟',
  'a': 'زيادة سرعة الإنترنت',
  'b': 'حذف البيانات القديمة',
  'c': 'حماية سرية البيانات أثناء نقلها',
  'd': 'تخزين كلمات المرور في المتصفح',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -96,
  'subject': 'برمجة - الأمن السيبراني',
  'q': 'المصادقة الثنائية تضيف:',
  'a': 'جدار حماية للشبكة',
  'b': 'كلمة مرور أطول فقط',
  'c': 'نسخة احتياطية من الملفات',
  'd': 'طبقة تحقق إضافية بجانب كلمة المرور',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -97,
  'subject': 'برمجة - الأمن السيبراني',
  'q': 'وظيفة جدار الحماية (Firewall) هي:',
  'a': 'تشفير كلمات المرور فقط',
  'b': 'زيادة سرعة التحميل',
  'c': 'التحكم في حركة مرور الشبكة وحجب غير المصرح به',
  'd': 'إدارة قواعد البيانات',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -98,
  'subject': 'برمجة - الأمن السيبراني',
  'q': '«الدفاع في العمق» يعني:',
  'a': 'إخفاء اسم الشبكة فقط',
  'b': 'استخدام طبقات متعددة من الضوابط الأمنية',
  'c': 'منع كل المستخدمين من الدخول',
  'd': 'الاعتماد على إجراء أمني واحد قوي',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -99,
  'subject': 'برمجة - الأمن السيبراني',
  'q': 'تُرتَّب المخاطر في نموذج الدرس وفق:',
  'a': 'عدد الموظفين فقط',
  'b': 'التأثير والاحتمالية',
  'c': 'الاسم والتاريخ',
  'd': 'نوع الجهاز فقط',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -100,
  'subject': 'برمجة - الأمن السيبراني',
  'q': 'من المراحل العامة للاستجابة للحادث الأمني:',
  'a': 'التدريب والتوظيف والتقييم',
  'b': 'الاكتشاف والاحتواء والاستئصال والاستعادة',
  'c': 'النسخ والطباعة والأرشفة',
  'd': 'الشراء والتثبيت والحذف',
  'correct': 1,
  'level': 3,
  'own': False},
 {'id': -101,
  'subject': 'برمجة - تطبيقات الويب',
  'q': 'الواجهة الخلفية (Backend) مسؤولة عن:',
  'a': 'تصميم الشعارات',
  'b': 'عرض الصور في المتصفح فقط',
  'c': 'تنسيق ألوان الصفحة',
  'd': 'منطق العمل ومعالجة الطلبات والوصول إلى البيانات',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -102,
  'subject': 'برمجة - تطبيقات الويب',
  'q': 'طبقة البيانات في تطبيق الويب تقوم بـ:',
  'a': 'تخزين البيانات واسترجاعها',
  'b': 'إدارة الشبكة المحلية',
  'c': 'تشفير الاتصال فقط',
  'd': 'تنسيق النصوص',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -103, 'subject': 'برمجة - تطبيقات الويب', 'q': 'أي الطلبين أنسب لإرسال بيانات نموذج إلى الخادم؟', 'a': 'OPTIONS', 'b': 'HEAD', 'c': 'GET', 'd': 'POST', 'correct': 3, 'level': 2, 'own': False},
 {'id': -104,
  'subject': 'برمجة - تطبيقات الويب',
  'q': 'رمز الحالة 404 في HTTP يعني:',
  'a': 'المورد المطلوب غير موجود',
  'b': 'تم الطلب بنجاح',
  'c': 'الطلب يحتاج تسجيل دخول',
  'd': 'خطأ داخلي في الخادم',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -105,
  'subject': 'برمجة - تطبيقات الويب',
  'q': 'ما دور JSON في تبادل البيانات؟',
  'a': 'لغة لتصميم الصفحات',
  'b': 'نظام لإدارة قواعد البيانات',
  'c': 'بروتوكول لتشفير الاتصال',
  'd': 'صيغة منظمة لتمثيل البيانات بين العميل والخادم',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -106,
  'subject': 'برمجة - تطبيقات الويب',
  'q': 'أي وصف صحيح لأدوار اللغات الثلاث في صفحة الويب؟',
  'a': 'HTML للتنسيق وCSS للتفاعل وJavaScript للبنية',
  'b': 'HTML للتفاعل وCSS للبنية وJavaScript للتنسيق',
  'c': 'الثلاث لغات للتنسيق فقط',
  'd': 'HTML للبنية وCSS للتنسيق وJavaScript للتفاعل',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -107,
  'subject': 'برمجة - تطبيقات الويب',
  'q': 'من فوائد HTML الدلالية (Semantic HTML):',
  'a': 'إلغاء الحاجة إلى JavaScript',
  'b': 'وضوح معنى المحتوى وتحسين الوصول ومحركات البحث',
  'c': 'منع استخدام CSS',
  'd': 'زيادة حجم الصفحة',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -108,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'يُختار نوع الوسيط في الموقع وفق:',
  'a': 'طول اسم الملف',
  'b': 'عدد الألوان المتاحة',
  'c': 'الغرض من المحتوى والجمهور المستهدف',
  'd': 'رغبة المصمم فقط',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -109,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'من القيود التي تراعيها عند استخدام الفيديو في موقع:',
  'a': 'أنه لا يصلح للتعليم',
  'b': 'حجم الملف الأكبر والحاجة إلى نطاق ترددي أعلى',
  'c': 'عدم إمكانية عرضه على الويب',
  'd': 'أنه لا يحتاج إلى تنسيق',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -110,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'مبادئ CRAP في التصميم هي:',
  'a': 'التخطيط والتنفيذ والمراجعة والنشر',
  'b': 'القراءة والكتابة والاستماع والتحدث',
  'c': 'السرعة والحجم واللون والصوت',
  'd': 'التقارب والمحاذاة والتكرار والتباين',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -111,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'يُستخدم المخطط الهيكلي (Wireframe) قبل:',
  'a': 'التصميم البصري النهائي',
  'b': 'شراء النطاق',
  'c': 'كتابة شروط الاستخدام',
  'd': 'نشر الموقع على الإنترنت',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -112,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'الفرق بين التقييم النوعي والكمي أن النوعي:',
  'a': 'يعتمد على الأرقام فقط',
  'b': 'يُجرى بعد إغلاق الموقع',
  'c': 'يفسر أسباب سلوك المستخدم لا أرقامه فقط',
  'd': 'لا يحتاج إلى مستخدمين',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -113,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'مؤشر CVR في تحليلات الويب يقيس:',
  'a': 'معدل التحويل',
  'b': 'عدد الصفحات المنشورة',
  'c': 'عدد الزيارات فقط',
  'd': 'سرعة تحميل الصفحة',
  'correct': 0,
  'level': 3,
  'own': False},
 {'id': -114,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'دورة PDCA المستخدمة في التحسين المستمر تعني:',
  'a': 'خطط ثم نفّذ ثم تحقق ثم صحح',
  'b': 'صمّم ثم اطبع ثم وزّع ثم أرشف',
  'c': 'اقرأ ثم اكتب ثم راجع ثم انشر',
  'd': 'اشتر ثم ثبّت ثم استخدم ثم احذف',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -115,
  'subject': 'برمجة - تصميم الويب والوسائط',
  'q': 'في اختبار A/B الصحيح:',
  'a': 'تُختبر نسخة واحدة عدة مرات',
  'b': 'تُغيَّر كل العناصر مرة واحدة',
  'c': 'تُختبر نسختان بفرق واضح ومقياس محدد',
  'd': 'تُقارن نسختان بمقياسين مختلفين',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -116,
  'subject': 'برمجة - جمع البيانات وتنقيتها',
  'q': 'البيانات الثانوية هي:',
  'a': 'بيانات لا تحتاج إلى تحليل',
  'b': 'بيانات موجودة مسبقًا تُعاد استخدامها لغرض جديد',
  'c': 'بيانات غير رقمية فقط',
  'd': 'بيانات تُجمع لأول مرة للدراسة الحالية',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -117,
  'subject': 'برمجة - جمع البيانات وتنقيتها',
  'q': 'ما خطر العينة المتحيزة على نتائج الدراسة؟',
  'a': 'زيادة دقة النتائج دائمًا',
  'b': 'عدم الحاجة إلى تحليل',
  'c': 'إلغاء أثر حجم العينة',
  'd': 'الوصول إلى استنتاجات خاطئة تبدو واثقة',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -118,
  'subject': 'برمجة - جمع البيانات وتنقيتها',
  'q': 'من مشكلات جودة البيانات التي يعالجها التنظيف:',
  'a': 'أسماء الملفات',
  'b': 'ألوان الجداول',
  'c': 'القيم المفقودة والقيم الشاذة والبيانات المكررة',
  'd': 'نوع الخط المستخدم',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -119,
  'subject': 'برمجة - جمع البيانات وتنقيتها',
  'q': 'الربط (Joining) والتجميع (Aggregation) هما:',
  'a': 'عمليتا تحويل لأنواع البيانات',
  'b': 'طريقتان لجمع البيانات ميدانيًّا',
  'c': 'نوعان من الرسوم البيانية',
  'd': 'أداتان لتنقية النصوص',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -120,
  'subject': 'برمجة - جمع البيانات وتنقيتها',
  'q': 'عند استخدام البيانات المفتوحة يجب:',
  'a': 'الالتزام بشروط الاستخدام وذكر المصدر',
  'b': 'تعديلها دون إشارة',
  'c': 'بيعها للغير',
  'd': 'استخدامها دون ذكر المصدر',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -121,
  'subject': 'برمجة - جمع البيانات وتنقيتها',
  'q': 'واجهة برمجة التطبيقات (API) تتيح للمبرمج:',
  'a': 'تغيير تصميم الموقع فقط',
  'b': 'الحصول على البيانات برمجيًّا من خدمة',
  'c': 'تشفير قاعدة البيانات',
  'd': 'زيادة سرعة المعالج',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -122,
  'subject': 'برمجة - التحليل والتواصل',
  'q': 'التقدير بفترة يختلف عن التقدير بنقطة في أنه:',
  'a': 'يستخدم للبيانات النوعية فقط',
  'b': 'لا يحتاج إلى عينة',
  'c': 'يعطي قيمة واحدة فقط',
  'd': 'يعطي مدى من القيم مع مستوى ثقة',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -123,
  'subject': 'برمجة - التحليل والتواصل',
  'q': 'من المحاذير عند تفسير نتائج اختبار الفرضيات:',
  'a': 'الاعتماد على عينة واحدة صغيرة دائمًا',
  'b': 'إهمال مستوى الدلالة',
  'c': 'اعتبار النتيجة يقينًا مطلقًا',
  'd': 'عدم اعتبار النتيجة دليلًا قاطعًا ومراعاة حجم العينة والخطأ',
  'correct': 3,
  'level': 3,
  'own': False},
 {'id': -124,
  'subject': 'برمجة - التحليل والتواصل',
  'q': 'الانحدار المتعدد يختلف عن البسيط في أنه:',
  'a': 'لا يمكن تقييمه',
  'b': 'يستخدم أكثر من متغير مستقل',
  'c': 'لا يحتاج إلى بيانات',
  'd': 'يستخدم متغيرًا واحدًا فقط',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -125,
  'subject': 'برمجة - التحليل والتواصل',
  'q': 'لماذا لا يثبت «جودة الملاءمة» العالية وجود علاقة سببية؟',
  'a': 'لأن النموذج لا يُدرَّب',
  'b': 'لأن R2 لا يُحسب إلا للبيانات النوعية',
  'c': 'لأن البيانات لا تُجمع إلا إلكترونيًّا',
  'd': 'لأن الارتباط قد ينشأ عن متغير آخر أو مصادفة',
  'correct': 3,
  'level': 3,
  'own': False},
 {'id': -126,
  'subject': 'برمجة - التحليل والتواصل',
  'q': 'يُختار نوع الرسم البياني وفق:',
  'a': 'عدد الألوان',
  'b': 'حجم الملف',
  'c': 'طبيعة البيانات والرسالة المراد إيصالها',
  'd': 'ذوق المصمم فقط',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -127,
  'subject': 'برمجة - التحليل والتواصل',
  'q': 'سرد القصص المستند إلى البيانات يعني:',
  'a': 'الاعتماد على الرأي دون أرقام',
  'b': 'تزيين الرسوم بالإضافات',
  'c': 'تقديم رسالة واضحة صادقة مدعومة بالبيانات',
  'd': 'إخفاء البيانات التي لا تناسب الفكرة',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -128,
  'subject': 'برمجة - التعلم الآلي والذكاء الاصطناعي',
  'q': 'كيف يختلف التعلم الآلي عن البرمجة التقليدية؟',
  'a': 'يستخدم قواعد ثابتة فقط',
  'b': 'لا يحتاج إلى بيانات إطلاقًا',
  'c': 'يعمل دون حاسوب',
  'd': 'يتعلم النمط من البيانات بدل كتابة قواعد صريحة لكل حالة',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -129,
  'subject': 'برمجة - التعلم الآلي والذكاء الاصطناعي',
  'q': 'التجميع (Clustering) يختلف عن التصنيف في أنه:',
  'a': 'لا يعتمد على بيانات',
  'b': 'يجمع البيانات المتشابهة دون تصنيفات مسبقة',
  'c': 'يستخدم للصور فقط',
  'd': 'يحتاج إلى تصنيفات مسبقة',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -130,
  'subject': 'برمجة - التعلم الآلي والذكاء الاصطناعي',
  'q': 'ماذا يحدث للأوزان أثناء تدريب الشبكة العصبية؟',
  'a': 'تُختار عشوائيًّا نهائيًّا',
  'b': 'تُعدَّل تدريجيًّا لتقليل الخطأ',
  'c': 'تُحذف بعد كل خطوة',
  'd': 'تبقى ثابتة دائمًا',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -131,
  'subject': 'برمجة - التعلم الآلي والذكاء الاصطناعي',
  'q': 'يُوصف التعلم بأنه «عميق» عندما:',
  'a': 'يُستخدم في الصور فقط',
  'b': 'يكون حجم البيانات صغيرًا',
  'c': 'تتعدد طبقات الشبكة العصبية',
  'd': 'لا يحتاج إلى تدريب',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -132,
  'subject': 'برمجة - التعلم الآلي والذكاء الاصطناعي',
  'q': 'كيف يولّد نموذج اللغة النص؟',
  'a': 'بترجمة النص من لغة أخرى',
  'b': 'بالبحث في قاعدة بيانات ثابتة فقط',
  'c': 'بالتنبؤ بالكلمة التالية المحتملة',
  'd': 'بنسخ نص جاهز حرفيًّا',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -133,
  'subject': 'برمجة - التعلم الآلي والذكاء الاصطناعي',
  'q': 'لماذا قد ينتج نموذج اللغة معلومة غير صحيحة بثقة؟',
  'a': 'لأنه يعمل دون كهرباء',
  'b': 'لأنه يختار كلمات محتملة لا لأنه يتحقق من صحتها',
  'c': 'لأنه لا يعرف اللغة',
  'd': 'لأنه لا يتلقى تدريبًا',
  'correct': 1,
  'level': 3,
  'own': False},
 {'id': -134,
  'subject': 'برمجة - التعلم الآلي والذكاء الاصطناعي',
  'q': 'ما الذي يجعل نموذج اللغة «كبيرًا» وفق الدرس؟',
  'a': 'عدد اللغات التي يترجمها فقط',
  'b': 'سرعة اتصال الإنترنت',
  'c': 'حجم البيانات والمعاملات مع تدريب وضبط مثل RLHF',
  'd': 'عدد مستخدميه في اليوم',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -135,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': 'A lifestyle account shows only carefully selected achievements and removes ordinary moments. The account is best described as ...',
  'a': 'unrelated',
  'b': 'balanced',
  'c': 'private',
  'd': 'curated',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -136,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': "Hind begins to judge her ordinary school day against influencers' holiday photographs. This is an example of ...",
  'a': 'mindful consumption',
  'b': 'personal agency',
  'c': 'structural support',
  'd': 'social comparison',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -137,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': 'Doctors recommend regular exercise to counter the effects of a ... routine.',
  'a': 'sedentary',
  'b': 'energetic',
  'c': 'active',
  'd': 'mindful',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -138,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': 'Based on the context, "well-being" means ...',
  'a': 'the habit of following a strict daily routine',
  'b': 'a state of being healthy, comfortable and happy',
  'c': 'a feeling of excitement caused by achievement',
  'd': 'the ability to succeed in difficult tasks',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -139,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': 'Which situation is a structural barrier?',
  'a': 'A teenager prefers reading to football',
  'b': 'A neighbourhood has no safe pavement or affordable sports facility',
  'c': 'A family reminds a child to sleep earlier',
  'd': 'A student chooses not to bring sneakers',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -140,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': 'Which example is a nudge?',
  'a': 'Punishing students who buy snacks',
  'b': 'Banning every drink except water',
  'c': 'Removing all choice from the cafeteria',
  'd': 'Placing free water stations beside school entrances',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -141,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': "Agency refers to a person's ability to ...",
  'a': "control other people's decisions",
  'b': 'copy the behaviour of influencers',
  'c': 'make choices and take independent action',
  'd': 'avoid all social expectations',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -142,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': 'Which factor is most likely to weaken a claim based on a school survey?',
  'a': 'A very small or unrepresentative sample',
  'b': 'A clearly described sample',
  'c': 'A question about stress',
  'd': 'A table showing percentages',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -143,
  'subject': 'إنجليزي - Living Well in a Complex World',
  'q': 'A ... is a health expert who gives advice on diet and nutrition.',
  'a': 'representative',
  'b': 'psychologist',
  'c': 'curator',
  'd': 'nutritionist',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -144,
  'subject': 'إنجليزي - Leisure Time',
  'q': 'Leila has decided not to use a phone during meals or before bed. These rules are screen-time ...',
  'a': 'boundaries',
  'b': 'rehearsals',
  'c': 'achievements',
  'd': 'comparisons',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -145,
  'subject': 'إنجليزي - Leisure Time',
  'q': '"A mindful student thinks before sharing photos online." The word "mindful" is opposite in meaning to ...',
  'a': 'aware',
  'b': 'attentive',
  'c': 'careless',
  'd': 'thoughtful',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -146,
  'subject': 'إنجليزي - Leisure Time',
  'q': 'Ali has become completely absorbed in chess. This means Ali ...',
  'a': 'rarely plays chess',
  'b': 'is giving all his attention to chess',
  'c': 'is forced to play chess',
  'd': 'is ignoring chess to focus on tennis',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -147,
  'subject': 'إنجليزي - Leisure Time',
  'q': 'A practice session held before a public performance is called a ...',
  'a': 'boundary',
  'b': 'pedal stroke',
  'c': 'rehearsal',
  'd': 'comparison',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -148,
  'subject': 'إنجليزي - Leisure Time',
  'q': '"The restaurant is known for its authentic Egyptian dishes, prepared from recipes used by the same family for generations." "Authentic" means ...',
  'a': 'unusual and hard to recognize',
  'b': 'valuable mainly because it is expensive',
  'c': 'modern and changed to suit popular tastes',
  'd': 'genuine and true to its original character',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -149,
  'subject': 'إنجليزي - Leisure Time',
  'q': '"Many people now have access to computers and the internet." "Access" means ...',
  'a': 'the responsibility for taking care of something',
  'b': 'the ownership of something',
  'c': 'the opportunity or right to use something',
  'd': 'the ability to repair something',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -150,
  'subject': 'إنجليزي - Leisure Time',
  'q': 'Which situation is an access barrier to sport?',
  'a': 'A student cannot afford the club fee and has no safe transport to the sports centre',
  'b': 'A student prefers exercising at a different time',
  'c': 'A family encourages regular movement',
  'd': 'A student prefers swimming to basketball',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -151,
  'subject': 'إنجليزي - Leisure Time',
  'q': 'In the phrase "as the morning wore on", the words "wore on" mean ...',
  'a': 'ended suddenly',
  'b': 'passed gradually',
  'c': 'became more enjoyable',
  'd': 'shone brightly',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -152,
  'subject': 'إنجليزي - Leisure Time',
  'q': '"With each pedal stroke, Hady pushed the bicycle farther up the steep road." "Pedal stroke" means ...',
  'a': 'a quick use of the brake',
  'b': 'a complete journey made on a bicycle',
  'c': 'a sudden turn of the handlebars',
  'd': 'a single push of a bicycle pedal',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -153,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'A historical place that preserves shared experiences and collective identity can be described as a ...',
  'a': 'viral claim',
  'b': 'news report',
  'c': 'site of memory',
  'd': 'digital archive',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -154,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'The columns in the Hypostyle Hall are massive. What is the antonym of "massive"?',
  'a': 'impressive',
  'b': 'tiny',
  'c': 'enormous',
  'd': 'ancient',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -155,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'The scientist encoded the research data before sending it to the team. Which situation best reflects "encoded"?',
  'a': 'A computer changes information into a special form that can be stored or read electronically',
  'b': 'A teacher arranges books on a shelf by subject',
  'c': 'A student copies notes from the board into a notebook',
  'd': 'A photographer prints several pictures for an exhibition',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -156,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'A person who selects, organizes and explains objects in a museum is a ...',
  'a': 'visitor',
  'b': 'journalist',
  'c': 'curator',
  'd': 'representative',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -157,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'Objects arranged according to the order in which events happened are displayed in ... order.',
  'a': 'accessible',
  'b': 'chronological',
  'c': 'remarkable',
  'd': 'selective',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -158,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'Which expression is most suitable for introducing an opposite perspective in a discursive paragraph?',
  'a': 'In my opinion,',
  'b': 'On the other hand,',
  'c': 'In conclusion,',
  'd': 'For example,',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -159,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'Rahma, don\'t trust some viral posts; they may contain false claims even if widely shared. "Claims" means ...',
  'a': 'verified and scientifically proven facts',
  'b': 'questions asked to get information',
  'c': 'statements that something is true, even without proof',
  'd': 'formal job applications',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -160,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': '"The dispute was a trivial matter that didn\'t affect our friendship." "Trivial" means ...',
  'a': 'crucial',
  'b': 'not serious or significant',
  'c': 'influential',
  'd': 'serious',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -161,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'Photographs, maps and notes provide ... of discoveries.',
  'a': 'accuracy',
  'b': 'documentation',
  'c': 'tradition',
  'd': 'excavation',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -162,
  'subject': 'إنجليزي - Echoes of the Past',
  'q': 'A student witnessed an archaeological discovery and posted a video while it was happening. This is an example of ...',
  'a': 'a digital archive',
  'b': 'selective framing',
  'c': 'a hashtag campaign',
  'd': 'citizen journalism',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -163,
  'subject': 'إنجليزي - The Power of Choice',
  'q': 'Food that remains after a meal and can still be eaten is called ...',
  'a': 'brand loyalty',
  'b': 'leftover food',
  'c': 'storage',
  'd': 'digital data',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -164,
  'subject': 'إنجليزي - The Power of Choice',
  'q': 'Which sentence uses fronting correctly to emphasize a cause?',
  'a': 'As a result poor storage, bread quickly goes bad',
  'b': 'Bread goes bad quickly as a result of poor storage',
  'c': 'As a result of poor storage, bread goes bad quickly',
  'd': 'Bread as a result of poor storage goes bad quickly',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -165,
  'subject': 'إنجليزي - The Power of Choice',
  'q': 'A strong preference for repeatedly buying products from the same company is called brand ...',
  'a': 'urgency',
  'b': 'storage',
  'c': 'consumption',
  'd': 'loyalty',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -166,
  'subject': 'إنجليزي - The Power of Choice',
  'q': '"A brand is more than a logo." This means it ...',
  'a': 'connects products with feelings, identity and belonging',
  'b': 'prevents consumers from comparing products',
  'c': 'always makes a product less expensive',
  'd': 'guarantees that every product is high quality',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -167,
  'subject': 'إنجليزي - The Power of Choice',
  'q': "Don't ... for hours before sleeping. It may affect your rest.",
  'a': 'scroll',
  'b': 'access',
  'c': 'concentrate',
  'd': 'notify',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -168,
  'subject': 'إنجليزي - The Power of Choice',
  'q': 'Which conclusion is most suitable for a balanced review?',
  'a': "Although it's useful, it should be avoided by most users",
  'b': "Although it's useful, it needs no improvement",
  'c': "Although it's useful, it suits all users equally well",
  'd': "Although it's useful, I recommend it only to regular users",
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -169,
  'subject': 'إنجليزي - The Power of Choice',
  'q': 'Online shopping offers "24/7 availability". What does this phrase mean?',
  'a': 'Customer service works only on specific days',
  'b': 'Products are delivered within 24 to 7 hours',
  'c': 'Consumers should wait 24 hours before buying 7 items',
  'd': 'Online stores are open and accessible at all times, day and night',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -170,
  'subject': 'إنجليزي - The Power of Choice',
  'q': 'Financial experts advise consumers to "curb" impulse buying. The best synonym for "curb" is ...',
  'a': 'ignore',
  'b': 'celebrate',
  'c': 'control',
  'd': 'encourage',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -171,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'The greenhouse effect happens when gases in the atmosphere ... heat.',
  'a': 'recycle',
  'b': 'trap',
  'c': 'remove',
  'd': 'divide',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -172,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'The variety of plant and animal life in an area is called ...',
  'a': 'fraction',
  'b': 'intensity',
  'c': 'consensus',
  'd': 'biodiversity',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -173,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'Which connector is followed by a noun phrase?',
  'a': 'due to',
  'b': 'since',
  'c': 'therefore',
  'd': 'because',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -174,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'Solar photovoltaic panels convert sunlight into ...',
  'a': 'coal',
  'b': 'natural gas',
  'c': 'fossil fuel',
  'd': 'electricity',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -175,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'Wind turbines harness the ... energy of wind.',
  'a': 'stored',
  'b': 'chemical',
  'c': 'nuclear',
  'd': 'kinetic',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -176,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'Which modal verb best gives a recommendation?',
  'a': 'can',
  'b': 'should',
  'c': 'could',
  'd': 'might',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -177,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'A plan or programme introduced to achieve a specific goal is an ...',
  'a': 'frequency',
  'b': 'argument',
  'c': 'initiative',
  'd': 'emission',
  'correct': 2,
  'level': 1,
  'own': False},
 {'id': -178,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'The ability to meet present needs without harming future generations is ...',
  'a': 'loyalty',
  'b': 'intensity',
  'c': 'urgency',
  'd': 'sustainability',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -179,
  'subject': 'إنجليزي - The Greenhouse Effect',
  'q': 'In this unit, individual and collective actions to protect the planet include ...',
  'a': 'leaving environmental problems to governments only',
  'b': 'increasing the use of fossil fuels',
  'c': 'ignoring small everyday choices',
  'd': 'reducing waste and saving energy at home and in the community',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -180,
  'subject': 'إنجليزي - The Space We Share',
  'q': 'According to the unit text, why can no single government protect a migratory species alone?',
  'a': 'Because the species depends on a chain of wetlands in many different countries',
  'b': 'Because the species never crosses borders',
  'c': 'Because only one country has laws about birds',
  'd': 'Because wetlands belong to international organizations',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -181,
  'subject': 'إنجليزي - The Space We Share',
  'q': '"The journey is staggering by any measure." "Staggering" here means ...',
  'a': 'extremely impressive or surprising in scale',
  'b': 'slow and boring',
  'c': 'short and unimportant',
  'd': 'carefully organized',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -182,
  'subject': 'إنجليزي - The Space We Share',
  'q': '"A wetland is drained for agriculture." "Drained" means ...',
  'a': 'filled with birds',
  'b': 'turned into a museum',
  'c': 'protected by law',
  'd': 'having had the water removed from it',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -183,
  'subject': 'إنجليزي - The Space We Share',
  'q': 'The tension described in this lesson is mainly between ...',
  'a': 'conservation of shared land and the needs of local communities',
  'b': 'scientists and museum curators',
  'c': 'two groups of tourists',
  'd': 'schools and sports clubs',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -184,
  'subject': 'إنجليزي - The Space We Share',
  'q': 'Advocating for "the voiceless" in this unit means speaking up for ...',
  'a': 'people who refuse to join a group',
  'b': 'people and species who cannot speak for themselves',
  'c': 'students who talk too much',
  'd': 'politicians during elections',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -185,
  'subject': 'إنجليزي - The Space We Share',
  'q': '"Fishing is our livelihood," the fisherman said. In reported speech this becomes:',
  'a': 'The fisherman said if fishing was their livelihood',
  'b': 'The fisherman told that fishing is our livelihood',
  'c': 'The fisherman said that fishing was their livelihood',
  'd': 'The fisherman asked whether fishing is our livelihood',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -186,
  'subject': 'إنجليزي - The Space We Share',
  'q': 'A persuasive email should include ...',
  'a': "only the writer's feelings",
  'b': 'a long story without a request',
  'c': "a clear request, evidence and acknowledgment of the reader's concerns",
  'd': 'informal jokes and no structure',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -187,
  'subject': 'إنجليزي - The Space We Share',
  'q': 'The unit argues that small local actions ...',
  'a': 'connect to much greater global efforts',
  'b': 'have no effect outside the neighbourhood',
  'c': 'should be avoided',
  'd': 'matter only for governments',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -188,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': 'In this unit, a hobby stops being "just for fun" when ...',
  'a': 'it is practised only at weekends',
  'b': 'it costs no money',
  'c': 'it is kept secret from everyone',
  'd': 'it becomes a way to build skills and opportunities',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -189,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': 'Which sentence correctly uses "used to" for a past habit?',
  'a': 'He uses to worked alone at a small desk',
  'b': 'He is used to work alone at a small desk',
  'c': 'He used to working alone at a small desk',
  'd': 'He used to work alone at a small desk',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -190,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': 'The unit suggests that a passion pursued entirely alone ...',
  'a': 'is more valuable than sharing it',
  'b': 'can only grow so far',
  'c': 'has no limits',
  'd': 'always becomes a business',
  'correct': 1,
  'level': 1,
  'own': False},
 {'id': -191,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': 'Shared interests help strangers by ...',
  'a': 'bringing them together around a common activity',
  'b': 'making everyone compete',
  'c': 'removing the need to talk',
  'd': 'ending all disagreements',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -192,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': 'The idea of "leaving your mark" in this unit refers to ...',
  'a': 'the positive effect your passion leaves on others',
  'b': 'keeping your work private',
  'c': 'earning the highest salary',
  'd': 'writing your name on a wall',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -193,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': 'Which sentence best expresses a lasting contribution?',
  'a': 'She left the club stronger than she found it',
  'b': 'She visited the club once',
  'c': 'She closed the club for the summer',
  'd': 'She forgot about the club',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -194,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': 'Balancing a passion project with daily responsibilities requires ...',
  'a': 'giving up all responsibilities',
  'b': 'working without any plan',
  'c': 'waiting for free time to appear',
  'd': 'managing time and setting priorities',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -195,
  'subject': 'إنجليزي - Discovering Your Passion',
  'q': "Which statement best matches the lesson's message?",
  'a': 'Consistency can be more effective than intensity',
  'b': 'Burnout is the sign of real commitment',
  'c': 'Rest should always be avoided',
  'd': 'Only long sessions count as progress',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -196,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'Vocational education mainly prepares students for ...',
  'a': 'museums and archaeology',
  'b': 'only university degrees in law',
  'c': 'competitive sports',
  'd': 'practical skills and future careers',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -197,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'Why is vocational education important for young people in Egypt?',
  'a': 'It reduces the number of schools',
  'b': 'It ends the need for training',
  'c': 'It links learning with the skills the labour market needs',
  'd': 'It replaces all academic subjects',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -198,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'Learning about vocational education systems in other countries helps Egyptian students to ...',
  'a': 'stop studying languages',
  'b': 'copy every foreign system exactly',
  'c': 'avoid all local training',
  'd': 'compare models and borrow useful ideas',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -199,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'A "pitch panel" is ...',
  'a': 'a list of job vacancies',
  'b': 'a discussion where students present ideas to judges',
  'c': 'a written exam',
  'd': 'a type of online game',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -200,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'The EJS model is presented in the unit as an example of ...',
  'a': 'a school for international students only',
  'b': 'teaching only in Japanese',
  'c': 'combining Egyptian education with Japanese approaches to learning and school life',
  'd': 'replacing teachers with technology',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -201,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'Which grammar form is correct?',
  'a': 'Sara are preparing for her job interview',
  'b': 'Sara is prepare for her job interview',
  'c': 'Sara preparing for her job interview',
  'd': 'Sara is preparing for her job interview',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -202,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'Employability skills mentioned in the unit include ...',
  'a': 'communication, teamwork and problem solving',
  'b': 'refusing feedback',
  'c': 'avoiding all group work',
  'd': 'only memorizing facts',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -203,
  'subject': 'إنجليزي - Pathways to Progress',
  'q': 'A Personal Development Plan (PDP) helps a student to ...',
  'a': 'identify goals and the skills needed to reach them',
  'b': 'avoid setting any goals',
  'c': 'choose a school uniform',
  'd': 'list favourite films',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -204,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': 'How does the unit describe belonging?',
  'a': 'A basic human need built slowly through small everyday actions',
  'b': 'A luxury that only some people deserve',
  'c': 'Something given to you on the first day',
  'd': 'A feeling that cannot be developed',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -205,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': 'A person of the same age or social status as another is called a ...',
  'a': 'consumer',
  'b': 'mentor',
  'c': 'organizer',
  'd': 'peer',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -206,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': 'A "growth relationship" is one that ...',
  'a': 'ends quickly',
  'b': 'provides company only',
  'c': 'combines kindness with consistency and helps you develop',
  'd': 'depends on gifts',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -207,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': 'The unit argues that peer relationships can be ...',
  'a': 'useless for teenagers',
  'b': 'as transformative as adult mentors',
  'c': 'less important than grades',
  'd': 'only about entertainment',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -208,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': 'The "Buddy Bench" idea is designed to ...',
  'a': 'help lonely students find someone to play with',
  'b': 'reserve benches for teachers',
  'c': 'punish students who sit alone',
  'd': 'replace break time',
  'correct': 0,
  'level': 1,
  'own': False},
 {'id': -209,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': 'Choose the correct form: "The teacher had the students ... a plan for the buddy scheme."',
  'a': 'write',
  'b': 'writing',
  'c': 'to wrote',
  'd': 'wrote',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -210,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': 'A grassroots volunteer network is one that ...',
  'a': 'depends on government orders only',
  'b': 'is run by international companies',
  'c': 'has no members',
  'd': 'starts from local people and works for their community',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -211,
  'subject': 'إنجليزي - Circles of Belonging',
  'q': '"It was such a useful initiative ... everyone joined." Choose the correct completion.',
  'a': 'as',
  'b': 'so',
  'c': 'for',
  'd': 'that',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -212,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'Why are "free returns" not really free, according to the unit?',
  'a': 'Returns cost nothing at all',
  'b': 'Only rich shoppers return items',
  'c': 'Stores never accept returns',
  'd': 'Their cost is hidden in delivery, packaging and higher prices',
  'correct': 3,
  'level': 2,
  'own': False},
 {'id': -213,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'The "hidden cost" of online shopping refers to ...',
  'a': "the shop's logo",
  'b': 'the delivery date',
  'c': 'the price shown on the screen',
  'd': 'environmental and financial costs we do not see',
  'correct': 3,
  'level': 1,
  'own': False},
 {'id': -214,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'The unit says influencer marketing arrives "disguised as friends". This means it ...',
  'a': 'is written by real friends',
  'b': 'never tries to sell anything',
  'c': 'looks like friendly advice but is paid promotion',
  'd': 'is always clearly labelled',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -215,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'Chasing validation on social media means ...',
  'a': 'checking facts before posting',
  'b': "ignoring other people's opinions",
  'c': 'seeking approval through likes and comments',
  'd': 'buying only what you need',
  'correct': 2,
  'level': 2,
  'own': False},
 {'id': -216,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'Why does fast fashion damage the environment so much, according to the text?',
  'a': 'It produces no waste',
  'b': 'Garments are designed to be worn only a handful of times',
  'c': 'Clothes are made to last for decades',
  'd': 'It uses no water or energy',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -217,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'Choose the correct quantifier: "... of the clothes are thrown away after a few wears."',
  'a': 'Much',
  'b': 'Many',
  'c': 'A little',
  'd': 'A great deal',
  'correct': 1,
  'level': 2,
  'own': False},
 {'id': -218,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'A "Buy Nothing" community swap is an example of ...',
  'a': 'mindful consumption through sharing instead of buying',
  'b': 'a government tax',
  'c': 'online advertising',
  'd': 'fast fashion promotion',
  'correct': 0,
  'level': 2,
  'own': False},
 {'id': -219,
  'subject': 'إنجليزي - Behind the Buy',
  'q': 'Which sentence uses a stative verb correctly?',
  'a': 'I am thinking this jacket is worth repairing',
  'b': 'I am believing the advert',
  'c': 'I am knowing the price',
  'd': 'I think this jacket is worth repairing',
  'correct': 3,
  'level': 2,
  'own': False}]

def load_curriculum():
    return [dict(r) for r in _CQ_ROWS]
# <<< curriculum_quiz <<<


def _free_bytes():
    try:
        return shutil.disk_usage(DATA_DIR or HERE).free
    except OSError:
        return None


def _bak_dir():
    return os.path.join(DATA_DIR or HERE, "backups")


def init_db():
    try:
        con = db()
        try:
            con.execute("PRAGMA journal_mode=WAL")
            old_v = con.execute("PRAGMA user_version").fetchone()[0]
            con.executescript(SCHEMA)
            if 0 < old_v < SCHEMA_VERSION:
                _premigrate_backup(con, old_v)
            migrate(con)
            if con.execute("SELECT COUNT(*) FROM quiz_q WHERE user_id IS NULL").fetchone()[0] == 0:
                con.executemany(
                    "INSERT INTO quiz_q(user_id,subject,q,a,b,c,d,correct,level) VALUES(NULL,?,?,?,?,?,?,?,?)", SEED_Q)
            con.commit()
        finally:
            con.close()
    except sqlite3.DatabaseError as e:
        print("\u26a0\ufe0f  مشكلة في قاعدة البيانات (ممكن المساحة اتملت):", e)


def _premigrate_backup(con, old_v):
    """نسخة أمان قبل ترقية السكيما (لو فيه مساحة)."""
    try:
        if not os.path.exists(DB):
            return
        fr = _free_bytes()
        if fr is not None and fr < os.path.getsize(DB) * 3 + MIN_FREE_BYTES:
            return
        d = _bak_dir()
        os.makedirs(d, exist_ok=True)
        dst = os.path.join(d, "premigrate-v%d.db" % old_v)
        if os.path.exists(dst):
            return
        out = sqlite3.connect(dst + ".tmp")
        try:
            con.backup(out)
        finally:
            out.close()
        os.replace(dst + ".tmp", dst)
    except Exception:
        pass


def deferred_integrity_check():
    """quick_check بيقرا الداتابيز كلها، فبنعمله في الخلفية بعد ما السيرفر يشتغل."""
    try:
        con = db()
        try:
            ok = con.execute("PRAGMA quick_check").fetchone()[0]
            if ok != "ok":
                print("\u26a0\ufe0f  فحص قاعدة البيانات لقى مشكلة:", ok, "- خد نسخة من فولدر backups")
            con.execute("PRAGMA optimize")
        finally:
            con.close()
    except sqlite3.DatabaseError as e:
        print("\u26a0\ufe0f  قاعدة البيانات فيها مشكلة:", e)


def new_session(con, uid):
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    con.execute("DELETE FROM sessions WHERE expires<?", (now,))
    con.execute("INSERT INTO sessions(token_hash,user_id,expires) VALUES(?,?,?)",
                (hashlib.sha256(token.encode()).hexdigest(), uid, now + SESSION_DAYS * 86400))
    return token


def cookie(token, max_age=SESSION_DAYS * 86400, secure=False):
    sec = "; Secure" if secure else ""
    return ("Set-Cookie", f"sid={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age={max_age}{sec}")


def pub(u):
    d = {"id": u["id"], "username": u["username"], "display_name": u["display_name"]}
    ks = u.keys()
    for k in ("phone", "email", "bio", "avatar_ver"):
        if k in ks:
            d[k] = u[k]
    return d


def prune_settings(con, uid):
    cut = (datetime.date.today() - datetime.timedelta(days=14)).isoformat()
    con.execute("DELETE FROM user_settings WHERE user_id=? AND k LIKE 'az\\_%' ESCAPE '\\' AND substr(k,4,10)<?",
                (uid, cut))


DEMO_MISTAKES = r'''<!doctype html>
<html lang="ar" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>دفتر أخطائي — تجريبي</title>
<style>
:root{--bg:#0a1214;--card:#13211f;--card2:#1c302d;--pri:#12c3a5;--pri2:#ffb347;--ok:#34d27b;--bad:#ff6b6b;--tx:#effaf7;--mut:#8fa6a1;--line:rgba(255,255,255,.08)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;background:var(--bg);color:var(--tx);font-family:system-ui,"Segoe UI",Tahoma,"Noto Naskh Arabic",sans-serif;min-height:100vh;padding:0 0 90px}
header{padding:16px 16px 8px;display:flex;align-items:center;gap:10px}
header .ico{width:40px;height:40px;border-radius:12px;background:linear-gradient(150deg,var(--card2),var(--card));display:grid;place-items:center;font-size:1.2rem;border:1px solid var(--line)}
header b{font-size:1.05rem}
header small{display:block;color:var(--mut);font-size:.72rem}
main{padding:8px 14px;max-width:34rem;margin:auto}
.card{background:linear-gradient(160deg,var(--card),#0e1a19);border:1px solid var(--line);border-radius:16px;padding:14px;margin:12px 0}
.chip{display:inline-block;font-size:.72rem;padding:4px 10px;border-radius:99px;background:rgba(18,195,165,.14);color:#7ff0dc;border:1px solid rgba(18,195,165,.3)}
.q{font-size:1.02rem;line-height:1.9;margin:12px 0 4px;font-weight:600}
.opt{display:flex;align-items:center;gap:10px;width:100%;text-align:right;background:var(--card2);color:var(--tx);border:1px solid var(--line);border-radius:12px;padding:13px 14px;margin-top:9px;font:inherit;font-size:.95rem;transition:transform .2s,background .25s,border-color .25s}
.opt:active{transform:scale(.985)}
.opt .k{width:26px;height:26px;border-radius:8px;background:rgba(255,255,255,.07);display:grid;place-items:center;font-size:.78rem;color:var(--mut);flex:none}
.opt.ok{background:rgba(52,210,123,.16);border-color:rgba(52,210,123,.5)}
.opt.bad{background:rgba(255,107,107,.14);border-color:rgba(255,107,107,.5)}
.opt[disabled]{opacity:.9}
.btn{width:100%;border:0;border-radius:13px;padding:14px;font:inherit;font-weight:700;color:#06241a;background:linear-gradient(135deg,var(--pri),#0a9aa8);margin-top:12px;cursor:pointer}
.btn.sec{background:var(--card2);color:var(--tx);border:1px solid var(--line)}
.btn.p2{background:linear-gradient(135deg,var(--pri2),#e8890c);color:#2a1600}
.mut{color:var(--mut);font-size:.85rem;line-height:1.8}
.row{display:flex;align-items:center;justify-content:space-between;gap:8px}
.bar{height:9px;border-radius:99px;background:rgba(255,255,255,.09);overflow:hidden;margin-top:8px}
.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--pri2),var(--pri));border-radius:99px;transition:width .6s cubic-bezier(.22,1,.36,1)}
.kpi{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.kpi div{background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:14px;padding:12px;text-align:center}
.kpi b{display:block;font-size:1.5rem;background:linear-gradient(90deg,var(--pri2),var(--pri));-webkit-background-clip:text;background-clip:text;color:transparent}
.kpi span{color:var(--mut);font-size:.75rem}
.fb{margin-top:12px;font-size:.9rem;line-height:1.9;border-radius:12px;padding:10px 12px}
.fb.ok{background:rgba(52,210,123,.12);color:#a8f0c8}
.fb.bad{background:rgba(255,107,107,.12);color:#ffc9c9}
.subj{display:flex;align-items:center;justify-content:space-between;margin-top:14px;font-size:.9rem}
.empty{text-align:center;color:var(--mut);padding:26px 10px;font-size:.9rem;line-height:1.9}
.pill{font-size:.72rem;background:rgba(255,179,71,.14);color:#ffd39b;border:1px solid rgba(255,179,71,.3);padding:3px 9px;border-radius:99px}
nav{position:fixed;bottom:0;inset-inline:0;background:#0c1716;border-top:1px solid var(--line);display:flex;justify-content:space-around;padding:8px 4px}
nav button{background:none;border:0;color:var(--mut);font:inherit;font-size:.72rem;display:grid;gap:3px;justify-items:center;padding:6px 10px;cursor:pointer}
nav button.on{color:var(--pri)}
nav button span{height:20px;display:grid;place-items:center}
</style></head>
<body>
<header><div class="ico"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#12c3a5" stroke-width="1.7" stroke-linecap="round"><path d="M9 4.5a3 3 0 00-3 3 2.6 2.6 0 00-1.5 4.7A2.7 2.7 0 006 16.6 2.8 2.8 0 009 19h1.5V4.5H9z"/><path d="M15 4.5a3 3 0 013 3 2.6 2.6 0 011.5 4.7A2.7 2.7 0 0118 16.6 2.8 2.8 0 0115 19h-1.5V4.5H15z"/></svg></div><div><b>دفتر أخطائي</b><small>نسخة تجريبية — بيتعلم من غلطاتك</small></div></header>
<main id="app"></main>
<nav>
 <button data-v="home" class="on"><span><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 11l8-7 8 7"/><path d="M6 10v9h12v-9"/></svg></span>الرئيسية</button>
 <button data-v="test"><span><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 20h4l10-10-4-4L4 16v4z"/><path d="M13.5 6.5l4 4"/></svg></span>امتحن نفسي</button>
 <button data-v="review"><span><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 12a8 8 0 0113.7-5.7L20 8"/><path d="M20 4v4h-4"/><path d="M20 12a8 8 0 01-13.7 5.7L4 16"/><path d="M4 20v-4h4"/></svg></span>راجع أخطائي</button>
</nav>
<script>
var Q=[],ST=null,S={mode:'home',list:[],i:0,score:0,answered:0},KEY='fox_mistakes_v1';
function load(){try{return JSON.parse(localStorage.getItem(KEY))||{items:{}}}catch(e){return {items:{}}}}
function save(){try{localStorage.setItem(KEY,JSON.stringify(ST))}catch(e){}}
function items(){return Object.keys(ST.items).map(function(k){return ST.items[k]})}
function shuffle(a){a=a.slice();for(var i=a.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=a[i];a[i]=a[j];a[j]=t}return a}
function el(h){var d=document.createElement('div');d.innerHTML=h;return d.firstElementChild}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
async function boot(){
 ST=load();
 try{var r=await fetch('/api/quiz_q',{credentials:'same-origin'});Q=await r.json();if(!Array.isArray(Q))Q=[]}catch(e){Q=[]}
 paint();
}
function stats(){
 var it=items(),by={},tot=0,mas=0;
 it.forEach(function(x){var s=x.subject||'غير محدد';by[s]=by[s]||{m:0,n:0};by[s].n++;if(x.mastered)by[s].m++;tot++;if(x.mastered)mas++});
 return {by:by,total:tot,mastered:mas};
}
function viewHome(){
 var s=stats(),pct=s.total?Math.round(s.mastered/s.total*100):0;
 var subs=Object.keys(s.by).map(function(k){return [k,s.by[k]]}).sort(function(a,b){return (a[1].m/a[1].n)-(b[1].m/b[1].n)});
 var weakest=subs.length?subs[0][0]:'';
 var h='<div class="card"><div class="kpi"><div><b>'+pct+'%</b><span>نسبة إتقانك</span></div><div><b>'+s.total+'</b><span>سؤال في دفترك</span></div></div>'
  +'<div class="bar"><i style="width:'+pct+'%"></i></div>'
  +'<p class="mut" style="margin-top:10px">'+(s.total?('أضعف مادة عندك دلوقتي: <b style="color:#ffd39b">'+esc(weakest)+'</b> — راجعها الأول.'):'لسه مفيش أخطاء مسجلة. امتحن نفسك ١٠ أسئلة وأنا هبدأ أجمع اللي بتغلط فيه.')+'</p></div>';
 if(subs.length){
  h+='<div class="card"><b style="font-size:.95rem">إتقانك في كل مادة</b>';
  subs.forEach(function(x){var k=x[0],v=x[1],p=Math.round(v.m/v.n*100);
   h+='<div class="subj"><span>'+esc(k)+'</span><span class="mut">'+v.m+'/'+v.n+'</span></div><div class="bar"><i style="width:'+p+'%"></i></div>'});
  h+='</div>';
 }
 h+='<button class="btn" onclick="startTest()">امتحن نفسي — ١٠ أسئلة</button>';
 if(s.total)h+='<button class="btn sec" onclick="startReview()">راجع أخطائي ('+s.total+')</button>';
 document.getElementById('app').innerHTML=h;
}
function startTest(){
 if(!Q.length){document.getElementById('app').innerHTML='<div class="card empty">مفيش أسئلة متاحة دلوقتي.</div>';return}
 S={mode:'test',list:shuffle(Q).slice(0,10),i:0,score:0,answered:0};paint();
}
function startReview(){
 var it=items().filter(function(x){return !x.mastered});
 if(!it.length){document.getElementById('app').innerHTML='<div class="card empty">مفيش أخطاء محتاجة مراجعة<br>امتحن نفسك تاني.</div>';return}
 S={mode:'review',list:shuffle(it),i:0,score:0,answered:0};paint();
}
function findQ(x){for(var i=0;i<Q.length;i++){if(Q[i].id===x.id)return Q[i]}return null}
function viewQuestion(){
 var it=S.list[S.i];
 var q=S.mode==='review'?(findQ(it)||it):it;
 if(!q){viewResult();return}
 var opts=[q.a,q.b,q.c,q.d].map(function(t,i){return {t:t,i:i}});
 var h='<div class="card"><div class="row"><span class="chip">'+esc(q.subject)+'</span><span class="mut">'+(S.i+1)+' / '+S.list.length+'</span></div>'
  +'<div class="q">'+esc(q.q)+'</div><div id="opts"></div><div id="fb"></div></div>';
 document.getElementById('app').innerHTML=h;
 var box=document.getElementById('opts');
 opts.forEach(function(o){
  var b=el('<button class="opt"><span class="k">'+['أ','ب','ج','د'][o.i]+'</span><span>'+esc(o.t)+'</span></button>');
  b.onclick=function(){answer(q,o.i,box)};box.appendChild(b);
 });
}
function answer(q,pick,box){
 var btns=[].slice.call(box.children);
 btns.forEach(function(b){b.disabled=true});
 var correct=+q.correct;
 btns[correct].classList.add('ok');
 var right=pick===correct;
 if(!right)btns[pick].classList.add('bad');
 var fb=document.getElementById('fb');
 if(right){
  fb.className='fb ok';fb.textContent='صح';
  if(S.mode==='review'){var k='q'+q.id;if(ST.items[k]){ST.items[k].mastered=1;save()}}
  S.score++;
 }else{
  fb.className='fb bad';fb.textContent='غلط — الصح: '+['أ','ب','ج','د'][correct]+') '+[q.a,q.b,q.c,q.d][correct];
  if(S.mode==='test'){
   var k2='q'+q.id;
   ST.items[k2]={id:q.id,subject:q.subject,q:q.q,a:q.a,b:q.b,c:q.c,d:q.d,correct:correct,level:q.level||1,mastered:0,ts:Date.now()};
   save();
   fb.textContent+=' — اتضاف لدفتر أخطائك';
  }
 }
 S.answered++;
 var next=el('<button class="btn">'+(S.i+1<S.list.length?'السؤال اللي بعده':'خلصت')+'</button>');
 next.onclick=function(){S.i++;if(S.i>=S.list.length)viewResult();else viewQuestion()};
 fb.appendChild(document.createElement('div')).appendChild(next);
}
function viewResult(){
 var pct=S.list.length?Math.round(S.score/S.list.length*100):0;
 var h='<div class="card"><b style="font-size:1.1rem">خلصت — '+S.score+' من '+S.list.length+'</b>'
  +'<div class="bar"><i style="width:'+pct+'%"></i></div>'
  +'<p class="mut" style="margin-top:12px">'+(S.mode==='test'?'اللي غلطت فيه بقى في دفترك، وهيرجعلك تاني في المراجعة.':'اللي جاوبته صح المرة دي اتعلّم «اتقنته».')+'</p></div>'
  +'<button class="btn" onclick="paint()">الرئيسية</button>';
 if(S.mode==='test')h+='<button class="btn p2" onclick="startReview()">راجع اللي غلطت فيه</button>';
 document.getElementById('app').innerHTML=h;
}
function paint(){
 var v=S&&S.mode!=='home'?(S.i>=S.list.length?'result':'q'):'home';
 document.querySelectorAll('nav button').forEach(function(b){b.classList.toggle('on',(b.dataset.v==='home'&&v==='home'))});
 if(v==='home')return viewHome();
 if(v==='result')return viewResult();
 return viewQuestion();
}
document.querySelectorAll('nav button').forEach(function(b){
 b.onclick=function(){
  if(b.dataset.v==='home'){S={mode:'home'};return viewHome()}
  if(b.dataset.v==='test')return startTest();
  return startReview();
 };
});
boot();
</script>
</body></html>
'''


PRANK = r'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tunify | النسخة المعدّلة 😎</title>
<meta name="theme-color" content="#08060e">
<style>
:root{--bg:#08060e;--tx:#fff3f7;--mu:#b9acc4;--p:#ff4d7d;--v:#7a5cff;--o:#ff8a4c}
*{box-sizing:border-box;margin:0}
body{font-family:system-ui,-apple-system,"Segoe UI",Tahoma,"Noto Naskh Arabic","Noto Sans Arabic",sans-serif;background:var(--bg);color:var(--tx);min-height:100vh;overflow-x:hidden}
a{color:inherit;text-decoration:none}
.bg{position:fixed;inset:0;z-index:-2;overflow:hidden}
.bg i{position:absolute;border-radius:50%;filter:blur(100px);opacity:.45;animation:fl 18s ease-in-out infinite alternate}
.bg i:nth-child(1){width:44vw;height:44vw;background:var(--p);top:-12vw;left:-8vw}
.bg i:nth-child(2){width:40vw;height:40vw;background:var(--v);bottom:-14vw;right:-8vw;animation-delay:-7s}
.bg i:nth-child(3){width:24vw;height:24vw;background:var(--o);top:45%;left:42%;opacity:.18;animation-delay:-12s}
@keyframes fl{to{transform:translate(7vw,6vw) scale(1.25)}}
.wrap{max-width:960px;margin:0 auto;padding:22px 20px 60px}
nav{display:flex;align-items:center;gap:14px;justify-content:space-between;padding:6px 0 26px}
.logo{display:flex;align-items:center;gap:9px;font-weight:700;font-size:1.15rem}
.logo .appico{width:30px;height:30px;border-radius:9px;display:block}
.logo .dot{width:26px;height:26px;border-radius:9px;background:linear-gradient(135deg,var(--p),var(--v));display:grid;place-items:center;color:#fff}
.logo .dot svg{width:15px;height:15px}
nav .links{display:none;gap:18px;color:var(--mu);font-size:.9rem}
@media(min-width:640px){nav .links{display:flex}}
.badge svg{width:14px;height:14px;flex:none}
.badge{display:inline-flex;align-items:center;gap:8px;font-size:.75rem;padding:7px 13px;border-radius:999px;background:rgba(255,77,125,.13);border:1px solid rgba(255,77,125,.35);color:#ffb3c7;margin-bottom:16px}
h1{font-size:clamp(1.75rem,6.8vw,3.2rem);line-height:1.28;font-weight:700;letter-spacing:0;padding-inline-start:12px;padding-inline-end:2px;overflow-wrap:break-word}
h1 .grad{background:linear-gradient(120deg,var(--p),var(--v) 60%,var(--o));-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--mu);font-size:1rem;line-height:1.9;margin:16px 0 24px;max-width:34rem}
.cta{display:flex;flex-wrap:wrap;gap:12px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:9px;padding:15px 24px;border-radius:16px;font-weight:700;font-size:.98rem;border:0;cursor:pointer;transition:transform .18s}
.btn:active{transform:scale(.97)}
.btn.p{background:linear-gradient(135deg,var(--p),var(--v));color:#fff;box-shadow:0 12px 34px rgba(255,77,125,.3)}
.btn.g{background:rgba(255,255,255,.07);color:var(--tx);border:1px solid rgba(255,255,255,.13)}
.player{margin:34px 0 10px;border-radius:22px;padding:18px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.1);display:flex;align-items:center;gap:14px}
.cover{width:56px;height:56px;border-radius:14px;background:linear-gradient(135deg,var(--v),var(--p));display:grid;place-items:center;color:#fff;flex:none}
.cover img{width:100%;height:100%;object-fit:cover;border-radius:14px}
.player .meta{flex:1;min-width:0}
.player .meta b{display:block;font-size:.98rem}
.player .meta small{color:var(--mu);font-size:.8rem}
.bar{height:5px;border-radius:99px;background:rgba(255,255,255,.13);margin-top:9px;overflow:hidden}
.bar i{display:block;height:100%;width:38%;background:linear-gradient(90deg,var(--p),var(--v));animation:sh 6s linear infinite alternate}
@keyframes sh{to{width:92%}}
.play{width:46px;height:46px;border-radius:50%;background:linear-gradient(135deg,var(--p),var(--v));display:grid;place-items:center;border:0;color:#fff;font-size:1rem;cursor:pointer;flex:none}
h2{font-size:1.35rem;margin:44px 0 18px}
.grid{display:grid;gap:14px}
@media(min-width:640px){.grid{grid-template-columns:repeat(3,1fr)}}
.card{background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.09);border-radius:18px;padding:18px}
.card .ico{width:22px;height:22px;margin-bottom:12px;color:#ff8fae;display:block}
.card .ico svg{width:100%;height:100%}
.card b{display:block;margin-bottom:7px}
.card p{color:var(--mu);font-size:.87rem;line-height:1.8}
.vers{display:grid;gap:10px}
.ver{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 16px;border-radius:14px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);font-size:.88rem}
.ver span{color:var(--mu)}
.ver b{color:#ffb3c7;font-weight:700}
footer{margin-top:52px;padding-top:22px;border-top:1px solid rgba(255,255,255,.08);color:var(--mu);font-size:.82rem;display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center}
.joke{position:fixed;inset:0;background:rgba(6,4,12,.92);display:none;place-items:center;text-align:center;padding:26px;z-index:9}
.joke.on{display:grid}
.joke b{font-size:1.6rem;display:block;margin-bottom:10px}
.joke p{color:var(--mu);line-height:1.9}
.joke button{margin-top:20px}
</style>
</head>
<body>
<div class="bg"><i></i><i></i><i></i></div>
<div class="wrap">
  <nav>
    <div class="logo"><img class="appico" src="data:image/png;base64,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" alt="Tunify"> Tunify</div>
    <div class="links"><a href="#feat">المميزات</a><a href="#vers">الإصدارات</a><a href="#dl">حمّل</a></div>
  </nav>

  <div class="badge"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 8v6M12 17h.01"/><circle cx="12" cy="12" r="9"/></svg> النسخة المعدّلة — تعديل بسيط من صاحبك</div>
  <h1>برنامج أغاني <span class="grad">مجاني</span><br>بس مش بتاعك</h1>
  <p class="sub">تونيفاي برنامج أغاني شبه سبوتيفاي، مجاني بالكامل ومن غير إعلانات… لأن مفيش حد دفع فيه حاجة. النسخة دي زيها بالظبط، بس بتقول الحقيقة.</p>

  <div class="cta" id="dl">
    <a class="btn p" href="https://rafiq-production-0de9ab5c.up.railway.app" target="_blank" rel="noopener">حمّل آخر إصدار</a>
    <button class="btn g" onclick="document.getElementById('jk').classList.add('on')">شوف الكود على GitHub</button>
  </div>

  <div class="player">
    <div class="cover"><img src="data:image/png;base64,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" alt=""></div>
    <div class="meta">
      <b>أغنيتك المفضلة</b>
      <small id="pl">بيحضّر… ٣ ثواني إعلان بس</small>
      <div class="bar"><i></i></div>
    </div>
    <button class="play" onclick="pl()">▶</button>
  </div>

  <h2 id="feat">المميزات</h2>
  <div class="grid">
    <div class="card"><div class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 7h12M6 12h12M9 17h6"/></svg></div><b>أغاني بلاش</b><p>مجاني بالكامل. ومش محتاج اشتراك، ولا كارت، ولا حتى تسأل صاحب التطبيق.</p></div>
    <div class="card"><div class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M4 9v6h3l5 4V5L7 9H4z"/><path d="M16 9l4 6M20 9l-4 6"/></svg></div><b>من غير إعلانات</b><p>الأغنية بتشتغل ومحدش بيقطع عليك… إلا لما الإعلان يخلص.</p></div>
    <div class="card"><div class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 9a6 6 0 1112 0c0 4 1.5 5.5 1.5 5.5H4.5S6 13 6 9z"/><path d="M10 19a2 2 0 004 0"/></svg></div><b>تحديثات بتوصلك</b><p>أي إصدار جديد بينزل أول ما صاحبه يزهق ويعمل واحد.</p></div>
  </div>

  <h2 id="vers">الإصدارات القديمة</h2>
  <div class="vers">
    <div class="ver"><b>v0.0.1</b><span>أول محاولة — الصوت مكانش بيطلع</span></div>
    <div class="ver"><b>v0.0.2</b><span>صلّح اللوجو وبس</span></div>
    <div class="ver"><b>v1.0.0</b><span>قال للناس «نزّلوه»</span></div>
    <div class="ver"><b>v3.6.0</b><span>النسخة اللي بعتها لصاحبك</span></div>
  </div>

  <footer>
    <span>من عمل صاحب حساب <b>@k.a.juniors</b></span>
    <span>النسخة المعدّلة: من صاحبك اللي بيعمل تطبيقات أحسن</span>
  </footer>
</div>

<div class="joke" id="jk">
  <div>
    <b>الكود سري يا مالك</b>
    <p>بس بيني وبينك… تطبيق صاحبك أحسن.</p>
    <button class="btn p" onclick="document.getElementById('jk').classList.remove('on')">طيب خلاص</button>
  </div>
</div>

<script>
var lines=["بيحضّر… ٣ ثواني إعلان بس","الإعلان خلص؟ لأ لسه","بيحاول يجيب الأغنية… مش لاقيها","بيحاول تاني… برضه مش لاقيها","خلاص اسمع حاجة تانية"];
var i=0;
function pl(){var e=document.getElementById('pl');i=(i+1)%lines.length;e.textContent=lines[i];}
setInterval(function(){if(i>0)pl();},3200);
</script>
</body>
</html>
'''


SEC_HEADERS = [
    ("X-Content-Type-Options", "nosniff"),
    ("Referrer-Policy", "no-referrer"),
    ("X-Frame-Options", "DENY"),
    ("Cache-Control", "no-store"),
    ("Content-Security-Policy",
     "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
     "img-src 'self' data: https://cdn-images.dzcdn.net https://e-cdns-images.dzcdn.net; "
     "media-src 'self' https://cdnt-preview.dzcdn.net https://cdns-preview-1.dzcdn.net; "
     "connect-src 'self'; manifest-src 'self'; worker-src 'self'; "
     "font-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"),
]


# ---------------------------------------------------------------- تصدير / استيراد
def export_data(con, uid):
    out = {}
    for t, cols in COLS.items():
        names = ",".join(cols)
        rows = con.execute(f"SELECT {names} FROM {t} WHERE user_id=? ORDER BY id", (uid,)).fetchall()
        out[t] = [dict(r) for r in rows]
    out["settings"] = {r["k"]: r["v"] for r in
                       con.execute("SELECT k,v FROM user_settings WHERE user_id=?", (uid,))}
    out["notes"] = [dict(r) for r in con.execute(
        "SELECT text,created FROM notes WHERE user_id=? ORDER BY id", (uid,))]
    return {"app": "bac-companion", "version": 3,
            "exported": datetime.datetime.now().isoformat(timespec="seconds"), "data": out}


def import_data(con, uid, payload):
    data = payload.get("data")
    mode = payload.get("mode")
    if not isinstance(data, dict) or mode not in ("merge", "replace"):
        raise ValueError("ملف غير صحيح")
    for t in COLS:
        rows = data.get(t, [])
        if not isinstance(rows, list) or len(rows) > 5000:
            raise ValueError("بيانات كتير أو غير صحيحة")
    nrows = data.get("notes", [])
    if not isinstance(nrows, list) or len(nrows) > 5000:
        raise ValueError("بيانات كتير أو غير صحيحة")
    if mode == "replace":
        for t in COLS:
            con.execute(f"DELETE FROM {t} WHERE user_id=?", (uid,))
        con.execute("DELETE FROM notes WHERE user_id=?", (uid,))
        con.execute("DELETE FROM user_settings WHERE user_id=?", (uid,))
    added, skipped = {}, 0
    for t in COLS:
        names = list(COLS[t])
        existing = set()
        if mode == "merge":
            for r in con.execute(f"SELECT {','.join(names)} FROM {t} WHERE user_id=?", (uid,)):
                existing.add(tuple(r))
        batch = []
        for raw in data.get(t, []):
            try:
                row = clean(t, raw)
            except (ValueError, TypeError):
                skipped += 1
                continue
            vals = tuple(row[c] for c in names)
            if vals in existing:
                skipped += 1
                continue
            existing.add(vals)
            batch.append((uid,) + vals)
        if batch:
            con.executemany(f"INSERT INTO {t}(user_id,{','.join(names)}) VALUES(?,{','.join('?' * len(names))})", batch)
        added[t] = len(batch)
    seen_n = set()
    if mode == "merge":
        seen_n = {(r["text"], r["created"]) for r in
                  con.execute("SELECT text,created FROM notes WHERE user_id=?", (uid,))}
    nbatch = []
    for raw in nrows:
        if not isinstance(raw, dict):
            skipped += 1
            continue
        txt = str(raw.get("text") or "").strip()
        cr = str(raw.get("created") or "").strip()[:25]
        if not txt or len(txt) > 2000:
            skipped += 1
            continue
        if not re.match(r"^\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}", cr):
            cr = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if (txt, cr) in seen_n:
            skipped += 1
            continue
        seen_n.add((txt, cr))
        nbatch.append((uid, txt, cr))
    if nbatch:
        con.executemany("INSERT INTO notes(user_id,text,created) VALUES(?,?,?)", nbatch)
    added["notes"] = len(nbatch)
    st = data.get("settings", {})
    if isinstance(st, dict):
        verb = "INSERT OR REPLACE" if mode == "replace" else "INSERT OR IGNORE"
        for k, v in list(st.items())[:300]:
            if isinstance(k, str) and KEY_RE.match(k) and isinstance(v, (str, int, float)) and len(str(v)) <= 20000:
                con.execute(f"{verb} INTO user_settings(user_id,k,v) VALUES(?,?,?)", (uid, k, str(v)))
    return {"added": added, "skipped": skipped}


# ---------------------------------------------------------------- السيرفر
_CACHE = {}
_ASSETS = None
_ASSETS_LOCK = threading.Lock()
_TAG_RE = re.compile(r"<(script|style)\b([^>]*)>", re.I)


def _css_strip(css):
    """بيشيل تعليقات CSS من غير ما يلمس النصوص اللي بين الكوتيشن."""
    out, i, n, q = [], 0, len(css), None
    while i < n:
        c = css[i]
        if q:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(css[i + 1])
                i += 2
                continue
            if c == q:
                q = None
            i += 1
            continue
        if c in "\"'":
            q = c
            out.append(c)
            i += 1
            continue
        if c == "/" and css.startswith("/*", i):
            j = css.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def _pack(raw, ctype):
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    return {"raw": raw, "gz": gzip.compress(raw, 9), "ctype": ctype,
            "etag": '"' + hashlib.sha1(raw).hexdigest()[:16] + '"'}


def _split_html(html):
    """بيطلّع الـ<style> والـ<script> من الصفحة لملفين ثابتين (بالترتيب الأصلي بالظبط)."""
    body_at = html.find("<body")
    if body_at < 0:
        raise ValueError("no body")
    out, css_parts, js_parts, pos = [], [], [], 0
    while True:
        m = _TAG_RE.search(html, pos)
        if not m:
            out.append(html[pos:])
            break
        tag = m.group(1).lower()
        end = html.find("</%s>" % tag, m.end())
        if end < 0:
            raise ValueError("unclosed " + tag)
        close = end + len(tag) + 3
        attrs = m.group(2)
        body = html[m.end():end]
        out.append(html[pos:m.start()])
        keep = "data-inline" in attrs or "src=" in attrs
        if tag == "script" and m.start() < body_at:
            keep = True          # سكريبت الثيم الصغير في الهيد يفضل inline
        if keep:
            out.append(html[m.start():close])
        elif tag == "style":
            css_parts.append(_css_strip(body))
        else:
            js_parts.append(body)
        pos = close
    shell = "".join(out)
    css = "\n".join(css_parts)
    js = "\n;\n".join(js_parts)
    return shell, css, js


def _build_assets():
    A = {}
    try:
        shell, css, js = _split_html(HTML)
        ch = hashlib.sha1(css.encode("utf-8")).hexdigest()[:10]
        jh = hashlib.sha1(js.encode("utf-8")).hexdigest()[:10]
        cp, jp = "/a/app.%s.css" % ch, "/a/app.%s.js" % jh
        tags = '<link rel="stylesheet" href="%s">\n<script defer src="%s"></script>\n' % (cp, jp)
        if "</head>" not in shell:
            raise ValueError("no head")
        shell = shell.replace("</head>", tags + "</head>", 1)
        A["/"] = _pack(shell, "text/html; charset=utf-8")
        A[cp] = _pack(css, "text/css; charset=utf-8")
        A[jp] = _pack(js, "application/javascript; charset=utf-8")
        pre = ["/", cp, jp]
    except Exception as e:           # لو التقسيم فشل لأي سبب: نرجع للصفحة الواحدة القديمة
        print("!! asset split failed, serving single page:", e)
        A["/"] = _pack(HTML, "text/html; charset=utf-8")
        pre = ["/"]
    pre += ["/manifest.webmanifest", "/icon-192.png", "/icon-512.png"]
    build = hashlib.sha1((A["/"]["etag"] + APP_VERSION + "".join(sorted(A))).encode()).hexdigest()[:10]
    sw = SW.replace("__V__", "fox-" + build).replace("__PRE__", json.dumps(pre))
    A["/sw.js"] = _pack(sw, "application/javascript; charset=utf-8")
    return A


def _assets():
    global _ASSETS
    if _ASSETS is None:
        with _ASSETS_LOCK:
            if _ASSETS is None:
                _ASSETS = _build_assets()
    return _ASSETS


def _cached(name, builder):
    if name not in _CACHE:
        raw = builder()
        _CACHE[name] = (raw, gzip.compress(raw, 9), '"' + hashlib.sha1(raw).hexdigest()[:16] + '"')
    return _CACHE[name]


def _html():
    a = _assets()["/"]
    return (a["raw"], a["gz"])


def _static(name):
    for base in (HERE, DATA_DIR) if DATA_DIR else (HERE,):
        fp = os.path.join(base, name)
        if os.path.exists(fp):
            return _cached(name, lambda: open(fp, "rb").read())
    return None


_CQ_JSON = None


def _cq_json():
    """أسئلة المنهج ثابتة: بنحوّلها JSON مرة واحدة بس."""
    global _CQ_JSON
    if _CQ_JSON is None:
        _CQ_JSON = json.dumps(load_curriculum(), ensure_ascii=False, separators=(",", ":")).encode("utf-8")[1:-1]
    return _CQ_JSON


def backup_db(keep=3):
    try:
        if not os.path.exists(DB):
            return
        fr = _free_bytes()
        if fr is not None and fr < os.path.getsize(DB) * 3 + MIN_FREE_BYTES:
            return          # المساحة قليلة: النسخة الاحتياطية متستاهلش نكسّر بيها السيرفر
        d = _bak_dir()
        os.makedirs(d, exist_ok=True)
        dst = os.path.join(d, "bac-" + datetime.date.today().isoformat() + ".db")
        if os.path.exists(dst):
            return
        tmp = dst + ".tmp"
        src = db()
        out = sqlite3.connect(tmp)
        try:
            src.backup(out)
        finally:
            out.close()
            src.close()
        os.replace(tmp, dst)
        olds = sorted(f for f in os.listdir(d) if f.startswith("bac-") and f.endswith(".db"))
        for f in olds[:-keep]:
            os.remove(os.path.join(d, f))
    except Exception:
        pass


# ---- 8) موسيقى: مكتبة أغاني محلية (الملفات في فولدر music جنب التطبيق)
MUSIC_DIR = os.environ.get("APP_MUSIC") or (os.path.join(DATA_DIR, "music") if DATA_DIR else os.path.join(HERE, "music"))
LEGACY_MUSIC_DIR = os.path.join(HERE, "music")   # أغاني النسخ القديمة (لو كانت هناك) لسه بتتشغل
MUSIC_MAX = 30_000_000      # أقصى حجم للطلب الواحد (بايت، بعد base64)
MUSIC_LIMIT = 22_000_000    # أقصى حجم للأغنية نفسها


def _env_mb(name, default):
    try:
        return int(float(os.environ.get(name, default)) * 1_048_576)
    except ValueError:
        return int(default * 1_048_576)


MUSIC_USER_QUOTA = _env_mb("MUSIC_USER_QUOTA_MB", 160)     # سقف أغاني كل مستخدم
MUSIC_TOTAL_QUOTA = _env_mb("MUSIC_TOTAL_QUOTA_MB", 320)   # سقف كل الأغاني على السيرفر
MIN_FREE_BYTES = _env_mb("MIN_FREE_MB", 40)                # حد أدنى فاضي على الديسك
TARGET_KBPS = 96
FFMPEG = shutil.which("ffmpeg") if os.environ.get("MUSIC_TRANSCODE", "1") != "0" else None
FFPROBE = shutil.which("ffprobe")
_UPLOAD_SEM = threading.Semaphore(1)   # رفع واحد في المرة: بيحمي الرامات (500 م.ب)
MUSIC_EXT = {".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".mp4": "audio/mp4",
             ".ogg": "audio/ogg", ".oga": "audio/ogg", ".opus": "audio/ogg",
             ".wav": "audio/wav", ".webm": "audio/webm", ".aac": "audio/aac",
             ".flac": "audio/flac"}
MUSIC_NAME = re.compile(r"^[a-f0-9]{16,64}\.[a-z0-9]{2,5}$")


class QuietServer(ThreadingHTTPServer):
    request_queue_size = 64
    daemon_threads = True
    # الصوت بيتقطع لوحده لما تقفل الصفحة — من غير ما يطبع Traceback في الترمنال
    def handle_error(self, request, client_address):
        e = sys.exc_info()[1]
        if isinstance(e, (BrokenPipeError, ConnectionResetError)):
            return
        ThreadingHTTPServer.handle_error(self, request, client_address)


def music_path(fname):
    if not MUSIC_NAME.match(fname or ""):
        return None
    p = os.path.join(MUSIC_DIR, fname)
    if not os.path.exists(p) and LEGACY_MUSIC_DIR != MUSIC_DIR:
        q = os.path.join(LEGACY_MUSIC_DIR, fname)
        if os.path.exists(q):
            return q
    return p


class QuotaError(Exception):
    pass


def music_usage(con, uid):
    mine = con.execute("SELECT COALESCE(SUM(size),0) FROM music WHERE user_id=?", (uid,)).fetchone()[0]
    tot = con.execute("SELECT COALESCE(SUM(size),0) FROM music").fetchone()[0]
    return int(mine), int(tot)


def music_check_quota(con, uid, incoming):
    mine, tot = music_usage(con, uid)
    if mine + incoming > MUSIC_USER_QUOTA:
        raise QuotaError("وصلت للحد الأقصى لمساحة أغانيك (%d م.ب). امسح أغاني قديمة الأول" % (MUSIC_USER_QUOTA // 1_048_576))
    if tot + incoming > MUSIC_TOTAL_QUOTA:
        raise QuotaError("مساحة الأغاني على السيرفر اتملت")
    fr = _free_bytes()
    if fr is not None and fr - incoming < MIN_FREE_BYTES:
        raise QuotaError("مساحة السيرفر قربت تخلص، مينفعش نرفع أغاني دلوقتي")


def music_meta(name, artist, title):
    base = os.path.splitext(os.path.basename(name))[0].strip()[:120]
    artist = str(artist or "").strip()[:80]
    if not artist and " - " in base:
        p1, p2 = base.split(" - ", 1)
        if p1.strip() and p2.strip():
            artist, base = p1.strip()[:80], p2.strip()
    title = str(title or "").strip()[:120] or base or "أغنية"
    return title, artist


def _rm(*paths):
    for p in paths:
        try:
            os.remove(p)
        except OSError:
            pass


def _probe_kbps(fp):
    if not FFPROBE:
        return None
    try:
        r = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=bit_rate",
                            "-of", "default=nw=1:nk=1", fp], capture_output=True, text=True, timeout=20)
        for tok in r.stdout.split():
            if tok.isdigit():
                return int(tok) // 1000
    except Exception:
        pass
    return None


def _transcode(src, dst):
    """MP3 بـ96kbps (مع الغلاف والتاجات لو موجودة). بيرجّع True لو نجح."""
    base = [FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-threads", "1", "-i", src]
    tail = ["-c:a", "libmp3lame", "-b:a", "%dk" % TARGET_KBPS, "-map_metadata", "0", "-id3v2_version", "3", "-f", "mp3", dst]
    for maps in (["-map", "0:a:0", "-map", "0:v:0?", "-c:v", "copy"], ["-map", "0:a:0", "-vn"]):
        try:
            r = subprocess.run(base + maps + tail, capture_output=True, timeout=240,
                               preexec_fn=(lambda: os.nice(10)) if hasattr(os, "nice") else None)
            if r.returncode == 0 and os.path.exists(dst) and os.path.getsize(dst) > 1024:
                return True
        except Exception:
            pass
        _rm(dst)
    return False


def music_store_file(part, ext):
    """part: ملف مؤقت جوه MUSIC_DIR. بيرجّع (اسم_الملف_النهائي, الحجم). لو ffmpeg موجود بيضغطه 96kbps."""
    token = secrets.token_hex(16)
    out, fext = part, ext
    if FFMPEG:
        kb = _probe_kbps(part)
        if kb is None or kb > TARGET_KBPS + 16:
            dst = os.path.join(MUSIC_DIR, token + ".tmp")
            if _transcode(part, dst) and os.path.getsize(dst) < os.path.getsize(part) * 0.92:
                _rm(part)
                out, fext = dst, ".mp3"
            else:
                _rm(dst)
    fname = token + fext
    final = os.path.join(MUSIC_DIR, fname)
    os.replace(out, final)
    return fname, os.path.getsize(final)

# MUSIC_COVERS_V1
_COVER_MAX = 5_000_000

def _syn(b):
    if any(x >= 128 for x in b):
        raise ValueError('bad ID3 size')
    n = 0
    for x in b:
        n = (n << 7) | x
    return n

def _image(b):
    if b.startswith(b'\xff\xd8\xff'): return 'image/jpeg'
    if b.startswith(b'\x89PNG\r\n\x1a\n'): return 'image/png'
    if b.startswith((b'GIF87a', b'GIF89a')): return 'image/gif'
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP': return 'image/webp'

def _apic(fp):
    with open(fp, 'rb') as f:
        h = f.read(10)
        if len(h) != 10 or h[:3] != b'ID3' or h[3] not in (3, 4): return b''
        v, flags, size = h[3], h[5], _syn(h[6:10])
        if not 10 <= size <= 10_000_000: return b''
        tag = f.read(size)
    if v == 3 and flags & 128: tag = tag.replace(b'\xff\x00', b'\xff')
    i = 0
    if flags & 64:
        i = _syn(tag[:4]) if v == 4 else 4 + int.from_bytes(tag[:4], 'big')
        if i < 6: return b''
    fallback = b''
    while i + 10 <= len(tag):
        frame = tag[i:i+10]
        if not frame[0]: break
        size = _syn(frame[4:8]) if v == 4 else int.from_bytes(frame[4:8], 'big')
        end = i + 10 + size
        if end > len(tag): break
        f = tag[i+10:end] if frame[:4] == b'APIC' and size <= _COVER_MAX + 4096 else b''
        i = end
        fl = frame[9]
        if not f or fl & (12 if v == 4 else 192): continue
        if v == 4:
            if fl & 2 or flags & 128: f = f.replace(b'\xff\x00', b'\xff')
            f = f[bool(fl & 64) + 4 * bool(fl & 1):]
        elif fl & 32: f = f[1:]
        if not f or f[0] > 3: continue
        j = f.find(b'\0', 1) + 1
        if not 1 < j < len(f) or f[1:j-1] == b'-->': continue
        kind, d = f[j], f[j+1:]
        if f[0] in (1, 2):
            j = 0
            while j + 1 < len(d) and d[j:j+2] != b'\0\0': j += 2
            b = d[j+2:]
        else:
            _, _, b = d.partition(b'\0')
        if len(b) <= _COVER_MAX and _image(b):
            if kind == 3: return b
            if not fallback: fallback = b
    return fallback

def _cover(fp):
    if not fp or not fp.endswith('.mp3'): return b''
    cache = fp + '.cover'
    stamp = os.stat(fp).st_mtime_ns
    try:
        if os.stat(cache).st_mtime_ns >= stamp:
            with open(cache, 'rb') as f: return f.read(_COVER_MAX)
    except OSError:
        pass
    try:
        b = _apic(fp)
    except ValueError:
        b = b''
    tmp = cache + '.' + secrets.token_hex(4)
    try:
        with open(tmp, 'xb') as f: f.write(b)
        if os.stat(fp).st_mtime_ns == stamp: os.replace(tmp, cache)
    except OSError:
        pass
    finally:
        try: os.unlink(tmp)
        except OSError: pass
    return b

TR_LANGS = {"ar", "en", "fr", "de", "es", "it", "tr", "ru", "pt", "nl", "el", "fa", "ur", "he", "hi",
            "zh-CN", "ja", "ko"}
_TR_CACHE = {}
_TR_RATE = {}


class TranslateError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg)
        self.code = code


def tr_detect(text):
    if re.search(r"[\u0600-\u06FF]", text):
        return "ar"
    if re.search(r"[\u0400-\u04FF]", text):
        return "ru"
    if re.search(r"[\u4e00-\u9fff]", text):
        return "zh-CN"
    if re.search(r"[\u3040-\u30ff]", text):
        return "ja"
    if re.search(r"[\uac00-\ud7af]", text):
        return "ko"
    if re.search(r"[\u0590-\u05FF]", text):
        return "he"
    if re.search(r"[\u0900-\u097F]", text):
        return "hi"
    return "en"


def tr_fetch(text, src, dst):
    """بيكلّم MyMemory (مجاني، من غير مفتاح). معزولة في دالة علشان تتبدّل أو تتجرّب بسهولة."""
    q = urlencode({"q": text, "langpair": "%s|%s" % (src, dst)})
    req = urllib.request.Request("https://api.mymemory.translated.net/get?" + q,
                                 headers={"User-Agent": "bac-companion/5"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            data = json.loads(r.read(300_000).decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raise TranslateError(502, "خدمة الترجمة رجّعت خطأ (%s)" % e.code)
    except (urllib.error.URLError, TimeoutError, OSError):
        raise TranslateError(503, "السيرفر مفيش عنده نت، الترجمة محتاجة اتصال بالإنترنت")
    except ValueError:
        raise TranslateError(502, "رد غير مفهوم من خدمة الترجمة")
    out = str((data.get("responseData") or {}).get("translatedText") or "")
    try:
        status = int(data.get("responseStatus") or 0)
    except (TypeError, ValueError):
        status = 0
    if status == 429 or "MYMEMORY WARNING" in out.upper():
        raise TranslateError(429, "خلّصت حد الترجمة المجاني النهاردة، جرّب بكرة")
    if status != 200 or not out.strip():
        raise TranslateError(502, "مقدرتش أترجم النص ده")
    import html as _hmod
    return _hmod.unescape(out)


def tr_translate(uid, text, src, dst):
    text = str(text or "").strip()
    if not text:
        raise TranslateError(400, "اكتب نص الأول")
    if len(text) > 500:
        raise TranslateError(400, "النص طويل (الحد 500 حرف)")
    if dst not in TR_LANGS:
        raise TranslateError(400, "اللغة المطلوبة مش مدعومة")
    if src == "auto":
        src = tr_detect(text)
        if src == dst:
            dst = "en" if dst == "ar" else "ar"
    if src not in TR_LANGS:
        raise TranslateError(400, "لغة النص مش مدعومة")
    if src == dst:
        return {"text": text, "from": src, "to": dst}
    key = (text, src, dst)
    if key in _TR_CACHE:
        return {"text": _TR_CACHE[key], "from": src, "to": dst}
    now = time.time()
    if len(_TR_RATE) > 300:
        for k in list(_TR_RATE):
            if all(now - t >= 60 for t in _TR_RATE[k]):
                _TR_RATE.pop(k, None)
    hits = [t for t in _TR_RATE.get(uid, []) if now - t < 60]
    if len(hits) >= 20:
        raise TranslateError(429, "براحة شوية، استنى دقيقة وجرّب تاني")
    hits.append(now)
    _TR_RATE[uid] = hits
    out = tr_fetch(text, src, dst)
    if len(_TR_CACHE) > 500:
        _TR_CACHE.clear()
    _TR_CACHE[key] = out
    return {"text": out, "from": src, "to": dst}


class Handler(BaseHTTPRequestHandler):
    server_version = "BacApp/2.0"
    timeout = 90   # بيقفل اتصالات الـkeep-alive الواقفة (بيحمي الثريدات والرامات)
    protocol_version = "HTTP/1.1"
    disable_nagle_algorithm = True

    def log_message(self, *a):
        pass

    def _sec(self):
        """لو الطلب جاي من ورا بروكسي HTTPS نخلي الكوكي Secure."""
        return ((self.headers.get("X-Forwarded-Proto") or "").lower() == "https"
                or os.environ.get("FOX_SECURE_COOKIE") == "1")

    def send(self, code, body, ctype="application/json; charset=utf-8", headers=None, gz=None):
        hdrs = list(headers or [])
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            gz = None
        if "gzip" in (self.headers.get("Accept-Encoding") or "").lower():
            if gz is not None:
                body = gz
                hdrs += [("Content-Encoding", "gzip"), ("Vary", "Accept-Encoding")]
            elif len(body) >= 1400 and code == 200 and ctype.startswith(("application/json", "text/")):
                body = gzip.compress(body, 5)
                hdrs += [("Content-Encoding", "gzip"), ("Vary", "Accept-Encoding")]
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        has_cc = any(k.lower() == "cache-control" for k, _ in hdrs)
        for k, v in SEC_HEADERS:
            if has_cc and k.lower() == "cache-control":
                continue
            self.send_header(k, v)
        for k, v in hdrs:
            self.send_header(k, v)
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True

    def err(self, code, msg):
        return self.send(code, {"error": msg})

    def body(self):
        if not self._raw:
            return {}
        d = json.loads(self._raw)
        if not isinstance(d, dict):
            raise ValueError("بيانات غير صحيحة")
        return d

    def csrf_ok(self):
        if not (self.headers.get("Content-Type") or "").lower().startswith("application/json"):
            return False
        origin = self.headers.get("Origin")
        return not origin or urlparse(origin).netloc == self.headers.get("Host")

    def current_user(self, con):
        raw = self.headers.get("Cookie")
        if not raw:
            return None
        try:
            m = SimpleCookie(raw).get("sid")
        except Exception:
            return None
        if not m:
            return None
        th = hashlib.sha256(m.value.encode()).hexdigest()
        row = con.execute(
            "SELECT u.id,u.username,u.display_name,u.phone,u.email,u.bio,u.avatar_ver,s.token_hash FROM sessions s "
            "JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires>?",
            (th, int(time.time()))).fetchone()
        return row

    # ---- auth
    def auth(self, con, method, action):
        if action == "me" and method == "GET":
            u = self.current_user(con)
            return self.send(200, pub(u)) if u else self.err(401, "مش مسجّل دخول")
        if method != "POST":
            return self.err(405, "method")
        d = self.body()
        if action == "register":
            if not rate_ok(("reg", self.client_address[0]), 20, 3600):
                return self.err(429, "محاولات تسجيل كتير، جرب بعد شوية")
            un = str(d.get("username", "")).strip()
            pw = str(d.get("password", ""))
            dn = str(d.get("display_name") or "").strip() or un
            if not USER_RE.match(un):
                return self.err(400, "اسم المستخدم من 3 لـ 32 حرف (حروف وأرقام و _ . -)")
            if not 6 <= len(pw) <= 128:
                return self.err(400, "الباسورد لازم يكون 6 حروف على الأقل")
            if len(dn) > 40:
                return self.err(400, "الاسم الظاهر طويل")
            salt, h, it = hash_pw(pw)
            try:
                cur = con.execute("INSERT INTO users(username,display_name,salt,pw_hash,iters) VALUES(?,?,?,?,?)",
                                  (un, dn, salt, h, it))
            except sqlite3.IntegrityError:
                return self.err(409, "اسم المستخدم ده مستخدم قبل كده")
            tok = new_session(con, cur.lastrowid)
            con.commit()
            return self.send(200, {"id": cur.lastrowid, "username": un, "display_name": dn},
                             headers=[cookie(tok, secure=self._sec())])
        if action == "login":
            un = str(d.get("username", "")).strip()
            pw = str(d.get("password", ""))[:128]
            key = (self.client_address[0], un.lower())
            fl = FAILS.get(key)
            if fl and fl[1] > time.time():
                return self.err(429, f"محاولات كتير، جرب بعد {int(fl[1] - time.time()) + 1} ثانية")
            row = con.execute("SELECT * FROM users WHERE username=?", (un,)).fetchone()
            if row:
                ok = check_pw(pw, row["salt"], row["pw_hash"], row["iters"])
            else:
                check_pw(pw, *DUMMY)
                ok = False
            if not ok:
                if len(FAILS) > 1000:
                    FAILS.clear()
                fl = FAILS.setdefault(key, [0, 0])
                fl[0] += 1
                if fl[0] >= 5:
                    fl[0], fl[1] = 0, time.time() + 60
                return self.err(401, "اسم المستخدم أو الباسورد غلط")
            FAILS.pop(key, None)
            tok = new_session(con, row["id"])
            prune_settings(con, row["id"])
            con.commit()
            return self.send(200, pub(row), headers=[cookie(tok, secure=self._sec())])
        if action == "logout":
            u = self.current_user(con)
            if u:
                con.execute("DELETE FROM sessions WHERE token_hash=?", (u["token_hash"],))
                con.commit()
            return self.send(200, {"ok": True}, headers=[cookie("", 0, secure=self._sec())])
        return self.err(404, "not found")

    # ---- الراوتر
    def handle_any(self, method):
        path = urlparse(self.path).path
        if method == "POST" and path == "/api/music/upload2":
            try:
                return self.music_upload_raw()
            except OSError as e:
                return self.err(507 if getattr(e, "errno", 0) == errno.ENOSPC else 500, "المساحة اتملت" if getattr(e, "errno", 0) == errno.ENOSPC else "حصل خطأ في السيرفر")
            except sqlite3.DatabaseError as e:
                return self.err(507 if "full" in str(e).lower() else 500, "المساحة اتملت" if "full" in str(e).lower() else "حصل خطأ في السيرفر")
            except Exception:
                return self.err(500, "حصل خطأ في السيرفر")
        limit = MUSIC_MAX if path.startswith("/api/music/upload") else (3_000_000 if path == "/api/import" else (700_000 if path == "/api/account/avatar" else 100_000))
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if n < 0 or n > limit:
            self.close_connection = True
            return self.err(413, "الطلب كبير قوي")
        self._raw = self.rfile.read(n) if n else b""
        if method == "GET" and path in ("/", "/index.html"):
            a = _assets()["/"]
            hd = [("Cache-Control", "no-cache"), ("ETag", a["etag"])]
            if self.headers.get("If-None-Match") == a["etag"]:
                return self.send(304, b"", headers=hd)
            return self.send(200, a["raw"], a["ctype"], headers=hd, gz=a["gz"])
        if method == "GET" and path.startswith("/a/"):
            a = _assets().get(path)
            if not a:
                return self.err(404, "not found")
            hd = [("Cache-Control", "public, max-age=31536000, immutable"), ("ETag", a["etag"])]
            if self.headers.get("If-None-Match") == a["etag"]:
                return self.send(304, b"", headers=hd)
            return self.send(200, a["raw"], a["ctype"], headers=hd, gz=a["gz"])
        if method == "GET" and path == "/healthz":
            return self.send(200, b"ok", "text/plain; charset=utf-8", headers=[("Cache-Control", "no-store")])
        if path == "/favicon.ico":
            return self.send(204, b"")
        if method == "GET" and path in ("/quran.json", "/chapters.json"):
            st = _static(path.lstrip("/"))
            if st:
                hd = [("Cache-Control", "public, max-age=604800"), ("ETag", st[2])]
                if self.headers.get("If-None-Match") == st[2]:
                    return self.send(304, b"", headers=hd)
                return self.send(200, st[0], "application/json; charset=utf-8", headers=hd, gz=st[1])
            return self.err(404, "missing " + path)
        if method == "GET" and path == "/manifest.webmanifest":
            return self.send(200, MANIFEST.encode("utf-8"), "application/manifest+json; charset=utf-8")
        if method == "GET" and path == "/sw.js":
            a = _assets()["/sw.js"]
            return self.send(200, a["raw"], a["ctype"], headers=[("Cache-Control", "no-cache")], gz=a["gz"])
        if method == "GET" and path in ("/icon-192.png", "/icon-512.png"):
            return self.send(200, base64.b64decode(ICON192 if "192" in path else ICON512), "image/png",
                             headers=[("Cache-Control", "public, max-age=604800")])
        if method == "GET" and path in ("/demo-mistakes", "/demo-mistakes/"):
            return self.send(200, DEMO_MISTAKES.encode("utf-8"), "text/html; charset=utf-8")
        if method == "GET" and path in ("/tunify", "/tunify/"):
            return self.send(200, PRANK.encode("utf-8"), "text/html; charset=utf-8")
        if not path.startswith("/api/"):
            return self.err(404, "not found")
        if method != "GET" and not self.csrf_ok():
            return self.err(403, "طلب مرفوض")
        parts = [p for p in path[5:].split("/") if p]
        if not parts:
            return self.err(404, "not found")
        head = parts[0]
        con = db()
        try:
            if method == "POST" and path == "/api/uploadcode":
                _u0 = self.current_user(con)
                if not _u0:
                    return self.err(401, "مش مسجّل دخول")
                _code = secrets.token_hex(4).upper()
                _now = int(time.time())
                con.execute("DELETE FROM upload_codes WHERE user_id=? OR exp<?", (_u0["id"], _now))
                con.execute("INSERT INTO upload_codes(user_id,code,exp) VALUES(?,?,?)", (_u0["id"], _code, _now + 1800))
                con.commit()
                return self.send(200, {"code": _code, "exp": _now + 1800})
            if head == "auth":
                return self.auth(con, method, parts[1] if len(parts) > 1 else "")
            user = self.current_user(con)
            if not user:
                return self.err(401, "مش مسجّل دخول")
            uid = user["id"]
            if head == "settings":
                if method == "GET":
                    rows = con.execute("SELECT k,v FROM user_settings WHERE user_id=?", (uid,)).fetchall()
                    return self.send(200, {r["k"]: r["v"] for r in rows})
                if method == "POST":
                    d = self.body()
                    k, v = str(d.get("k", "")), str(d.get("v", ""))
                    if not KEY_RE.match(k) or len(v) > 20000:
                        return self.err(400, "إعداد غير صحيح")
                    con.execute("INSERT OR REPLACE INTO user_settings(user_id,k,v) VALUES(?,?,?)", (uid, k, v))
                    con.commit()
                    return self.send(200, {"ok": True})
                return self.err(405, "method")
            if head == "boot" and method == "GET":
                qs = parse_qs(urlparse(self.path).query)
                today = (qs.get("today") or [""])[0]
                cut = (datetime.date.today() - datetime.timedelta(days=EXP_DAYS)).isoformat()
                st = {r["k"]: r["v"] for r in con.execute("SELECT k,v FROM user_settings WHERE user_id=?", (uid,))}

                def _rows(sql, args):
                    return [{k: r[k] for k in r.keys() if k != "user_id"} for r in con.execute(sql, args)]

                out = {"me": pub(user), "profile": pub(user), "settings": st,
                       "lessons": _rows("SELECT * FROM lessons WHERE user_id=? ORDER BY " + ORDER["lessons"], (uid,)),
                       "expenses": _rows("SELECT * FROM expenses WHERE user_id=? AND at>=? ORDER BY " + ORDER["expenses"],
                                         (uid, cut))}
                if DATE_RE.match(today):
                    out["tasks"] = _rows("SELECT * FROM tasks WHERE user_id=? AND (at=? OR at='') ORDER BY " + ORDER["tasks"],
                                         (uid, today))
                return self.send(200, out)
            if head == "discover" and method == "GET":
                q = (parse_qs(urlparse(self.path).query).get("q") or [""])[0].strip()[:80]
                if len(q) < 2:
                    return self.send(200, {"items": []})
                if not rate_ok(("disc", uid), 40, 60):
                    return self.err(429, "براحة شوية، استنى دقيقة وجرّب تاني")
                try:
                    d = fetch_json("https://api.deezer.com/search?limit=25&q=" + quote(q))
                except Exception:
                    return self.err(502, "مش قادر أوصل لمكتبة الأغاني")
                items = []
                for it in (d.get("data") or [])[:25]:
                    al = it.get("album") or {}
                    ar = it.get("artist") or {}
                    items.append({"id": it.get("id"), "title": it.get("title") or "",
                                  "artist": ar.get("name") or "", "album": al.get("title") or "",
                                  "cover": al.get("cover_medium") or "", "preview": it.get("preview") or "",
                                  "dur": it.get("duration") or 0})
                return self.send(200, {"items": items})
            if head == "lyrics" and method == "GET":
                qs2 = parse_qs(urlparse(self.path).query)
                tt = (qs2.get("t") or [""])[0].strip()[:120]
                aa = (qs2.get("a") or [""])[0].strip()[:120]
                if not tt:
                    return self.send(200, {"lyrics": ""})
                if not rate_ok(("lyr", uid), 40, 60):
                    return self.send(200, {"lyrics": ""})
                try:
                    d = fetch_json("https://lrclib.net/api/search?track_name=%s&artist_name=%s" % (quote(tt), quote(aa)))
                except Exception:
                    return self.send(200, {"lyrics": ""})
                txt = ""
                if isinstance(d, list):
                    for c in d:
                        if isinstance(c, dict) and c.get("plainLyrics"):
                            txt = c["plainLyrics"]
                            break
                return self.send(200, {"lyrics": txt[:8000]})
            if head == "backup" and method == "GET":
                return self.backup(con, uid)
            if head == "export" and method == "GET":
                return self.send(200, export_data(con, uid))
            if head == "import" and method == "POST":
                res = import_data(con, uid, self.body())
                con.commit()
                return self.send(200, res)
            if head == "translate" and method == "POST":
                d = self.body()
                try:
                    res = tr_translate(uid, d.get("text"), str(d.get("from") or "auto"), str(d.get("to") or ""))
                except TranslateError as e:
                    return self.err(e.code, str(e))
                return self.send(200, res)
            if head == "avatar" and method == "GET":
                row = con.execute("SELECT mime,data FROM user_avatars WHERE user_id=?", (uid,)).fetchone()
                if not row:
                    return self.err(404, "مفيش صورة")
                return self.send(200, bytes(row["data"]), row["mime"],
                                 headers=[("Cache-Control", "private, max-age=31536000, immutable")])
            if head == "account" and len(parts) > 1 and parts[1] == "profile" and method == "GET":
                return self.send(200, pub(con.execute(
                    "SELECT id,username,display_name,phone,email,bio,avatar_ver FROM users WHERE id=?", (uid,)).fetchone()))
            if head == "account" and method == "POST" and len(parts) > 1:
                d = self.body()
                if parts[1] == "avatar":
                    if d.get("remove"):
                        con.execute("DELETE FROM user_avatars WHERE user_id=?", (uid,))
                        con.execute("UPDATE users SET avatar_ver=-(abs(avatar_ver)+1) WHERE id=?", (uid,))
                    else:
                        raw = str(d.get("data") or "")
                        if raw.startswith("data:"):
                            raw = raw.split(",", 1)[1] if "," in raw else ""
                        try:
                            img = base64.b64decode(raw, validate=True)
                        except Exception:
                            return self.err(400, "الصورة مش سليمة")
                        if not 100 <= len(img) <= 450_000:
                            return self.err(400, "حجم الصورة غير مناسب")
                        if img[:3] == b"\xff\xd8\xff":
                            mime = "image/jpeg"
                        elif img[:8] == b"\x89PNG\r\n\x1a\n":
                            mime = "image/png"
                        elif img[:4] == b"RIFF" and img[8:12] == b"WEBP":
                            mime = "image/webp"
                        else:
                            return self.err(400, "الصورة لازم تكون JPG أو PNG أو WebP")
                        con.execute("INSERT OR REPLACE INTO user_avatars(user_id,mime,data) VALUES(?,?,?)", (uid, mime, img))
                        con.execute("UPDATE users SET avatar_ver=abs(avatar_ver)+1 WHERE id=?", (uid,))
                    con.commit()
                    return self.send(200, pub(con.execute(
                        "SELECT id,username,display_name,phone,email,bio,avatar_ver FROM users WHERE id=?", (uid,)).fetchone()))
                if parts[1] == "profile":
                    cur = con.execute("SELECT display_name,phone,email,bio FROM users WHERE id=?", (uid,)).fetchone()
                    dn = str(d.get("display_name", cur["display_name"])).strip()
                    if not 1 <= len(dn) <= 40:
                        return self.err(400, "الاسم لازم يكون من 1 لـ 40 حرف")
                    phone = cur["phone"]
                    if "phone" in d:
                        phone = str(d.get("phone") or "").translate(
                            str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
                        phone = re.sub(r"[\s\-().]", "", phone)
                        if phone and not re.fullmatch(r"\+?\d{6,15}", phone):
                            return self.err(400, "رقم التليفون غير صحيح")
                    email = cur["email"]
                    if "email" in d:
                        email = str(d.get("email") or "").strip()
                        if email and (len(email) > 120 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)):
                            return self.err(400, "الإيميل غير صحيح")
                    bio = cur["bio"]
                    if "bio" in d:
                        bio = str(d.get("bio") or "").strip()[:160]
                    con.execute("UPDATE users SET display_name=?,phone=?,email=?,bio=? WHERE id=?", (dn, phone, email, bio, uid))
                    con.commit()
                    return self.send(200, pub(con.execute(
                        "SELECT id,username,display_name,phone,email,bio,avatar_ver FROM users WHERE id=?", (uid,)).fetchone()))
                if parts[1] == "delete":
                    pw = str(d.get("password", ""))[:128]
                    row = con.execute("SELECT salt,pw_hash,iters FROM users WHERE id=?", (uid,)).fetchone()
                    if not row or not check_pw(pw, row["salt"], row["pw_hash"], row["iters"]):
                        return self.err(403, "الباسورد غلط")
                    files = [r[0] for r in con.execute("SELECT fname FROM music WHERE user_id=?", (uid,))]
                    for tb in list(COLS) + ["notes", "user_settings", "music", "playlists", "sessions", "user_avatars"]:
                        con.execute(f"DELETE FROM {tb} WHERE user_id=?", (uid,))
                    con.execute("DELETE FROM users WHERE id=?", (uid,))
                    con.commit()
                    for fn in files:
                        fp = music_path(fn)
                        for p in ((fp, fp + ".cover") if fp else ()):
                            try:
                                os.remove(p)
                            except OSError:
                                pass
                    return self.send(200, {"ok": True}, headers=[cookie("", 0, secure=self._sec())])
                if parts[1] == "password":
                    old, new = str(d.get("old", ""))[:128], str(d.get("new", ""))
                    row = con.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
                    if not check_pw(old, row["salt"], row["pw_hash"], row["iters"]):
                        return self.err(403, "الباسورد القديم غلط")
                    if not 6 <= len(new) <= 128:
                        return self.err(400, "الباسورد الجديد لازم يكون 6 حروف على الأقل")
                    salt, h, it = hash_pw(new)
                    con.execute("UPDATE users SET salt=?,pw_hash=?,iters=? WHERE id=?", (salt, h, it, uid))
                    con.execute("DELETE FROM sessions WHERE user_id=? AND token_hash<>?", (uid, user["token_hash"]))
                    con.commit()
                    return self.send(200, {"ok": True})
                return self.err(404, "not found")
            if head == "notes":
                return self.notes(con, uid, method, parts[1] if len(parts) > 1 else None)
            if head == "mistakes":
                return self.mistakes(con, uid, method, parts[1:])
            if head == "music":
                return self.music(con, uid, method, parts[1:])
            if head not in COLS:
                return self.err(404, "not found")
            return self.crud(con, uid, method, head, parts[1] if len(parts) > 1 else None)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as e:
            return self.err(400, str(e) if isinstance(e, ValueError) else "بيانات غير صحيحة")
        except sqlite3.OperationalError as e:
            m = str(e).lower()
            if "full" in m or "disk" in m or "readonly" in m:
                return self.err(507, "المساحة اتملت — امسح حاجات أو أغاني الأول")
            if "locked" in m or "busy" in m:
                return self.err(503, "السيرفر مشغول، جرّب تاني")
            return self.err(500, "حصل خطأ في السيرفر")
        except OSError as e:
            if getattr(e, "errno", 0) == errno.ENOSPC:
                return self.err(507, "المساحة اتملت — امسح حاجات أو أغاني الأول")
            return self.err(500, "حصل خطأ في السيرفر")
        except Exception:
            return self.err(500, "حصل خطأ في السيرفر")
        finally:
            con.close()

    def backup(self, con, uid):
        """نسخة احتياطية (SQLite) فيها بيانات صاحب الحساب ده بس — مش كل بيانات السيرفر."""
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        try:
            dst = sqlite3.connect(path)
            try:
                for (tsql,) in con.execute(
                        "SELECT sql FROM sqlite_master WHERE type='table' AND sql IS NOT NULL "
                        "AND name NOT LIKE 'sqlite_%'"):
                    dst.execute(tsql)
                for t in list(COLS) + ["notes", "music", "playlists", "playlist_songs",
                                       "user_settings", "user_avatars"]:
                    cols = [r[1] for r in con.execute("PRAGMA table_info(%s)" % t)]
                    if not cols:
                        continue
                    rows = con.execute(
                        "SELECT %s FROM %s WHERE user_id=?" % (",".join(cols), t), (uid,)).fetchall()
                    if rows:
                        dst.executemany(
                            "INSERT INTO %s(%s) VALUES(%s)" % (t, ",".join(cols), ",".join("?" * len(cols))),
                            [tuple(r) for r in rows])
                ucols = [r[1] for r in con.execute("PRAGMA table_info(users)")]
                urow = con.execute(
                    "SELECT %s FROM users WHERE id=?" % ",".join(ucols), (uid,)).fetchone()
                if urow:
                    dst.execute(
                        "INSERT INTO users(%s) VALUES(%s)" % (",".join(ucols), ",".join("?" * len(ucols))),
                        tuple(urow))
                dst.commit()
            finally:
                dst.close()
            with open(path, "rb") as f:
                data = f.read()
        finally:
            try:
                os.remove(path)
            except OSError:
                pass
        name = "fox-backup-%s.db" % datetime.date.today().isoformat()
        return self.send(200, data, "application/x-sqlite3",
                         headers=[("Content-Disposition", 'attachment; filename="%s"' % name)])

    MK_DAYS = (1, 3, 7, 14, 30)

    def mistakes(self, con, uid, method, rest):
        act = rest[0] if rest else ""
        today = datetime.date.today()
        tiso = today.isoformat()

        def plus(days):
            return (today + datetime.timedelta(days=days)).isoformat()

        if method == "GET":
            rows = con.execute(
                "SELECT id,qid,subject,q,a,b,c,d,correct,box,wrong,right,due,created "
                "FROM mistakes WHERE user_id=? ORDER BY due ASC, id DESC", (uid,)).fetchall()
            out = []
            for r in rows:
                d = {k: r[k] for k in r.keys()}
                d["due_today"] = 1 if (not r["due"] or r["due"] <= tiso) else 0
                out.append(d)
            return self.send(200, out)
        if method == "POST" and act == "add":
            d = self.body()
            q = str(d.get("q") or "").strip()[:300]
            if not q:
                return self.err(400, "سؤال غير صحيح")
            try:
                qid = max(-10 ** 9, min(10 ** 9, int(d.get("qid") or 0)))
            except (TypeError, ValueError):
                qid = 0
            try:
                corr = max(0, min(3, int(d.get("correct") or 0)))
            except (TypeError, ValueError):
                corr = 0
            subj = str(d.get("subject") or "").strip()[:60]
            va, vb, vc, vd = [str(d.get(k) or "")[:150] for k in ("a", "b", "c", "d")]
            row = con.execute("SELECT id FROM mistakes WHERE user_id=? AND qid=?",
                              (uid, qid)).fetchone() if qid else None
            if row:
                con.execute("UPDATE mistakes SET wrong=wrong+1, box=0, due=? WHERE id=? AND user_id=?",
                            (plus(1), row["id"], uid))
                mid = row["id"]
            else:
                cur = con.execute(
                    "INSERT INTO mistakes(user_id,qid,subject,q,a,b,c,d,correct,box,wrong,right,due) "
                    "VALUES(?,?,?,?,?,?,?,?,?,0,1,0,?)",
                    (uid, qid, subj, q, va, vb, vc, vd, corr, plus(1)))
                mid = cur.lastrowid
            con.commit()
            total = con.execute("SELECT COUNT(*) FROM mistakes WHERE user_id=?", (uid,)).fetchone()[0]
            return self.send(200, {"id": mid, "total": total})
        if method == "POST" and act == "answer":
            d = self.body()
            try:
                mid = int(d.get("id") or 0)
            except (TypeError, ValueError):
                return self.err(400, "سؤال غير صحيح")
            row = con.execute("SELECT box FROM mistakes WHERE id=? AND user_id=?", (mid, uid)).fetchone()
            if not row:
                return self.err(404, "مش موجود")
            box = int(row["box"])
            if d.get("ok"):
                box = min(box + 1, len(self.MK_DAYS) - 1)
                con.execute("UPDATE mistakes SET box=?, right=right+1, due=? WHERE id=? AND user_id=?",
                            (box, plus(self.MK_DAYS[box]), mid, uid))
            else:
                box = 0
                con.execute("UPDATE mistakes SET box=0, wrong=wrong+1, due=? WHERE id=? AND user_id=?",
                            (plus(1), mid, uid))
            con.commit()
            return self.send(200, {"ok": True, "box": box, "due": plus(self.MK_DAYS[box])})
        if method == "DELETE":
            try:
                mid = int(rest[0]) if rest else 0
            except (TypeError, ValueError):
                mid = 0
            if mid:
                con.execute("DELETE FROM mistakes WHERE id=? AND user_id=?", (mid, uid))
                con.commit()
            return self.send(200, {"ok": True})
        return self.err(405, "method")

    def crud(self, con, uid, method, t, rid):
        if method == "GET":
            if t == "scores":
                rows = con.execute(
                    "SELECT s.id,u.display_name AS player,s.score,s.correct,s.total,s.at,(s.user_id=?) AS mine "
                    "FROM scores s JOIN users u ON u.id=s.user_id ORDER BY s.score DESC, s.id DESC LIMIT 10",
                    (uid,)).fetchall()
                return self.send(200, [dict(r) for r in rows])
            if t == "quiz_q":
                rows = con.execute("SELECT * FROM quiz_q WHERE user_id IS NULL UNION ALL "
                                   "SELECT * FROM quiz_q WHERE user_id=? ORDER BY id DESC", (uid,)).fetchall()
                mine = json.dumps([{**{k: r[k] for k in r.keys() if k != "user_id"}, "own": r["user_id"] == uid}
                                   for r in rows], ensure_ascii=False, separators=(",", ":")).encode("utf-8")[1:-1]
                return self.send(200, b"[" + _cq_json() + (b"," + mine if mine else b"") + b"]")
            qs = parse_qs(urlparse(self.path).query)
            sql, args = f"SELECT * FROM {t} WHERE user_id=?", [uid]
            dd = (qs.get("days") or [""])[0]
            if t == "expenses" and dd.isdigit():
                sql += " AND at>=?"
                args.append((datetime.date.today() - datetime.timedelta(days=min(3650, int(dd)))).isoformat())
            at = (qs.get("at") or [""])[0]
            if t == "tasks" and DATE_RE.match(at):
                sql += " AND (at=? OR at='')"
                args.append(at)
            sql += f" ORDER BY {ORDER[t]}"
            lim, off = (qs.get("limit") or [""])[0], (qs.get("offset") or ["0"])[0]
            if lim.isdigit() and int(lim) > 0:
                sql += " LIMIT %d OFFSET %d" % (min(int(lim), 1000), int(off) if off.isdigit() else 0)
            rows = con.execute(sql, args).fetchall()
            return self.send(200, [{k: r[k] for k in r.keys() if k != "user_id"} for r in rows])
        if method == "POST":
            d = clean(t, self.body())
            cols = ",".join(d)
            cur = con.execute(f"INSERT INTO {t}(user_id,{cols}) VALUES(?,{','.join('?' * len(d))})",
                              [uid] + list(d.values()))
            con.commit()
            return self.send(200, {"id": cur.lastrowid})
        if method in ("PUT", "DELETE") and rid and rid.isdigit():
            if method == "PUT":
                if t == "scores":
                    return self.err(405, "method")
                d = clean(t, self.body(), partial=True)
                sets = ",".join(f"{c}=?" for c in d)
                cur = con.execute(f"UPDATE {t} SET {sets} WHERE id=? AND user_id=?", list(d.values()) + [int(rid), uid])
            else:
                cur = con.execute(f"DELETE FROM {t} WHERE id=? AND user_id=?", (int(rid), uid))
            con.commit()
            if cur.rowcount == 0:
                return self.err(404, "مش موجود")
            return self.send(200, {"ok": True})
        return self.err(405, "method")


    # ---- 6) ملاحظاتي
    def notes(self, con, uid, method, rid):
        if method == "GET":
            _qs = parse_qs(urlparse(self.path).query)
            q = (_qs.get("q") or [""])[0].strip()[:100]
            _les = (_qs.get("lesson") or [""])[0]
            if _les.isdigit():
                rows = con.execute(
                    "SELECT id,text,created FROM notes WHERE user_id=? AND lesson=? ORDER BY id DESC LIMIT 300",
                    (uid, int(_les))).fetchall()
                return self.send(200, [{"id": r["id"], "text": r["text"], "created": r["created"]} for r in rows])
            if q:
                rows = con.execute(
                    "SELECT id,text,created FROM notes WHERE user_id=? AND instr(lower(text),lower(?))>0 "
                    "ORDER BY id DESC LIMIT 500", (uid, q)).fetchall()
            else:
                rows = con.execute(
                    "SELECT id,text,created FROM notes WHERE user_id=? ORDER BY id DESC LIMIT 500",
                    (uid,)).fetchall()
            return self.send(200, [{"id": r["id"], "text": r["text"], "created": r["created"]} for r in rows])
        if method == "POST":
            _b = self.body()
            t = str(_b.get("text") or "").strip()
            if not t:
                return self.err(400, "اكتب الملاحظة الأول")
            if len(t) > 2000:
                return self.err(400, "الملاحظة طويلة قوي (الحد 2000 حرف)")
            t = str(_b.get("text") or "").strip()
            try:
                _lid = max(0, int(_b.get("lesson") or 0))
            except (TypeError, ValueError):
                _lid = 0
            cur = con.execute("INSERT INTO notes(user_id,text,lesson) VALUES(?,?,?)", (uid, t, _lid))
            con.commit()
            return self.send(200, {"id": cur.lastrowid})
        if method == "PUT" and rid and rid.isdigit():
            t = str(self.body().get("text") or "").strip()
            if not t:
                return self.err(400, "اكتب الملاحظة الأول")
            if len(t) > 2000:
                return self.err(400, "الملاحظة طويلة قوي (الحد 2000 حرف)")
            cur = con.execute("UPDATE notes SET text=? WHERE id=? AND user_id=?", (t, int(rid), uid))
            con.commit()
            if cur.rowcount == 0:
                return self.err(404, "مش موجود")
            return self.send(200, {"ok": True})
        if method == "DELETE" and rid and rid.isdigit():
            cur = con.execute("DELETE FROM notes WHERE id=? AND user_id=?", (int(rid), uid))
            con.commit()
            if cur.rowcount == 0:
                return self.err(404, "مش موجود")
            return self.send(200, {"ok": True})
        return self.err(405, "method")
    # ---- 8) موسيقى
    def music(self, con, uid, method, parts):
        a = parts[0] if parts else ""
        if a == "":
            if method != "GET":
                return self.err(405, "method")
            songs = con.execute("SELECT id,title,artist,size,created FROM music WHERE user_id=? ORDER BY id DESC",
                                (uid,)).fetchall()
            pls = con.execute("SELECT p.id,p.name,COUNT(s.id) AS n FROM playlists p "
                              "LEFT JOIN playlist_songs s ON s.pl_id=p.id WHERE p.user_id=? "
                              "GROUP BY p.id ORDER BY p.id", (uid,)).fetchall()
            used = sum(int(r["size"] or 0) for r in songs)
            return self.send(200, {"songs": [dict(r) for r in songs], "playlists": [dict(r) for r in pls],
                                   "quota": {"used": used, "limit": MUSIC_USER_QUOTA}})
        if a == "upload" and method == "POST":
            return self.music_upload(con, uid)
        if a == "file" and method == "GET" and len(parts) == 2 and parts[1].isdigit():
            return self.music_file(con, uid, int(parts[1]))
        if a == "cover" and method == "GET" and len(parts) == 2 and parts[1].isdigit():
            row = con.execute("SELECT fname FROM music WHERE id=? AND user_id=?", (int(parts[1]), uid)).fetchone()
            if row:
                try: b = _cover(music_path(row["fname"]))
                except OSError: b = b''
                if _image(b): return self.send(200, b, _image(b))
                return self.send(204, b'', 'text/plain')
            return self.err(404, "not found")
        if a == "pl":
            return self.music_pl(con, uid, method, parts)
        if method == "DELETE" and a.isdigit():
            row = con.execute("SELECT fname FROM music WHERE id=? AND user_id=?", (int(a), uid)).fetchone()
            if not row:
                return self.err(404, "مش موجود")
            con.execute("DELETE FROM music WHERE id=? AND user_id=?", (int(a), uid))
            con.execute("DELETE FROM playlist_songs WHERE user_id=? AND song_id=?", (uid, int(a)))
            con.commit()
            fp = music_path(row["fname"])
            if fp:
                try:
                    os.remove(fp)
                except OSError:
                    pass
                try: os.remove(fp + '.cover')
                except OSError: pass
            return self.send(200, {"ok": True})
        return self.err(404, "not found")

    def music_upload(self, con, uid):
        d = self.body()
        name = str(d.get("filename") or "").strip()[:200]
        ext = os.path.splitext(name)[1].lower()
        if ext not in MUSIC_EXT:
            return self.err(400, "الملف لازم يكون صوت (mp3 / m4a / ogg / wav)")
        data = d.get("data")
        if not isinstance(data, str) or not data:
            return self.err(400, "مفيش ملف")
        if data.startswith("data:"):
            data = data.split(",", 1)[-1]
        if len(data) > MUSIC_MAX:
            return self.err(413, "الأغنية كبيرة قوي")
        try:
            raw = base64.b64decode(data)
        except Exception:
            return self.err(400, "الملف مش صحيح")
        del data
        if not raw:
            return self.err(400, "الملف فاضي")
        if len(raw) > MUSIC_LIMIT:
            return self.err(413, "الأغنية كبيرة قوي (الحد 22 م.ب)")
        title, artist = music_meta(name, d.get("artist"), d.get("title"))
        try:
            music_check_quota(con, uid, len(raw))
        except QuotaError as e:
            return self.err(507, str(e))
        try:
            os.makedirs(MUSIC_DIR, exist_ok=True)
        except OSError:
            return self.err(500, "مش قادر يعمل فولدر music")
        if not _UPLOAD_SEM.acquire(timeout=120):
            return self.err(503, "السيرفر مشغول برفع تاني، جرّب كمان شوية")
        tmp = os.path.join(MUSIC_DIR, secrets.token_hex(8) + ".part")
        try:
            with open(tmp, "wb") as f:
                f.write(raw)
            fname, size = music_store_file(tmp, ext)
        except OSError as e:
            _rm(tmp)
            if e.errno == errno.ENOSPC:
                return self.err(507, "المساحة اتملت — امسح أغاني الأول")
            raise
        finally:
            _UPLOAD_SEM.release()
        try:
            cur = con.execute("INSERT INTO music(user_id,title,artist,fname,size) VALUES(?,?,?,?,?)",
                              (uid, title, artist, fname, size))
            con.commit()
        except sqlite3.DatabaseError:
            _rm(music_path(fname))
            raise
        return self.send(200, {"id": cur.lastrowid, "title": title, "artist": artist, "size": size})

    def music_upload_raw(self):
        """رفع أغنية كملف خام (من غير base64 ولا JSON): أسرع وبياكل رامات أقل بكتير."""
        self.close_connection = True
        h = self.headers
        origin = h.get("Origin")
        if h.get("X-Fox") != "1" or (origin and urlparse(origin).netloc != h.get("Host")):
            return self.err(403, "طلب مرفوض")
        try:
            n = int(h.get("Content-Length") or 0)
        except ValueError:
            n = 0
        if n <= 0:
            return self.err(400, "مفيش ملف")
        if n > MUSIC_LIMIT:
            return self.err(413, "الأغنية كبيرة قوي (الحد 22 م.ب)")
        name = unquote(h.get("X-Filename") or "").strip()[:200]
        ext = os.path.splitext(name)[1].lower()
        if ext not in MUSIC_EXT:
            return self.err(400, "الملف لازم يكون صوت (mp3 / m4a / ogg / wav)")
        con = db()
        try:
            user = self.current_user(con)
            if not user:
                _uc = (h.get("X-Code") or "").strip().upper()
                if _uc:
                    if not rate_ok(("uc", self.client_address[0]), 30, 600):
                        return self.err(429, "محاولات كتير، جرب بعد شوية")
                    _r = con.execute("SELECT user_id,exp FROM upload_codes WHERE code=?", (_uc,)).fetchone()
                    if _r and _r["exp"] >= int(time.time()):
                        user = con.execute("SELECT id FROM users WHERE id=?", (_r["user_id"],)).fetchone()
            if not user:
                return self.err(401, "مش مسجّل دخول")
            uid = user["id"]
            try:
                music_check_quota(con, uid, n)
            except QuotaError as e:
                return self.err(507, str(e))
            try:
                os.makedirs(MUSIC_DIR, exist_ok=True)
            except OSError:
                return self.err(500, "مش قادر يعمل فولدر music")
            if not _UPLOAD_SEM.acquire(timeout=120):
                return self.err(503, "السيرفر مشغول برفع تاني، جرّب كمان شوية")
            tmp = os.path.join(MUSIC_DIR, secrets.token_hex(8) + ".part")
            try:
                left = n
                with open(tmp, "wb") as f:
                    while left > 0:
                        buf = self.rfile.read(min(65536, left))
                        if not buf:
                            break
                        f.write(buf)
                        left -= len(buf)
                if left > 0:
                    _rm(tmp)
                    return self.err(400, "الرفع اتقطع")
                fname, size = music_store_file(tmp, ext)
            except OSError as e:
                _rm(tmp)
                if e.errno == errno.ENOSPC:
                    return self.err(507, "المساحة اتملت — امسح أغاني الأول")
                raise
            finally:
                _UPLOAD_SEM.release()
            title, artist = music_meta(name, unquote(h.get("X-Artist") or ""), unquote(h.get("X-Title") or ""))
            try:
                cur = con.execute("INSERT INTO music(user_id,title,artist,fname,size) VALUES(?,?,?,?,?)",
                                  (uid, title, artist, fname, size))
                con.commit()
            except sqlite3.DatabaseError:
                _rm(music_path(fname))
                raise
            return self.send(200, {"id": cur.lastrowid, "title": title, "artist": artist, "size": size})
        finally:
            con.close()

    def music_file(self, con, uid, sid):
        row = con.execute("SELECT fname FROM music WHERE id=? AND user_id=?", (sid, uid)).fetchone()
        if not row:
            return self.err(404, "مش موجود")
        fp = music_path(row["fname"])
        if not fp or not os.path.isfile(fp):
            return self.err(404, "الملف مش موجود")
        size = os.path.getsize(fp)
        ctype = MUSIC_EXT.get(os.path.splitext(row["fname"])[1].lower(), "application/octet-stream")
        start, end, code = 0, max(0, size - 1), 200
        m = re.match(r"^bytes=(\d*)-(\d*)$", (self.headers.get("Range") or "").strip())
        if m and size:
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            elif m.group(2):
                start = max(0, size - int(m.group(2)))
                end = size - 1
            if start >= size:
                return self.send(416, b"", ctype, headers=[("Content-Range", "bytes */" + str(size))])
            end = min(end, size - 1)
            if end < start:
                end = start
            code = 206
        length = max(0, end - start + 1) if size else 0
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(length))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "private, max-age=604800")
        for k, v in SEC_HEADERS:
            if k.lower() not in ("cache-control", "content-security-policy"):
                self.send_header(k, v)
        if code == 206:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        self.end_headers()
        left = length
        try:
            with open(fp, "rb") as f:
                f.seek(start)
                while left > 0:
                    buf = f.read(min(65536, left))
                    if not buf:
                        break
                    self.wfile.write(buf)
                    left -= len(buf)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, TimeoutError, OSError):
            self.close_connection = True
            return
        if left > 0:
            self.close_connection = True

    def music_pl(self, con, uid, method, parts):
        if len(parts) == 1:
            if method != "POST":
                return self.err(405, "method")
            nm = str(self.body().get("name") or "").strip()[:40]
            if not nm:
                return self.err(400, "اكتب اسم الليستة")
            if con.execute("SELECT 1 FROM playlists WHERE user_id=? AND name=?", (uid, nm)).fetchone():
                return self.err(409, "عندك ليستة بالاسم ده")
            cur = con.execute("INSERT INTO playlists(user_id,name) VALUES(?,?)", (uid, nm))
            con.commit()
            return self.send(200, {"id": cur.lastrowid, "name": nm, "n": 0})
        if len(parts) < 2 or not parts[1].isdigit():
            return self.err(404, "not found")
        pid = int(parts[1])
        if not con.execute("SELECT 1 FROM playlists WHERE id=? AND user_id=?", (pid, uid)).fetchone():
            return self.err(404, "مش موجود")
        if len(parts) == 2:
            if method == "GET":
                rows = con.execute("SELECT m.id,m.title,m.artist,m.size FROM playlist_songs s "
                                   "JOIN music m ON m.id=s.song_id WHERE s.pl_id=? AND s.user_id=? "
                                   "ORDER BY s.pos, s.id", (pid, uid)).fetchall()
                return self.send(200, {"songs": [dict(r) for r in rows]})
            if method == "DELETE":
                con.execute("DELETE FROM playlist_songs WHERE pl_id=? AND user_id=?", (pid, uid))
                con.execute("DELETE FROM playlists WHERE id=? AND user_id=?", (pid, uid))
                con.commit()
                return self.send(200, {"ok": True})
            return self.err(405, "method")
        if len(parts) == 3 and parts[2] == "add" and method == "POST":
            sid = int(self.body().get("song") or 0)
            if not con.execute("SELECT 1 FROM music WHERE id=? AND user_id=?", (sid, uid)).fetchone():
                return self.err(404, "الأغنية مش موجودة")
            pos = con.execute("SELECT COALESCE(MAX(pos),0)+1 FROM playlist_songs WHERE pl_id=?", (pid,)).fetchone()[0]
            try:
                con.execute("INSERT INTO playlist_songs(user_id,pl_id,song_id,pos) VALUES(?,?,?,?)",
                            (uid, pid, sid, pos))
            except sqlite3.IntegrityError:
                return self.err(409, "الأغنية موجودة في الليستة")
            con.commit()
            return self.send(200, {"ok": True})
        if len(parts) == 4 and parts[2] == "song" and parts[3].isdigit() and method == "DELETE":
            con.execute("DELETE FROM playlist_songs WHERE pl_id=? AND song_id=? AND user_id=?",
                        (pid, int(parts[3]), uid))
            con.commit()
            return self.send(200, {"ok": True})
        return self.err(404, "not found")

    def do_GET(self): self.handle_any("GET")
    def do_POST(self): self.handle_any("POST")
    def do_PUT(self): self.handle_any("PUT")
    def do_DELETE(self): self.handle_any("DELETE")


HTML = r'''<!doctype html>
<html lang="ar" dir="rtl" data-theme="dark"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#100c0a">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Føx &amp; Ğokɛr">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="format-detection" content="telephone=no">
<link rel="apple-touch-icon" href="/icon-192.png">
<title>Føx &amp; Ğokɛr</title>
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/png" href="/icon-192.png">
<script>try{var d=document.documentElement,L=localStorage;d.dataset.theme=L.getItem('theme')||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');var n=navigator,w=matchMedia('(pointer:coarse)').matches||(n.connection&&n.connection.saveData)||(n.deviceMemory&&n.deviceMemory<=4)||(n.hardwareConcurrency&&n.hardwareConcurrency<=4);window.__weak=!!w;var f=L.getItem('fx')||'';if(f==='lite'||(f!=='full'&&w))d.classList.add('lite')}catch(e){}</script>
<style>
:root{--bg:#0a1214;--bg2:#0e1a19;--card:#13211f;--card2:#1c302d;--pri:#12c3a5;--pri2:#ffb347;--ok:#34d27b;--bad:#ff6b6b;--warn:#ffb347;--tx:#effaf7;--mut:#8fa6a1;--line:rgba(255,255,255,.08);--inp:#0a1514;--nav:#0c1716;--glow1:#0e5b50;--glow2:rgba(138,82,15,.27);--sh:rgba(0,0,0,.35);--spring:cubic-bezier(.34,1.56,.64,1);--ease:cubic-bezier(.22,1,.36,1)}
[data-theme=light]{--bg:#eef5f3;--bg2:#f8fbfa;--card:#ffffff;--card2:#e4efec;--pri:#0ea98f;--pri2:#e8890c;--ok:#1fa85c;--bad:#e5484d;--warn:#d9820a;--tx:#10201e;--mut:#5b736e;--line:rgba(0,0,0,.09);--inp:#f1f7f6;--nav:#ffffff;--glow1:#bfeee5;--glow2:rgba(255,214,160,.55);--sh:rgba(16,60,52,.12)}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
[hidden]{display:none!important}
html{font-size:var(--fs,16px)}
html,body{overflow-x:clip}
body{margin:0;color:var(--tx);font-family:var(--font,system-ui,"Segoe UI",Tahoma,Arial,sans-serif);min-height:100vh;padding-bottom:6rem;-webkit-font-smoothing:antialiased;
background:var(--bg);background-attachment:fixed;position:relative}
body::before{content:"";position:fixed;inset:-18vmax;z-index:-2;pointer-events:none;background:radial-gradient(38vmax 38vmax at 76% 8%,var(--glow1) 0,transparent 62%),radial-gradient(34vmax 34vmax at 14% 86%,var(--glow2) 0,transparent 62%),radial-gradient(24vmax 24vmax at 52% 58%,rgba(18,195,165,.09) 0,transparent 66%);filter:blur(6px);animation:aurora 26s ease-in-out infinite alternate}
body::after{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:linear-gradient(180deg,rgba(0,0,0,.20),transparent 26%,transparent 74%,rgba(0,0,0,.24))}
@keyframes aurora{0%{transform:translate3d(0,0,0) scale(1)}50%{transform:translate3d(-3.5%,2.5%,0) scale(1.07)}100%{transform:translate3d(3.5%,-2.5%,0) scale(1.04)}}
header{display:flex;align-items:center;gap:.6rem;padding:1.2rem 1rem .5rem;max-width:45rem;margin:auto;animation:rise .6s var(--ease) both}
header .logo{font-size:1.35rem;display:grid;place-items:center;width:2.9rem;height:2.9rem;border-radius:1rem;background:linear-gradient(150deg,var(--card2),var(--card));border:1px solid var(--line);box-shadow:0 8px 22px rgba(0,0,0,.28),inset 0 1px 0 rgba(255,255,255,.07);animation:bob 5s ease-in-out infinite}
h1{margin:0;font-size:1.35rem;background:linear-gradient(90deg,var(--pri2),var(--pri));-webkit-background-clip:text;background-clip:text;color:transparent}
h1 .amp{font-weight:400;opacity:.75;padding:0 .12em}
.tag{display:inline-flex;align-items:center;gap:.35rem;margin-top:.4rem;padding:.3rem .7rem;border-radius:999px;font-size:.74rem;font-weight:700;letter-spacing:.2px;color:var(--tx);position:relative;overflow:hidden;background:linear-gradient(135deg,rgba(18,195,165,.20),rgba(255,179,71,.20));border:1px solid var(--line);box-shadow:0 4px 14px rgba(0,0,0,.18),inset 0 1px 0 rgba(255,255,255,.06)}
.tag i{font-style:normal;background:linear-gradient(90deg,var(--pri),var(--pri2));-webkit-background-clip:text;background-clip:text;color:transparent;font-size:.85rem}
.tag::after{content:"";position:absolute;inset:0;transform:translateX(-120%);background:linear-gradient(90deg,transparent,rgba(255,255,255,.22),transparent);animation:shine 5s ease-in-out infinite}
@keyframes shine{0%,60%{transform:translateX(-120%)}90%,100%{transform:translateX(120%)}}
@keyframes bob{50%{transform:translateY(-4px)}}
h3{margin:0 0 .7rem;font-size:1rem}
small,.mut{color:var(--mut)}
.grow{flex:1;min-width:0}
main{padding:.5rem .9rem;max-width:45rem;margin:auto}
.card{background:linear-gradient(160deg,var(--card),var(--bg2));border:1px solid var(--line);border-radius:1.1rem;padding:.9rem;margin:.75rem 0;box-shadow:0 .5rem 1.4rem var(--sh)}
.row{display:flex;align-items:center;justify-content:space-between;gap:.5rem}
.grid{display:grid;gap:.5rem}.g2{grid-template-columns:1fr 1fr}
input,select,textarea{width:100%;background:var(--inp);color:var(--tx);border:1px solid var(--line);border-radius:.8rem;padding:.7rem .75rem;font:inherit;outline:none;transition:border-color .3s,box-shadow .35s}
input:focus,select:focus,textarea:focus{border-color:var(--pri);box-shadow:0 0 0 .25rem rgba(18,195,165,.2)}
textarea{resize:vertical;min-height:5rem;line-height:1.7}
input[type=range]{padding:0;accent-color:var(--pri);height:2rem}
button{font:inherit;cursor:pointer;border:0;color:#fff;border-radius:.8rem;padding:.7rem .9rem;transition:transform .35s var(--spring),background .3s,opacity .5s,box-shadow .3s}
button:active{transform:scale(.94)}
.btn{background:linear-gradient(135deg,var(--pri),#0a9aa8);font-weight:700;width:100%;position:relative;overflow:hidden}
.btn.sec{background:var(--card2);color:var(--tx)}.btn.ok{background:var(--ok);color:#06241a}.btn.bad{background:var(--bad)}
.btn:disabled{opacity:.6}
.ic{background:var(--card2);color:var(--tx);width:2.5rem;height:2.5rem;border-radius:50%;padding:0;font-size:1.15rem;flex:none}
.x{background:transparent;color:var(--mut);padding:.4rem .6rem}
.err{color:var(--bad);font-size:.9rem;min-height:1.1rem}
.item{display:flex;align-items:center;gap:.65rem;padding:.65rem;border-radius:.8rem;background:rgba(128,128,128,.09);margin-top:.5rem;transition:transform .35s var(--spring),opacity .5s}
.item:active{transform:scale(.985)}
.item.done b{text-decoration:line-through;color:var(--mut)}
.item b{display:block;transition:color .4s}
.item input[type=checkbox]{-webkit-appearance:none;appearance:none;width:1.7rem;height:1.7rem;flex:none;border-radius:50%;border:2px solid var(--mut);display:grid;place-items:center;transition:all .4s var(--spring);cursor:pointer;margin:0;padding:0;background:transparent}
.item input[type=checkbox]::after{content:'✓';font-weight:900;font-size:.95rem;color:#06241a;transform:scale(0) rotate(-90deg);transition:transform .45s var(--spring)}
.item input[type=checkbox]:checked{background:var(--ok);border-color:var(--ok);transform:scale(1.12);box-shadow:0 0 .9rem rgba(52,210,123,.5)}
.item input[type=checkbox]:checked::after{transform:scale(1) rotate(0)}
.bar{height:.55rem;background:rgba(128,128,128,.22);border-radius:99px;overflow:hidden;margin:.4rem 0 .8rem}
.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--pri2),var(--pri));border-radius:99px;transition:width .9s var(--ease)}
.bar.warn i{background:linear-gradient(90deg,var(--warn),var(--bad))}
.chips{display:flex;gap:.5rem;overflow:auto;padding:.15rem 0 .4rem}
.chip{background:var(--card2);color:var(--tx);padding:.5rem .9rem;border-radius:99px;white-space:nowrap;font-size:.9rem;position:relative;overflow:hidden;cursor:pointer;transition:transform .35s var(--spring),background .3s}
.chip:active{transform:scale(.93)}
.chip.on{background:var(--pri);color:#fff}
.alert{background:rgba(255,179,71,.15);border:1px solid rgba(255,179,71,.45);color:var(--tx);border-radius:.9rem;padding:.7rem .85rem;margin:.75rem 0}
.alert.bad{background:rgba(255,107,107,.15);border-color:rgba(255,107,107,.5);animation:pulseb 2.4s ease-in-out infinite}
.kpi{font-size:1.9rem;font-weight:800}
.empty{text-align:center;color:var(--mut);padding:1.1rem}
.stars{color:#ffc83d;letter-spacing:.12rem}
.q{font-size:1.15rem;line-height:1.8;font-weight:600}
.ringwrap{position:relative;width:13rem;height:13rem;margin:.4rem auto .8rem}
.ringwrap svg{width:100%;height:100%;transform:rotate(-90deg)}
.rbg{fill:none;stroke:rgba(128,128,128,.22);stroke-width:7}
.rfg{fill:none;stroke-width:7;stroke-linecap:round;stroke-dasharray:339.29;stroke-dashoffset:0;transition:stroke-dashoffset 1s linear}
.timer{position:absolute;inset:0;display:grid;place-items:center;font-size:2.8rem;font-weight:800;font-variant-numeric:tabular-nums}
.tw{position:relative;width:15.6rem;height:15.6rem;margin:.6rem auto}
.tw svg{position:absolute;inset:0;width:100%;height:100%;transform:rotate(-90deg)}
.big{width:11.8rem;height:11.8rem;border-radius:50%;position:absolute;inset:0;margin:auto;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;
background:radial-gradient(circle at 30% 25%,#5eead4,var(--pri) 55%,#0a7f73);box-shadow:0 0 0 .6rem rgba(18,195,165,.15),0 .9rem 2.4rem rgba(18,195,165,.35);font-size:4rem;font-weight:800;user-select:none;cursor:pointer;transition:transform .4s var(--spring)}
.big small{font-size:.9rem;color:rgba(255,255,255,.8);font-weight:400}
.big:active{transform:scale(.94)}
.big.bump{animation:bump .35s var(--spring)}
.az{background:rgba(128,128,128,.09);border:1px solid transparent;border-radius:.9rem;padding:.8rem;margin-top:.65rem;transition:opacity .5s,border-color .5s,transform .35s var(--spring)}
.az.done{opacity:.55;border-color:var(--ok)}
.az p{line-height:2;font-size:1.1rem;margin:.4rem 0 .7rem}
.az.bump{animation:azb .6s var(--spring)}
.opt{display:block;width:100%;text-align:right;background:var(--card2);color:var(--tx);margin-top:.6rem;padding:.9rem;font-size:1rem;border:2px solid transparent;position:relative;overflow:hidden;animation:optIn .55s var(--ease) both}
.opt:nth-of-type(1){animation-delay:.1s}.opt:nth-of-type(2){animation-delay:.18s}.opt:nth-of-type(3){animation-delay:.26s}.opt:nth-of-type(4){animation-delay:.34s}
.opt.right{background:rgba(52,210,123,.25);border-color:var(--ok);animation:okp .6s var(--spring)}
.opt.wrong{background:rgba(255,107,107,.25);border-color:var(--bad);animation:shake .5s}
.seg{display:grid;grid-template-columns:1fr 1fr;gap:.4rem;background:var(--card2);padding:.3rem;border-radius:.9rem}
.seg button{background:transparent;color:var(--mut)}
.seg button.on{background:var(--pri);color:#fff}
label.l{font-size:.85rem;color:var(--mut);margin:.2rem 0 -.2rem}
#auth{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:1rem}
.authbox{width:100%;max-width:25rem;text-align:center;animation:rise .6s var(--ease) both}
.authbox .alogo{font-size:3.4rem;animation:bounceIn .9s var(--spring) both}
.authbox form{text-align:right}
nav{position:fixed;bottom:0;left:0;right:0;display:flex;background:var(--nav);border-top:1px solid var(--line);padding:.4rem .4rem calc(.4rem + env(safe-area-inset-bottom));z-index:10;max-width:45rem;margin:auto}
nav button{flex:1;background:transparent;color:var(--mut);font-size:.7rem;padding:.4rem .1rem;display:flex;flex-direction:column;align-items:center;gap:.1rem;border-radius:.8rem;position:relative;overflow:hidden;z-index:1;transition:color .3s,transform .35s var(--spring)}
nav button span{display:block;font-size:1.4rem;transition:transform .5s var(--spring)}
nav button.on{color:var(--tx)}
nav button.on span{transform:translateY(-.1rem) scale(1.2)}
.pill{position:absolute;top:.4rem;bottom:calc(.4rem + env(safe-area-inset-bottom));left:0;width:0;border-radius:.8rem;background:linear-gradient(135deg,rgba(18,195,165,.3),rgba(255,179,71,.2));transition:transform .6s var(--spring),width .45s var(--ease),opacity .3s;z-index:0;pointer-events:none}
#toast{position:fixed;bottom:6.2rem;left:50%;transform:translate(-50%,30px) scale(.9);background:rgba(0,0,0,.82);color:#fff;padding:.65rem 1rem;border-radius:99px;opacity:0;transition:opacity .35s,transform .55s var(--spring);z-index:40;pointer-events:none;max-width:90%;text-align:center}
#toast.show{opacity:1;transform:translate(-50%,0) scale(1)}
#sbg{position:fixed;inset:0;background:rgba(0,0,0,.5);opacity:0;pointer-events:none;transition:opacity .3s;z-index:30}
#sbg.on{opacity:1;pointer-events:auto}
#sheet{position:fixed;left:.6rem;right:.6rem;bottom:calc(.6rem + env(safe-area-inset-bottom));max-width:44rem;margin:auto;background:var(--card);border:1px solid var(--line);border-radius:1.6rem;padding:.9rem 1.1rem 1.1rem;z-index:31;transform:translateY(130%);transition:transform .6s var(--spring);text-align:center}
#sheet.on{transform:none}
#sheet .grab{width:2.6rem;height:.3rem;border-radius:9px;background:var(--mut);opacity:.5;margin:0 auto .9rem}
#sheet p{font-size:1.05rem;font-weight:700;margin:0 0 1rem}
.rip{position:absolute;border-radius:50%;background:rgba(255,255,255,.28);transform:scale(0);animation:rip .65s var(--ease) forwards;pointer-events:none}
.fl{position:fixed;font-weight:800;font-size:1.4rem;color:#fff;pointer-events:none;z-index:45;animation:fup .8s var(--ease) forwards;text-shadow:0 2px 10px var(--pri)}
@keyframes rise{from{opacity:0;transform:translate(var(--dx,0),18px)}to{opacity:1;transform:none}}
@keyframes pop{from{opacity:0;transform:scale(.8) translateY(14px)}to{opacity:1;transform:none}}
@keyframes slideIn{from{opacity:0;transform:translateX(-44px) scale(.97)}to{opacity:1;transform:none}}
@keyframes optIn{from{opacity:0;transform:translateX(34px)}to{opacity:1;transform:none}}
@keyframes okp{0%{transform:scale(1)}40%{transform:scale(1.05)}100%{transform:scale(1)}}
@keyframes shake{20%{transform:translateX(-10px)}40%{transform:translateX(9px)}60%{transform:translateX(-6px)}80%{transform:translateX(4px)}}
@keyframes bounceIn{from{transform:scale(0) rotate(-40deg)}to{transform:none}}
@keyframes pulseb{50%{box-shadow:0 0 0 6px rgba(255,107,107,.15)}}
@keyframes rip{to{transform:scale(1);opacity:0}}
@keyframes bump{40%{transform:scale(.9)}100%{transform:scale(1)}}
@keyframes fup{to{transform:translateY(-100px) scale(1.4);opacity:0}}
@keyframes azb{0%{transform:scale(1)}40%{transform:scale(1.035)}100%{transform:scale(1)}}
#view{transition:opacity .15s}
#view.enter>*{animation:rise .45s var(--ease) both}
#view.enter>*:nth-child(2){animation-delay:.04s}#view.enter>*:nth-child(3){animation-delay:.07s}
#view.enter>*:nth-child(4){animation-delay:.11s}#view.enter>*:nth-child(5){animation-delay:.14s}
#view.enter>*:nth-child(6){animation-delay:.18s}#view.enter>*:nth-child(7){animation-delay:.22s}
#view.enter>*:nth-child(n+8){animation-delay:.26s}
.pop{animation:pop .6s var(--spring) both}
.slide{animation:slideIn .55s var(--ease) both}
.out{opacity:0!important;transform:translateX(70px) scale(.9)!important;height:0!important;padding-top:0!important;padding-bottom:0!important;margin-top:0!important;margin-bottom:0!important;overflow:hidden;border-width:0;transition:opacity .35s,transform .42s var(--ease),height .42s var(--ease),padding .42s,margin .42s!important}
canvas{display:block;margin:auto;max-width:100%}
.legend{display:flex;flex-wrap:wrap;gap:.5rem .9rem;justify-content:center;margin-top:.5rem;font-size:.85rem}
.legend i{display:inline-block;width:.65rem;height:.65rem;border-radius:50%;margin-left:.3rem}
#splash{position:fixed;inset:0;z-index:60;display:grid;place-items:center;overflow:hidden;background:radial-gradient(120% 90% at 50% 42%,#0a1a1a 0,#060c0d 58%,#04090a 100%)}
#splash .w2w{position:absolute;inset:0;display:grid;place-items:center;animation:w2sh .34s cubic-bezier(.36,.07,.19,.97) .5s both}
#splash .w2s{position:absolute;top:50%;left:0;width:78%;height:3px;margin-top:-1.5px;border-radius:3px;opacity:0;background:linear-gradient(90deg,transparent 8%,#fff 34%,#fff 66%,transparent 92%);box-shadow:0 0 10px 2px #fff,0 0 32px 7px rgba(94,234,212,.9),0 0 80px 22px rgba(18,195,165,.45);transform:translate3d(-120%,0,0) rotate(-15deg);animation:w2st .62s cubic-bezier(.45,0,.25,1) .04s both}
#splash .w2s::before{content:"";position:absolute;left:0;right:0;top:-8px;height:19px;border-radius:50%;background:linear-gradient(90deg,transparent,rgba(94,234,212,.35) 30%,rgba(255,255,255,.55) 50%,rgba(94,234,212,.35) 70%,transparent);filter:blur(3px)}
#splash .w2f{position:absolute;left:50%;top:50%;width:21rem;height:21rem;margin:-10.5rem 0 0 -10.5rem;border-radius:50%;pointer-events:none;opacity:0;background:radial-gradient(circle,rgba(255,255,255,.92) 0,rgba(94,234,212,.5) 15%,rgba(18,195,165,.24) 35%,rgba(255,179,71,.12) 55%,transparent 70%);animation:w2fl .72s ease-out .42s both}
#splash .w2r{position:absolute;left:50%;top:50%;width:18rem;height:18rem;margin:-9rem 0 0 -9rem;border-radius:50%;border:2px solid rgba(94,234,212,.6);box-shadow:0 0 18px rgba(94,234,212,.35) inset;opacity:0;transform:scale(.1);animation:w2rg .62s cubic-bezier(.2,.7,.3,1) .46s both}
#splash .w2c{position:relative;text-align:center;opacity:0;animation:w2in .5s cubic-bezier(.2,.9,.3,1) .44s both}
#splash .w2l{font-size:2.1rem;display:grid;place-items:center;width:4.3rem;height:4.3rem;margin:0 auto 1.1rem;border-radius:1.4rem;background:linear-gradient(150deg,var(--card2),var(--card));border:1px solid rgba(255,255,255,.1);box-shadow:0 10px 30px rgba(0,0,0,.5),0 0 0 1px rgba(18,195,165,.15),inset 0 1px 0 rgba(255,255,255,.08)}
#splash .w2t{font-size:1.55rem;font-weight:800;letter-spacing:.4px;direction:ltr;unicode-bidi:isolate;color:#fff;text-shadow:0 0 16px rgba(94,234,212,.65),0 0 40px rgba(18,195,165,.45),0 2px 12px rgba(0,0,0,.6)}
#splash .w2b{height:2px;width:0;margin:.9rem auto 0;border-radius:9px;background:linear-gradient(90deg,var(--pri2),var(--pri));animation:w2ln .5s var(--ease) .72s forwards}
#splash .w2k{position:absolute;left:50%;top:50%;width:0;height:0}
#splash .w2k i{position:absolute;left:-2px;top:-2px;width:4px;height:4px;border-radius:50%;background:#fff;opacity:0;box-shadow:0 0 9px 2px rgba(94,234,212,.95),0 0 20px 5px rgba(18,195,165,.4);animation:w2sp .9s cubic-bezier(.12,.62,.3,1) forwards}
#splash .w2k b{position:absolute;left:-1px;top:-9px;width:2px;height:18px;border-radius:2px;opacity:0;background:linear-gradient(180deg,transparent,#eafffb);box-shadow:0 0 6px 1px rgba(94,234,212,.85);transform:rotate(var(--a)) translateY(0) scaleY(.35);animation:w2sl .66s cubic-bezier(.1,.65,.3,1) forwards}
#splash.w2out{opacity:0;visibility:hidden;pointer-events:none;transform:scale(1.05);transition:opacity .4s var(--ease),transform .4s var(--ease),visibility .4s}
@keyframes w2st{0%{opacity:0;transform:translate3d(-120%,0,0) rotate(-15deg)}8%{opacity:1}80%{opacity:1}100%{opacity:0;transform:translate3d(160%,0,0) rotate(-15deg)}}
@keyframes w2fl{0%{opacity:0;transform:scale(.25)}14%{opacity:1;transform:scale(1.02)}48%{opacity:.42}100%{opacity:0;transform:scale(1.45)}}
@keyframes w2in{0%{opacity:0;transform:scale(1.75)}55%{opacity:1;transform:scale(.955)}78%{transform:scale(1.015)}100%{opacity:1;transform:scale(1)}}
@keyframes w2ln{to{width:7.5rem}}
@keyframes w2sp{0%{opacity:0;transform:translate3d(0,0,0) scale(.3)}10%{opacity:1}55%{opacity:.9}100%{opacity:0;transform:translate3d(var(--x),var(--y),0) scale(.1)}}
@keyframes w2sl{0%{opacity:0;transform:rotate(var(--a)) translateY(0) scaleY(.3)}12%{opacity:.95}100%{opacity:0;transform:rotate(var(--a)) translateY(calc(-1 * var(--d))) scaleY(1.5)}}
@keyframes w2rg{0%{opacity:0;transform:scale(.1)}10%{opacity:.85}100%{opacity:0;transform:scale(1.15)}}
@keyframes w2sh{0%,100%{transform:translate3d(0,0,0)}12%{transform:translate3d(-6px,3px,0) rotate(-.35deg)}26%{transform:translate3d(7px,-4px,0) rotate(.4deg)}40%{transform:translate3d(-5px,-2px,0)}56%{transform:translate3d(4px,3px,0) rotate(-.25deg)}72%{transform:translate3d(-3px,1px,0)}86%{transform:translate3d(2px,-1px,0)}}
@media (prefers-reduced-motion:reduce){#splash .w2s,#splash .w2s::before,#splash .w2f,#splash .w2r,#splash .w2w,#splash .w2c,#splash .w2b,#splash .w2k i,#splash .w2k b{animation:none!important}#splash .w2s,#splash .w2f,#splash .w2r{opacity:0}#splash .w2k{display:none}#splash .w2c{opacity:1;transform:none}#splash .w2b{width:7.5rem}}
/* ---------- 8) موسيقى (شكل Spotify + زجاج مطفي frosted glass) ---------- */
:root{--glass:rgba(255,255,255,.055);--glass2:rgba(255,255,255,.10);--glassline:rgba(255,255,255,.14);--glasshl:rgba(255,255,255,.16);--glasssh:0 .45rem 1.2rem rgba(0,0,0,.18)}
[data-theme=light]{--glass:rgba(255,255,255,.58);--glass2:rgba(255,255,255,.74);--glassline:rgba(255,255,255,.92);--glasshl:rgba(255,255,255,.95);--glasssh:0 .45rem 1.2rem rgba(16,60,52,.10)}
nav{overflow-x:auto;overflow-y:hidden;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
nav button{flex:1;min-width:2.85rem;white-space:nowrap}
@media (max-width:370px){nav button{font-size:.58rem;min-width:0;padding-left:0;padding-right:0}}
.sphero{margin:-.5rem -.9rem 0;padding:.85rem .9rem .3rem;background:linear-gradient(180deg,var(--spc,rgba(18,195,165,.18)),transparent);transition:background .9s var(--ease)}
.sphero h2{margin:0;font-size:1.6rem;font-weight:800;letter-spacing:-.02em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.spsub{color:var(--mut);font-size:.76rem;margin-top:.2rem}
.spchips{display:flex;gap:.45rem;margin-top:.7rem;overflow:auto;scrollbar-width:none;padding-bottom:.15rem}
.spchips::-webkit-scrollbar{display:none}
.spchip{flex:none;background:var(--glass);border:1px solid var(--glassline);color:var(--tx);font-size:.82rem;font-weight:700;padding:.42rem .95rem;border-radius:99px;-webkit-backdrop-filter:blur(10px) saturate(150%);backdrop-filter:blur(10px) saturate(150%);transition:transform .3s var(--spring),background .3s,color .3s}
.spchip:active{transform:scale(.94)}
.spchip.on{background:var(--pri);border-color:transparent;color:#04120f;box-shadow:0 .35rem .9rem rgba(18,195,165,.32)}
[data-theme=light] .spchip.on{color:#fff}
.spsearch{display:flex;align-items:center;gap:.55rem;margin-top:.7rem;background:var(--glass);border:1px solid var(--glassline);border-radius:.85rem;padding:0 .75rem;-webkit-backdrop-filter:blur(16px) saturate(160%);backdrop-filter:blur(16px) saturate(160%);box-shadow:inset 0 1px 0 var(--glasshl),var(--glasssh)}
.spsearch svg{width:1.1rem;height:1.1rem;fill:var(--mut);flex:none}
.spsearch input{background:none;border:0;box-shadow:none;padding:.6rem 0;font-size:.95rem;border-radius:0}
.spsearch input:focus{border:0;box-shadow:none}
.spact{display:flex;align-items:center;gap:.5rem;margin:.8rem 0 .2rem}
.spplay{width:3.05rem;height:3.05rem;border-radius:50%;background:var(--pri);color:#04120f;display:grid;place-items:center;flex:none;box-shadow:0 .4rem 1.1rem rgba(18,195,165,.32);transition:transform .35s var(--spring)}
[data-theme=light] .spplay{color:#fff}
.spplay:active{transform:scale(.92)}
.spplay svg{width:1.45rem;height:1.45rem;fill:currentColor;margin-inline-start:.12rem}
.spico,.spb{display:grid;place-items:center;background:transparent;color:var(--mut);padding:0;flex:none;border-radius:50%}
.spico{width:2.4rem;height:2.4rem}
.spico svg{width:1.3rem;height:1.3rem;fill:currentColor}
.spico.on{color:var(--pri)}
.spb{width:2.15rem;height:2.15rem}
.spb svg{width:1.15rem;height:1.15rem;fill:currentColor}
.spb.liked{color:var(--pri)}
.spadd{margin-inline-start:auto;display:inline-flex;align-items:center;gap:.3rem;border:1px solid var(--glassline);border-radius:99px;padding:.45rem .9rem;font-size:.8rem;font-weight:700;color:var(--tx);background:var(--glass);-webkit-backdrop-filter:blur(12px) saturate(150%);backdrop-filter:blur(12px) saturate(150%);box-shadow:inset 0 1px 0 var(--glasshl);white-space:nowrap;cursor:pointer;transition:transform .3s var(--spring)}
.spadd:active{transform:scale(.95)}
.spbar2{height:.35rem;background:rgba(128,128,128,.22);border-radius:99px;overflow:hidden;margin:.55rem 0 0}
.spbar2 i{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--pri2),var(--pri));border-radius:99px;transition:width .35s var(--ease)}
.splist{padding:.15rem 0 .6rem}
.sprow{display:flex;align-items:center;gap:.6rem;padding:.42rem .5rem;border-radius:.85rem;background:var(--glass);border:1px solid var(--glassline);margin-top:.4rem;box-shadow:inset 0 1px 0 var(--glasshl);transition:background .25s,transform .25s var(--spring)}
.sprow:active{background:var(--glass2);transform:scale(.99)}
.spart{width:3.1rem;height:3.1rem;border-radius:.4rem;flex:none;display:grid;place-items:center;font-size:1.2rem;font-weight:800;color:rgba(255,255,255,.92);box-shadow:0 .25rem .7rem rgba(0,0,0,.22);cursor:pointer}
.spmeta{flex:1;min-width:0;cursor:pointer}
.spt{font-size:.95rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.sps{font-size:.76rem;color:var(--mut);margin-top:.12rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.sprow.cur .spt{color:var(--pri);font-weight:700}
.spempty{text-align:center;color:var(--mut);padding:2.2rem 1.4rem;line-height:1.9;font-size:.9rem}
.spempty b{display:block;color:var(--tx);font-size:1.05rem;margin-bottom:.3rem}
.spgrid{display:grid;grid-template-columns:1fr 1fr;gap:.55rem;margin:.2rem 0 .5rem}
.spcard{display:flex;align-items:center;gap:.5rem;background:var(--glass);border:1px solid var(--glassline);border-radius:.85rem;padding:.45rem;text-align:right;color:var(--tx);min-width:0;box-shadow:inset 0 1px 0 var(--glasshl),var(--glasssh);-webkit-backdrop-filter:blur(12px) saturate(150%);backdrop-filter:blur(12px) saturate(150%);transition:transform .3s var(--spring)}
.spcard:active{transform:scale(.97)}
.spcv{width:2.5rem;height:2.5rem;border-radius:.4rem;flex:none;display:grid;place-items:center;font-size:1.05rem;font-weight:800;background:linear-gradient(135deg,var(--pri),#0a9aa8);color:#fff}
.spnew{display:flex;gap:.5rem;align-items:center;margin-top:.6rem}
.spnew input{flex:1;min-width:0}
.spnew .spadd{margin:0}
#spmini{position:fixed;inset-inline:.5rem;bottom:calc(3.95rem + env(safe-area-inset-bottom));max-width:44rem;margin:auto;display:none;align-items:center;gap:.55rem;background:var(--glass2);border:1px solid var(--glassline);border-radius:1rem;padding:.4rem .55rem .6rem;z-index:11;-webkit-backdrop-filter:blur(22px) saturate(180%);backdrop-filter:blur(22px) saturate(180%);box-shadow:inset 0 1px 0 var(--glasshl),0 .7rem 1.8rem var(--sh);overflow:hidden;animation:spmin .35s var(--ease) both}
@keyframes spmin{from{opacity:0;transform:translateY(1.2rem)}to{opacity:1;transform:none}}
#spmini .spart{width:2.45rem;height:2.45rem;font-size:.95rem}
#spmini .spt{font-size:.85rem}
#spmini .sps{font-size:.72rem}
#spmini .spbar{position:absolute;inset-inline:.55rem;bottom:.2rem;height:2px;background:rgba(128,128,128,.3);border-radius:9px;overflow:hidden}
#spmini .spbar i{display:block;height:100%;width:0;background:var(--pri)}
body.mplay{padding-bottom:12.5rem}
body.mplay #toast{bottom:8.4rem}
#spfull{position:fixed;inset:0;z-index:20;display:none;flex-direction:column;padding:calc(env(safe-area-inset-top) + .7rem) 1.15rem calc(env(safe-area-inset-bottom) + 1rem);max-width:45rem;margin:auto;overflow:auto;background:linear-gradient(180deg,var(--spf,rgba(31,58,42,.7)),var(--spfb,rgba(10,18,20,.88)) 78%);-webkit-backdrop-filter:blur(26px) saturate(160%);backdrop-filter:blur(26px) saturate(160%)}
#spfull.open{display:flex;animation:spup .4s var(--ease) both}
@keyframes spup{from{transform:translateY(100%)}to{transform:none}}
.spftop{display:flex;align-items:center;justify-content:space-between;color:var(--mut);font-size:.76rem;font-weight:700}
.spftop .spb{color:var(--tx)}
.spfbody{flex:1;min-height:0;display:grid;place-items:center;padding:.6rem 0}
#spfCover{width:100%;max-width:18.5rem;aspect-ratio:1;margin:0;border-radius:.7rem;display:grid;place-items:center;font-size:5.2rem;font-weight:800;color:rgba(255,255,255,.88);box-shadow:0 1rem 2.6rem rgba(0,0,0,.38)}
.spart,#spfCover{position:relative;overflow:hidden}
.spart img,#spfCover img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;pointer-events:none}
#spfCover{max-width:min(18.5rem,47vh);flex:none}
.spviz{display:block;flex:none;width:100%;height:3rem;color:var(--pri);background:var(--glass);border:1px solid var(--glassline);border-radius:.65rem}
.spviz[hidden]{display:none}
#spListViz{height:2.2rem;margin:.45rem 0}
.spftitle{display:flex;align-items:center;gap:.5rem;margin-top:1rem}
.spftitle h2{margin:0;font-size:1.3rem;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#spfull input[type=range]{margin:.9rem 0 0;height:1.4rem;accent-color:var(--tx);background:transparent;direction:ltr;-webkit-appearance:none;appearance:none}
#spfull input[type=range]::-webkit-slider-runnable-track{height:4px;border-radius:9px;background:rgba(128,128,128,.45)}
#spfull input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:14px;height:14px;border-radius:50%;background:var(--tx);margin-top:-5px;box-shadow:0 1px 4px rgba(0,0,0,.4)}
.spftimes{display:flex;justify-content:space-between;direction:ltr;color:var(--mut);font-size:.72rem;font-variant-numeric:tabular-nums}
.spfctrl{display:flex;align-items:center;justify-content:space-between;direction:ltr;margin-top:.9rem;padding:0 .15rem}
.spfctrl .spb{width:2.6rem;height:2.6rem;color:var(--tx)}
.spfctrl .spb svg{width:1.35rem;height:1.35rem}
.spfctrl .spb.on{color:var(--pri)}
.spfplay{width:4rem;height:4rem;border-radius:50%;background:var(--tx);color:var(--bg);display:grid;place-items:center;flex:none;box-shadow:0 .5rem 1.4rem rgba(0,0,0,.35);transition:transform .3s var(--spring)}
.spfplay svg{width:1.9rem;height:1.9rem;fill:currentColor}
.spfplay:active{transform:scale(.93)}
#speqwrap{position:fixed;inset:0;z-index:22;display:none;background:rgba(0,0,0,.42);-webkit-backdrop-filter:blur(5px);backdrop-filter:blur(5px)}
#speqwrap.on{display:flex;align-items:flex-end;justify-content:center}
#speqsheet{width:100%;max-width:44rem;margin:0 .5rem calc(.5rem + env(safe-area-inset-bottom))}
body.eqopen #toast{bottom:auto;top:calc(env(safe-area-inset-top) + .8rem)}
.speq{padding:.8rem .85rem .9rem;border-radius:1.15rem;background:var(--glass2);border:1px solid var(--glassline);box-shadow:inset 0 1px 0 var(--glasshl),0 1rem 2.4rem rgba(0,0,0,.34);-webkit-backdrop-filter:blur(24px) saturate(180%);backdrop-filter:blur(24px) saturate(180%);animation:speqin .34s var(--ease) both}
@keyframes speqin{from{transform:translateY(1.6rem);opacity:.35}to{transform:none;opacity:1}}
.speq .spchips{margin-top:.6rem;flex-wrap:wrap;overflow:visible}
.speqr{display:flex;align-items:center;gap:.55rem;margin-top:.75rem}
.speqr>span{width:5.6rem;flex:none;font-size:.8rem;font-weight:700}
.speqr small{width:3.2rem;flex:none;text-align:left;direction:ltr;font-variant-numeric:tabular-nums;color:var(--mut);font-size:.72rem}
.speqr input[type=range]{flex:1;min-width:0;height:1.7rem;margin:0;accent-color:var(--pri);direction:ltr}
.speqnote{margin-top:.65rem;font-size:.7rem;color:var(--mut);line-height:1.75}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important}}

/* APP_POLISH_1 - بني × أزرق */
:root{--bg:#100c0a;--bg2:#17110e;--card:#1e1712;--card2:#2b211a;--pri:#5aa0f2;--pri2:#d59a5c;--ok:#4fb783;--bad:#ef6f68;--warn:#e0a94a;--tx:#f7efe6;--mut:#a5917f;--line:rgba(255,236,214,.10);--inp:#150f0c;--nav:#17110e;--glow1:#1b4d86;--glow2:rgba(151,96,47,.32);--sh:rgba(0,0,0,.45);--onpri:#0b1420;--priGlow:rgba(90,160,242,.34)}
[data-theme=light]{--bg:#fbf5ee;--bg2:#fffdf9;--card:#ffffff;--card2:#f1e5d7;--pri:#1d63b8;--pri2:#8a5326;--ok:#1d8552;--bad:#c4453f;--warn:#9a6417;--tx:#1b1310;--mut:#6d5b4c;--line:rgba(72,46,22,.14);--inp:#f9f2e9;--nav:#fffdf9;--glow1:#d3e4f8;--glow2:rgba(238,205,167,.62);--sh:rgba(84,54,24,.14);--onpri:#ffffff;--priGlow:rgba(29,99,184,.26)}
body::before{background:radial-gradient(38vmax 38vmax at 76% 8%,var(--glow1) 0,transparent 62%),radial-gradient(34vmax 34vmax at 14% 86%,var(--glow2) 0,transparent 62%),radial-gradient(24vmax 24vmax at 52% 58%,rgba(90,160,242,.10) 0,transparent 66%)}
.tag{background:linear-gradient(135deg,rgba(90,160,242,.22),rgba(213,154,92,.22))}
.pill{background:linear-gradient(135deg,rgba(90,160,242,.32),rgba(213,154,92,.22))}
input:focus,select:focus,textarea:focus{box-shadow:0 0 0 .25rem rgba(90,160,242,.22)}
.btn{background:linear-gradient(135deg,var(--pri),#2a63b0)}
.btn.ok,.item input[type=checkbox]::after,.chip.on,.seg button.on,.spchip.on,.spplay{color:var(--onpri)}
.spchip.on,.spplay{box-shadow:0 .35rem .9rem var(--priGlow)}
.spcv{background:linear-gradient(135deg,var(--pri),#2a63b0)}
.stars{color:#e0a94a}
.big{background:radial-gradient(circle at 30% 25%,#8cc0f8,var(--pri) 55%,#1f4f8f);box-shadow:0 0 0 .6rem rgba(90,160,242,.16),0 .9rem 2.4rem rgba(90,160,242,.35)}
.sphero{background:linear-gradient(180deg,var(--spc,rgba(90,160,242,.18)),transparent)}
#spfull{background:linear-gradient(180deg,var(--spf,rgba(38,26,20,.72)),var(--spfb,rgba(16,12,10,.9)) 78%)}
#splash{background:radial-gradient(120% 90% at 50% 42%,#1c1209 0,#0e0a07 58%,#070504 100%)}
#splash .w2s{box-shadow:0 0 10px 2px #fff,0 0 32px 7px rgba(140,192,248,.9),0 0 80px 22px rgba(90,160,242,.45)}
#splash .w2s::before{background:linear-gradient(90deg,transparent,rgba(140,192,248,.38) 30%,rgba(255,255,255,.55) 50%,rgba(140,192,248,.38) 70%,transparent)}
#splash .w2f{background:radial-gradient(circle,rgba(255,255,255,.92) 0,rgba(140,192,248,.5) 15%,rgba(90,160,242,.24) 35%,rgba(213,154,92,.14) 55%,transparent 70%)}
#splash .w2r{border-color:rgba(140,192,248,.6);box-shadow:0 0 18px rgba(140,192,248,.35) inset}
#splash .w2t{text-shadow:0 0 16px rgba(140,192,248,.65),0 0 40px rgba(90,160,242,.45),0 2px 12px rgba(0,0,0,.6)}
#splash .w2k i{box-shadow:0 0 9px 2px rgba(140,192,248,.95),0 0 20px 5px rgba(90,160,242,.4)}
#splash .w2k b{background:linear-gradient(180deg,transparent,#eaf3ff);box-shadow:0 0 6px 1px rgba(140,192,248,.85)}
/* PLAYER_FULLBLEED_V1 */
#spfull{color:#fff;--tx:#fff;--mut:rgba(255,255,255,.76);--line:rgba(255,255,255,.2);--pri:#8ec1f8;padding:0;overflow:hidden;background:#0b0806}
#spfull .spfbody{position:absolute;inset:0;z-index:0;display:block;padding:0;min-height:0}
#spfull #spfCover{position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;aspect-ratio:auto;margin:0;border-radius:0;box-shadow:none;font-size:4.5rem;color:rgba(255,255,255,.55);flex:none}
#spfull #spfCover img{object-position:50% 38%}
#spfull #spfCover::after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(8,6,4,.52),rgba(8,6,4,.06) 22%,rgba(8,6,4,.14) 46%,rgba(8,6,4,.62))}
#spfull .spftop{position:relative;z-index:3;padding:calc(env(safe-area-inset-top) + .8rem) 1.15rem 0;color:rgba(255,255,255,.86);text-shadow:0 1px 8px rgba(0,0,0,.6)}
#spfull .spftop .spb{color:#fff}
#spfull .spfpanel{position:relative;z-index:2;margin-top:auto;padding:.7rem 1.15rem calc(env(safe-area-inset-bottom) + 1rem);border-top:1px solid rgba(255,255,255,.16);border-radius:1.6rem 1.6rem 0 0;background:linear-gradient(180deg,rgba(18,13,10,.34),rgba(10,8,6,.66));-webkit-backdrop-filter:blur(28px) saturate(150%);backdrop-filter:blur(28px) saturate(150%);box-shadow:inset 0 1px 0 rgba(255,255,255,.10),0 -1.2rem 2.6rem rgba(0,0,0,.34)}
#spfull .spfpanel .spftitle{margin-top:.75rem}
#spfull .spftitle h2{text-shadow:0 1px 8px rgba(0,0,0,.5)}
#spfull .sps{color:rgba(255,255,255,.74)}
#spfull .spviz{background:rgba(255,255,255,.07);border-color:rgba(255,255,255,.12)}
#spfull .spftimes{color:rgba(255,255,255,.7)}
#spfull input[type=range]::-webkit-slider-runnable-track{background:rgba(255,255,255,.34)}
#spfull input[type=range]::-webkit-slider-thumb{background:#fff;box-shadow:0 1px 5px rgba(0,0,0,.5)}
#spfull .spfctrl .spb{color:#fff}
#spfull .spfctrl .spb.on{color:#8ec1f8}
#spfull .spfplay{background:#fff;color:#0f0b08;box-shadow:0 .5rem 1.6rem rgba(0,0,0,.45)}
@media (max-height:720px){#spfull .spviz{height:2.1rem}#spfull .spfctrl .spb{width:2.35rem;height:2.35rem}#spfull .spfplay{width:3.5rem;height:3.5rem}#spfull .spftitle h2{font-size:1.12rem}#spfull .spfpanel .spftitle{margin-top:.5rem}}
</style></head>
<body>
<div id="auth" hidden></div>
<div id="app" hidden>
 <div id="bcsync" hidden><i></i></div>
 <header><div class="logo">🎓</div><div class="grow"><h1>Føx <span class="amp">&amp;</span> Ğokɛr <span id="vchip" style="font-size:.55rem;font-weight:700;opacity:.6;vertical-align:.15em;margin-inline-start:.25rem">v3.8.1</span></h1><div class="tag"><i>✦</i>افعلها لأنهم قالوا مستحيل</div><small id="hello" hidden></small></div>
  <button class="ic" onclick="go('settings')" aria-label="الإعدادات">⚙️</button></header>
 <main id="view"></main>
 <div id="vskel" hidden aria-hidden="true"></div>
 <nav><i class="pill"></i>
  <button data-t="home" onclick="go('home')"><span>🏠</span>الرئيسية</button>
  <button data-t="study" onclick="go('study')"><span>📚</span>مذاكرة</button>
  <button data-t="money" onclick="go('money')"><span>💸</span>مصروفك</button>
  <button data-t="music" onclick="go('music')"><span>🎵</span>موسيقى</button>
  <button data-t="more" onclick="go('more')"><span>☰</span>المزيد</button>
 </nav>
</div>
<div id="skel" aria-hidden="true"><div class="skwrap"><div class="skhd"><i class="skl skc"></i><div class="skgrow"><b class="skl"></b><b class="skl"></b></div></div>
<div class="card"><div class="skl skln" style="width:38%"></div><div class="skl skls" style="width:72%"></div><div class="skl skls" style="width:54%"></div></div>
<div class="card"><div class="skl skln" style="width:46%"></div><div class="skl skls" style="width:64%"></div><div class="skl skls" style="width:80%"></div></div>
<div class="card"><div class="skl skln" style="width:30%"></div><div class="skl skls" style="width:68%"></div></div></div></div>
<div id="splash" aria-hidden="true"><div class="w2w"><span class="w2f"></span><span class="w2r"></span><span class="w2s"></span><div class="w2c"><div class="w2l">🎓</div><div class="w2t">Welcome Abu yadak</div><div class="w2b"></div></div><div class="w2k"></div></div></div>
<div id="toast"></div>
<div id="sbg"></div>
<div id="sheet"><div class="grab"></div><p id="smsg"></p><div id="sbtns" class="grid"></div></div>
<script>
const $=s=>document.querySelector(s),V=()=>$('#view');
const fd=d=>{if(!d)return '';const m=String(d).match(/^(\d{4})-(\d{2})-(\d{2})$/);return m?(+m[3])+'/'+(+m[2]):esc(d)};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const ymd=d=>{const z=new Date(d.getTime()-d.getTimezoneOffset()*6e4);return z.toISOString().slice(0,10)};
const val=id=>(($('#'+id)||{}).value||'').trim();
const shuffle=a=>{a=[...a];for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let ME=null,ST={};
/* BOOT_BATCH_V1: طلب واحد لكل حاجة الشاشة الأولى محتاجاها */
let _BT=null;
const _BK={'settings':'settings','lessons':'lessons','expenses?days=60':'expenses','account/profile':'profile','auth/me':'me'};
async function bootPrime(){
 try{
  const b=await api('boot?today='+ymd(new Date()));
  _BT=b;
  if(b.me)ME=Object.assign({},ME||{},b.me);
  try{_BC={t:Date.now(),me:Object.assign({},ME),st:Object.assign({},ST),data:JSON.parse(JSON.stringify(b))};bcWrite()}catch(e){}
  return 1;
 }catch(e){_BT=null;return 0}
}
/* BOOT_CACHE_V1: افتح فورًا من الكاش وبعدها حدّث في الخلفية */
const _BCK='fox_boot_v1';let _BC=null;
function bcWrite(){try{if(_BC)localStorage.setItem(_BCK,JSON.stringify(_BC))}catch(e){}}
function bcRead(){try{const x=localStorage.getItem(_BCK);if(!x)return null;const o=JSON.parse(x);if(!o||!o.me||!o.data)return null;if(Date.now()-(o.t||0)>6048e5)return null;return o}catch(e){return null}}
function bcClear(){try{localStorage.removeItem(_BCK)}catch(e){}}
function bcSync(on){try{const b=document.getElementById('bcsync');if(b)b.hidden=!on}catch(e){}}
/* SEC_CACHE_V1: كاش الأقسام — ارسم فورًا من آخر نسخة محفوظة، وحدّث في الخلفية */
const _SKC='fox_sec_v1';
const _SWC={u:'',d:null,seq:0,stale:new Set(),pf:0};
function swUser(){try{return String((ME&&(ME.id||ME.username))||'anon')}catch(e){return 'anon'}}
function swLoad(){const u=swUser();if(_SWC.d&&_SWC.u===u)return _SWC.d;_SWC.u=u;let o={};
 try{const raw=localStorage.getItem(_SKC+':'+u);if(raw){const p=JSON.parse(raw);if(p&&typeof p==='object')o=p}}catch(e){}_SWC.d=o;return o}
function swSave(){try{localStorage.setItem(_SKC+':'+_SWC.u,JSON.stringify(_SWC.d))}catch(e){swPrune()}}
function swPrune(){const d=_SWC.d||{},ks=Object.keys(d).sort(function(a,b){return (d[a]&&d[a].t||0)-(d[b]&&d[b].t||0)});
 for(let i=0;i<Math.ceil(ks.length/2);i++)delete d[ks[i]];
 try{localStorage.setItem(_SKC+':'+_SWC.u,JSON.stringify(d))}catch(e){try{localStorage.removeItem(_SKC+':'+_SWC.u)}catch(x){}_SWC.d={}}}
function swGet(p){const d=swLoad(),e=d[p];return (e&&typeof e==='object'&&e.v!==undefined)?e.v:undefined}
const _NOSEC=/^(discover|lyrics|export|backup|uploadcode)/;
function swSet(p,v){if(_NOSEC.test(p))return;try{const t=JSON.stringify(v);if(t&&t.length>200000)return}catch(e){return}
 const d=swLoad();d[p]={t:Date.now(),v:v};
 const ks=Object.keys(d);
 if(ks.length>40){ks.sort(function(a,b){return ((d[a]&&d[a].t)||0)-((d[b]&&d[b].t)||0)});for(let i=0;i<ks.length-40;i++)delete d[ks[i]]}
 swSave()}
function swDrop(pre){const d=swLoad();let ch=0;for(const k in d){if(k===pre||k.indexOf(pre)===0){delete d[k];ch=1}}if(ch)swSave()}
function swClear(){try{localStorage.removeItem(_SKC+':'+swUser())}catch(e){}_SWC.d=null}
function auUid(){try{return (ME&&ME.id)?String(ME.id):''}catch(e){return ''}}
function auUrl(id){return '/api/music/file/'+id+'?u='+(auUid()||'0')}
async function auPurge(uid){
 try{
  if(!('caches' in window))return;
  const c=await caches.open('fox-audio-1'),ks=await c.keys();
  for(let i=0;i<ks.length;i++){
   if(!uid){await c.delete(ks[i]);continue}
   let v='';try{v=new URL(ks[i].url).searchParams.get('u')||''}catch(e){}
   if(v===String(uid))await c.delete(ks[i]);
  }
 }catch(e){}}
function swLogout(){
 const u=swUser();
 try{localStorage.removeItem(_SKC+':'+u)}catch(e){}
 _SWC.d=null;_SWC.pf=0;
 try{localStorage.removeItem('fox_last_user')}catch(e){}
 auPurge(u);
}
function swGuard(){
 try{
  const cur=swUser(),last=localStorage.getItem('fox_last_user')||'';
  if(last&&last!==cur){
   try{localStorage.removeItem(_SKC+':'+last)}catch(e){}
   auPurge(last);
  }
  localStorage.setItem('fox_last_user',cur);
 }catch(e){}}
function swAuthLost(){
 try{
  if(!ME)return;
  const u=swUser();ME=null;
  try{localStorage.removeItem(_SKC+':'+u)}catch(e){}
  _SWC.d=null;_SWC.pf=0;
  try{localStorage.removeItem('fox_last_user')}catch(e){}
  auPurge(u);bcClear();showAuth();
 }catch(e){}}
const _PREF=['lessons','mistakes','tasks','exams','notes','places','scores','music','expenses?days=60','settings','quiz_q'];
function swPrefetch(){
 if(_SWC.pf)return;_SWC.pf=1;
 let i=0;
 (function nx(){
  if(!ME){_SWC.pf=0;return}
  if(i>=_PREF.length)return;
  const p=_PREF[i++];
  if(swGet(p)!==undefined){setTimeout(nx,0);return}
  fetch('/api/'+p,{credentials:'same-origin'}).then(function(r){return r.ok?r.json():null}).then(function(j){
   if(j!==null){swSet(p,j);_GC.set(p,{t:Date.now(),v:j})}
  }).catch(function(){}).then(function(){setTimeout(nx,150)})
 })()}
function swFree(){
 try{const a=document.activeElement;if(a&&a!==document.body){const n=(a.tagName||'').toLowerCase();if(n==='input'||n==='textarea'||n==='select'||a.isContentEditable)return false}
  const on=function(id){const e=document.getElementById(id);return !!(e&&e.classList&&e.classList.contains('on'))};
  if(on('sheet')||on('sbg')||on('spfull'))return false;
  if(V().querySelector('.slide'))return false;
 }catch(e){return false}
 return true}
function swReval(t,seq){
 const paths=[];_SWC.stale.forEach(function(p){paths.push(p)});_SWC.stale.clear();
 if(!paths.length)return;
 let chg=0;
 Promise.all(paths.map(function(p){
  return fetch('/api/'+p,{credentials:'same-origin',headers:{'Content-Type':'application/json'}}).then(function(r){if(r.status===401){swAuthLost();return null}return r.ok?r.json():null}).then(function(j){
   if(j===null)return;
   let same=false;try{same=JSON.stringify(swGet(p))===JSON.stringify(j)}catch(e){}
   _GC.set(p,{t:Date.now(),v:j});
   if(!same){chg=1;swSet(p,j)}
  }).catch(function(){})
 })).then(function(){
  if(!chg||window.tab!==t)return;
  let cur='';try{cur=V().dataset.pseq||''}catch(e){}
  if(cur!==String(seq))return;
  if(!swFree())return;
  swPaint(t)
 })}
function swPaint(t){
 const seq=++_SWC.seq;_SWC.stale.clear();
 Promise.resolve(VIEWS[t]()).then(function(){
  try{V().dataset.pseq=String(seq)}catch(e){}
  swReval(t,seq)
 }).catch(function(e){toast('⚠️ '+e.message)})}
const _GC=new Map();
async function api(p,m='GET',b){
 const _k=(m==='GET'&&_BT)?(_BK[p]||(p.indexOf('tasks?at=')===0?'tasks':'')):'';if(_k&&_BT[_k]!==undefined){const v=_BT[_k];delete _BT[_k];_GC.set(p,{t:Date.now(),v:v});swSet(p,v);return v}
 if(m==='GET'){
  const _c=_GC.get(p);if(_c&&Date.now()-_c.t<90000){if(Date.now()-_c.t>5000)_SWC.stale.add(p);return _c.v}
  const _s=swGet(p);if(_s!==undefined){_SWC.stale.add(p);return _s}}
 const r=await fetch('/api/'+p,{method:m,headers:{'Content-Type':'application/json'},body:b!==undefined?JSON.stringify(b):undefined,credentials:'same-origin'});
 let j={};try{j=await r.json()}catch(e){}
 if(r.status==401&&!p.startsWith('auth/')){swAuthLost();throw new Error('سجّل دخولك من جديد')}
 if(!r.ok)throw new Error(j.error||'حصل خطأ');
 if(m==='GET'){_GC.set(p,{t:Date.now(),v:j});swSet(p,j)}
 else{_GC.clear();swDrop(String(p).split('/')[0].split('?')[0])}
 return j}
function toast(t){const e=$('#toast');e.textContent=t;e.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>e.classList.remove('show'),2300)}
function beep(){try{const a=new (window.AudioContext||window.webkitAudioContext)(),o=a.createOscillator(),g=a.createGain();o.connect(g);g.connect(a.destination);o.frequency.value=880;g.gain.value=.2;o.start();setTimeout(()=>{o.stop();a.close()},600)}catch(e){}if(navigator.vibrate)navigator.vibrate([200,100,200])}
async function add(t,o,after){try{await api(t,'POST',o);after&&after()}catch(e){toast('⚠️ '+e.message)}}
function setSet(k,v){v=String(v);ST[k]=v;if(k=='theme')try{localStorage.setItem('theme',v)}catch(e){}api('settings','POST',{k,v}).catch(()=>{})}
const _t={};function setSetSoon(k,v){v=String(v);ST[k]=v;clearTimeout(_t[k]);_t[k]=setTimeout(()=>api('settings','POST',{k,v}).catch(()=>{}),350)}
function applyPrefs(){let th=ST.theme;if(!th){try{th=localStorage.getItem('theme')}catch(e){}}th=th||'dark';
 document.documentElement.dataset.theme=th;document.documentElement.style.setProperty('--fs',Math.min(22,Math.max(14,+ST.fs||16))+'px');
 document.documentElement.style.setProperty('--rad',Math.min(30,Math.max(2,+ST.rad||16))+'px');
 if(ST.c1){document.documentElement.style.setProperty('--pri',ST.c1);document.documentElement.style.setProperty('--priGlow',ST.c1+'55')}
 if(ST.c2)document.documentElement.style.setProperty('--pri2',ST.c2);
 if(ST.stars==='0')document.documentElement.classList.add('nostars');else document.documentElement.classList.remove('nostars');
 const m=document.querySelector('meta[name=theme-color]');if(m)m.content=({light:'#fbf5ee',anime:'#0a0716',tanjiro:'#070d09',jjk:'#05050c'})[th]||'#100c0a';const b=$('#thb');if(b)b.textContent=th=='light'?'🌙':(th=='anime'?'✨':'☀️')}
function toggleTheme(){var t=document.documentElement.dataset.theme;setSet('theme',t=='dark'?'light':(t=='light'?'anime':(t=='anime'?'tanjiro':(t=='tanjiro'?'jjk':'dark'))));applyPrefs();if(window.tab=='settings')VIEWS.settings();else if(window.tab=='money')VIEWS.money()}

/* ---------- أدوات الحركة ---------- */
const VIEWS={},ORDER=['home','study','money','music','more','places','azkar','quiz','mistakes','notes','calc','translate','sched','week','search','grade','settings'];
let switching=false,snap={tab:null,bars:[],counts:[]};const seen=new Set();
function setTxt(el,t){const f=el.firstChild;if(f&&f.nodeType==3){if(f.nodeValue!==t)f.nodeValue=t}else el.textContent=t}
function countTo(el,from,to){if(!el)return;const t0=performance.now();(function f(t){const p=Math.min(1,(t-t0)/900),e=1-Math.pow(1-p,4);el.textContent=Math.round(from+(to-from)*e);if(p<1)requestAnimationFrame(f)})(t0)}
function donut(cv,data){const t0=performance.now();(function f(t){const p=Math.min(1,(t-t0)/1000),e=1-Math.pow(1-p,3);donutDraw(cv,data,e);if(p<1)requestAnimationFrame(f)})(t0)}
function confetti(){const c=document.createElement('canvas');c.style.cssText='position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:50';c.width=innerWidth;c.height=innerHeight;document.body.appendChild(c);const x=c.getContext('2d'),cols=['#3f86e0','#c98a4b','#6fb2f2','#d59a5c','#a05a2c'];
 const P=Array.from({length:130},()=>({x:c.width/2,y:c.height*.45,vx:(Math.random()-.5)*18,vy:-Math.random()*17-4,s:Math.random()*8+4,r:Math.random()*6,vr:(Math.random()-.5)*.4,c:cols[Math.random()*5|0]}));let t=0;
 (function f(){x.clearRect(0,0,c.width,c.height);P.forEach(p=>{p.vy+=.45;p.x+=p.vx;p.y+=p.vy;p.vx*=.99;p.r+=p.vr;x.save();x.translate(p.x,p.y);x.rotate(p.r);x.globalAlpha=Math.max(0,1-t/120);x.fillStyle=p.c;x.fillRect(-p.s/2,-p.s/2,p.s,p.s*.6);x.restore()});if(++t<130)requestAnimationFrame(f);else c.remove()})()}
function choose(msg,opts){return new Promise(res=>{const bg=$('#sbg'),sh=$('#sheet');$('#smsg').textContent=msg;
 $('#sbtns').innerHTML=opts.map((o,i)=>`<button class="btn ${o.c||''}" data-i="${i}">${esc(o.t)}</button>`).join('');bg.classList.add('on');sh.classList.add('on');if(navigator.vibrate)navigator.vibrate(10);
 const done=v=>{bg.classList.remove('on');sh.classList.remove('on');res(v)};
 $('#sbtns').onclick=e=>{const b=e.target.closest('button');if(b)done(opts[+b.dataset.i].v)};bg.onclick=()=>done(null)})}
const ask=(msg,ok='مسح',cls='bad')=>choose(msg,[{t:ok,v:true,c:cls},{t:'إلغاء',v:false,c:'sec'}]).then(Boolean);
async function del(t,id,after){if(!await ask('متأكد إنك عاوز تمسح؟'))return;const el=document.querySelector('[data-k="'+t+id+'"]');if(el){el.style.height=el.offsetHeight+'px';void el.offsetHeight;el.classList.add('out')}await sleep(430);try{await api(t+'/'+id,'DELETE')}catch(e){toast('⚠️ '+e.message)}after()}
function movePill(){const b=document.querySelector('nav button.on'),p=$('.pill');if(!p)return;p.style.opacity=b?1:0;if(!b)return;p.style.width=b.offsetWidth+'px';p.style.transform='translateX('+b.offsetLeft+'px)'}
addEventListener('resize',movePill);
document.addEventListener('pointerdown',e=>{if(document.documentElement.classList.contains('lite'))return;const b=e.target.closest&&e.target.closest('.btn,.opt,.chip,nav button');if(!b)return;const r=b.getBoundingClientRect(),s=document.createElement('span'),d=Math.max(r.width,r.height)*2;s.className='rip';s.style.cssText='width:'+d+'px;height:'+d+'px;left:'+(e.clientX-r.left-d/2)+'px;top:'+(e.clientY-r.top-d/2)+'px';b.appendChild(s);setTimeout(()=>s.remove(),700)});
var __enT=0;
new MutationObserver(muts=>{
 if(muts.every(m=>m.target.id=='pt'))return;
 const v=V(),bars=[...v.querySelectorAll('.bar i')],cnt=[...v.querySelectorAll('[data-count]')],same=!switching&&snap.tab===window.tab;
 const tg=bars.map(b=>b.style.width);let need=false;
 if(same)bars.forEach((b,n)=>{const o=snap.bars[n];if(o!==undefined&&o!==tg[n]){b.style.width=o;need=true}});
 if(need){void v.offsetWidth;bars.forEach((b,n)=>b.style.width=tg[n])}
 cnt.forEach((el,n)=>{const to=+el.dataset.count,from=same&&snap.counts[n]!==undefined?snap.counts[n]:0;if(from!==to){el.textContent=from;countTo(el,from,to)}});
 snap={tab:window.tab,bars:tg,counts:cnt.map(e=>+e.dataset.count)};
 v.querySelectorAll('[data-k]').forEach(e=>{const k=e.dataset.k;if(!switching&&!seen.has(k))e.classList.add('pop');seen.add(k)});
 if(switching){v.classList.add('enter');switching=false}else v.classList.remove('enter');
}).observe(V(),{childList:true,subtree:true});
function go(t){try{localStorage.setItem('fox_tab',t)}catch(e){}
 const prev=ORDER.indexOf(window.tab),nx=ORDER.indexOf(t),first=prev<0;
 window.tab=t;switching=true;
 V().style.setProperty('--dx',(first||nx==prev?0:nx>prev?-16:16)+'px');
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.t==t));movePill();
 if(navigator.vibrate)navigator.vibrate(8);
 swPaint(t);scrollTo(0,0)}

/* ---------- الدخول والتسجيل ---------- */
function showAuth(mode){mode=mode||'login';$('#app').hidden=true;const a=$('#auth');a.hidden=false;const reg=mode=='register';
 a.innerHTML=`<div class="authbox"><div class="alogo">🎓</div><h1 style="font-size:1.6rem;margin:.3rem 0">Føx <span class="amp">&amp;</span> Ğokɛr</h1><small>${reg?'اعمل حساب جديد':'سجّل دخولك علشان تكمل'}</small>
 <form class="card" onsubmit="return doAuth(event,'${mode}')"><div class="grid">
  <input id="au" autocomplete="username" placeholder="اسم المستخدم" maxlength="32" autocapitalize="none" required>
  ${reg?'<input id="ad" placeholder="الاسم الظاهر (اختياري)" maxlength="40">':''}
  <input id="ap" type="password" autocomplete="${reg?'new-password':'current-password'}" placeholder="الباسورد (6 حروف على الأقل)" maxlength="128" required>
  ${reg?'<input id="ap2" type="password" autocomplete="new-password" placeholder="أكّد الباسورد" maxlength="128" required>':''}
  <div id="aerr" class="err"></div>
  <button class="btn" id="asub" type="submit">${reg?'إنشاء الحساب':'دخول'}</button></div></form>
 <button class="btn sec" onclick="showAuth('${reg?'login':'register'}')">${reg?'عندي حساب بالفعل':'حساب جديد'}</button></div>`}
async function doAuth(e,mode){e.preventDefault();const u=val('au'),p=$('#ap').value,err=$('#aerr'),btn=$('#asub');err.textContent='';btn.disabled=true;
 try{if(mode=='register'){if(p!==$('#ap2').value)throw new Error('الباسورد مش متطابق');ME=await api('auth/register','POST',{username:u,password:p,display_name:val('ad')})}
  else ME=await api('auth/login','POST',{username:u,password:p});await bootPrime();await enterApp()}
 catch(x){err.textContent=x.message;btn.disabled=false}return false}
async function enterApp(){ST=await api('settings');applyPrefs();try{_BC={t:Date.now(),me:Object.assign({},ME),st:Object.assign({},ST),data:(_BC&&_BC.data)||JSON.parse(JSON.stringify(_BT||{}))};bcWrite()}catch(e){}$('#auth').hidden=true;$('#auth').innerHTML='';$('#app').hidden=false;$('#hello').textContent='أهلاً '+ME.display_name;window.tab=undefined;seen.clear();snap={tab:null,bars:[],counts:[]};_SWC.d=null;_SWC.pf=0;_SWC.seq=0;swGuard();setTimeout(swPrefetch,900);let _t='home';try{_t=localStorage.getItem('fox_tab')||'home'}catch(e){};if(!VIEWS[_t])_t='study';go(_t)}
async function logout(){if(!await ask('تسجّل خروج؟','خروج'))return;try{await api('auth/logout','POST',{})}catch(e){}swLogout();ME=null;ST={};bcClear();_BC=null;pomoReset();Q.list=[];try{mStop();MU.songs=[];MU.pls=[];MU.plSongs=[];MU.vis=[];MU.open=0;MU.restored=0;MU.liked={}}catch(e){}V().innerHTML='';applyPrefs();showAuth()}

/* ---------- 1) المذاكرة ---------- */
const pomo={mode:'work',left:2700,run:false,end:0};
setInterval(()=>{if(!pomo.run)return;pomo.left=Math.max(0,Math.round((pomo.end-Date.now())/1000));if(pomo.left<=0){beep();pomo.mode=pomo.mode=='work'?'rest':'work';pomo.left=pomo.mode=='work'?2700:600;pomo.run=false;toast(pomo.mode=='work'?'يلا نذاكر 💪':'خد راحة 10 دقايق ☕')}pomoShow()},500);
function pomoShow(){const e=$('#pt');if(!e)return;const tot=pomo.mode=='work'?2700:600;
 setTxt(e,String(Math.floor(pomo.left/60)).padStart(2,'0')+':'+String(pomo.left%60).padStart(2,'0'));
 setTxt($('#pm'),pomo.mode=='work'?'وقت مذاكرة (45 د)':'وقت راحة (10 د)');setTxt($('#pb'),pomo.run?'إيقاف':'ابدأ');
 const r=$('#ring'),off=339.29*(1-pomo.left/tot);
 if(!r.dataset.i){r.style.transition='none';r.style.strokeDashoffset=off;void r.getBoundingClientRect();r.style.transition='';r.dataset.i=1}else r.style.strokeDashoffset=off}
function pomoToggle(){pomo.run=!pomo.run;if(pomo.run)pomo.end=Date.now()+pomo.left*1000;pomoShow()}
function pomoReset(){pomo.run=false;pomo.mode='work';pomo.left=2700;pomoShow()}
const SUBJECTS=['عربي','إنجليزي','تاريخ','جغرافيا','كيمياء','فيزياء','أحياء','رياضة'];
VIEWS.study=async()=>{
 const L=await api('lessons'),EX=await api('exams'),MKX=await api('mistakes');
 const subs=[...new Set(L.map(x=>x.subject))];
 const today=ymd(new Date()),soon=ymd(new Date(Date.now()+2*864e5));
 const due=L.filter(x=>!x.done&&x.due&&x.due<=soon);
 const revDue=L.filter(x=>x.done&&x.nextrev&&x.nextrev<=today);
 const mkDue=MKX.filter(x=>x.due_today);
 const ex=EX.map(e=>({e:e,d:Math.round((new Date(e.at+'T00:00:00')-new Date(today+'T00:00:00'))/864e5)})).filter(x=>x.d>=0).sort((a,b)=>a.d-b.d);
 function readyOf(sub){const ls=L.filter(x=>x.subject===sub),dn=ls.filter(x=>x.done).length,ms=MKX.filter(x=>x.subject===sub);
  const lr=ls.length?dn/ls.length:0,mr=ms.length?ms.filter(x=>+x.box>=2).length/ms.length:null;
  return mr===null?Math.round(lr*100):Math.round(lr*60+mr*40)}
 const dueHtml=due.length?`<div class="alert ${due.some(x=>x.due<today)?'bad':''}">🔔 <b>عليك دروس قريبة:</b><br>${due.map(x=>`• ${esc(x.title)} (${esc(x.subject)}) — ${x.due<today?'متأخر!':x.due==today?'النهاردة':fd(x.due)}`).join('<br>')}</div>`:'';
 const exHtml=`<div class="card"><div class="row"><h3>الامتحانات والجاهزية</h3><small>${ex.length?ex[0].d+' يوم للأقرب':'حدد ميعاد امتحانك'}</small></div>
  ${ex.length?ex.map(x=>`<div class="row" style="margin-top:.6rem"><div class="grow"><b style="font-size:.92rem">${esc(x.e.subject)}</b><div class="mut" style="font-size:.75rem">${fd(x.e.at)} · باقي ${x.d} يوم</div><div class="bar" style="margin:.35rem 0 0"><i style="width:${readyOf(x.e.subject)}%"></i></div></div><div style="text-align:center;min-width:3.2rem"><b style="font-size:1.05rem">${readyOf(x.e.subject)}%</b><div class="mut" style="font-size:.65rem">جاهزية</div></div><button class="x" onclick="del('exams',${x.e.id},VIEWS.study)">✕</button></div><button class="btn sec v36dr" onclick="v36Drill('${esc(x.e.subject)}')">🎯 مراجعة قبل الامتحان</button>`).join(''):'<p class="mut" style="margin:.5rem 0 0">ضيف ميعاد امتحان كل مادة، وأنا أحسبلك جاهزيتك من الدروس اللي خلصتها ومن إتقانك في دفتر الأخطاء.</p>'}
  <div class="grid g2" style="margin-top:.8rem"><input id="exs" list="sl" placeholder="المادة" maxlength="60"><input id="exd" type="date" dir="ltr" lang="en-GB"></div>
  <button class="btn" style="margin-top:.5rem" onclick="addExam()">حفظ ميعاد الامتحان</button></div>`;
 const planItems=[];
 if(revDue.length)planItems.push(`مراجعة ${revDue.length} درس مستحق`);
 if(mkDue.length)planItems.push(`${mkDue.length} سؤال في دفتر أخطائك`);
 const nd=L.filter(x=>!x.done).slice(0,3);
 if(nd.length)planItems.push(`ابدأ ${nd.length} درس جديد: ${nd.map(x=>esc(x.title)).join('، ')}`);
 const planHtml=`<div class="card"><h3>خطة النهاردة</h3>${planItems.length?`<p class="mut" style="margin:.4rem 0 .7rem">${planItems.map(x=>'• '+x).join('<br>')}</p>
  <div class="grid g2"><button class="btn sec" onclick="VIEWS.mistakes()">دفتر أخطائي</button><button class="btn sec" onclick="VIEWS.study()">الدروس</button></div>`:'<p class="mut">مفيش حاجة مستحقة النهاردة — ابدأ درس جديد أو امتحن نفسك.</p>'}</div>`;
 const revHtml=revDue.length?`<div class="card"><h3>مراجعة مستحقة (${revDue.length})</h3>${revDue.map(x=>`<div class="row" style="margin-top:.6rem"><div class="grow"><b style="font-size:.9rem">${esc(x.title)}</b><div class="mut" style="font-size:.72rem">${esc(x.subject)} · مراجعة رقم ${+x.rev||1}</div></div>
   <button class="btn ok" style="width:auto;padding:.45rem .7rem;font-size:.8rem" onclick="revDone(${x.id},1)">راجعتها</button>
   <button class="btn sec" style="width:auto;padding:.45rem .6rem;font-size:.8rem" onclick="revDone(${x.id},0)">بعدين</button></div>`).join('')}</div>`:'';
 const tot=L.length,dn=L.filter(x=>x.done).length,pc=tot?Math.round(dn/tot*100):0;
 const groups=subs.map(s=>{const a=L.filter(x=>x.subject==s),d=a.filter(x=>x.done).length;
  return `<div class="card" data-k="g:${esc(s)}"><div class="row"><h3>${esc(s)}</h3><small>${d}/${a.length} · جاهزية ${readyOf(s)}%</small></div><div class="bar"><i style="width:${d/a.length*100}%"></i></div>
  ${a.map(x=>`<div class="item ${x.done?'done':''}" data-k="lessons${x.id}"><input type="checkbox" ${x.done?'checked':''} onchange="tick(${x.id},this.checked,this)"><div class="grow"><b>${esc(x.title)}</b>${x.nextrev?`<small>مراجعة ${fd(x.nextrev)}</small>`:(x.due?`<small>📅 ${fd(x.due)}</small>`:'')}</div><button class="x" onclick="lessonNote(${x.id})">✎</button><button class="x" onclick="del('lessons',${x.id},VIEWS.study)">✕</button></div>`).join('')}</div>`}).join('');
 V().innerHTML=`${dueHtml}${planHtml}${revHtml}${exHtml}
 <div class="card"><div class="row"><h3>⏱ مؤقت بومودورو</h3><small id="pm"></small></div>
  <div class="ringwrap"><svg viewBox="0 0 120 120"><defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--pri2)"/><stop offset="1" style="stop-color:var(--pri)"/></linearGradient></defs><circle class="rbg" cx="60" cy="60" r="54"/><circle id="ring" class="rfg" style="stroke:url(#rg)" cx="60" cy="60" r="54"/></svg><div class="timer" id="pt"></div></div>
  <div class="grid g2"><button class="btn" id="pb" onclick="pomoToggle()"></button><button class="btn sec" onclick="pomoReset()">↺ إعادة</button></div></div>
 <div class="card"><div class="row"><h3>📈 تقدمك الكلي</h3><b><span data-count="${pc}">${pc}</span>%</b></div><div class="bar"><i style="width:${pc}%"></i></div><small>${dn} درس خلصان من ${tot}</small></div>
 <div class="card"><h3>➕ ضيف درس</h3><div class="grid">
  <input id="ls" list="sl" placeholder="المادة (مثلاً: فيزياء)" maxlength="60"><datalist id="sl">${[...new Set([...SUBJECTS,...subs])].map(s=>`<option value="${esc(s)}">`).join('')}</datalist>
  <input id="lt" placeholder="اسم الدرس" maxlength="200"><div><small style="display:block;color:var(--mut);font-size:.72rem;margin:.1rem 0 .3rem">تاريخ التسليم (اختياري)</small><input id="ld" type="date" dir="ltr" lang="en-GB" style="width:100%;box-sizing:border-box"></div><button class="btn" onclick="addLesson()">حفظ الدرس</button></div></div>
 ${groups||'<div class="empty">لسه مفيش دروس، ضيف أول درس 👆</div>'}`;
 pomoShow()};
function addExam(){const s=val('exs'),d=val('exd');if(!s||!d)return toast('اكتب المادة والتاريخ');add('exams',{subject:s,at:d},()=>{toast('✅ اتحفظ');VIEWS.study()})}
async function revDone(id,ok){const t=ymd(new Date());const l=(await api('lessons')).find(x=>x.id===id)||{};
 let rev=+l.rev||0,next='';
 if(ok){rev=Math.min(rev+1,4);next=ymd(new Date(Date.now()+[3,7,14,30,60][rev-1]*864e5))}
 else{next=ymd(new Date(Date.now()+864e5))}
 try{await api('lessons/'+id,'PUT',{rev:rev,nextrev:next})}catch(e){toast('⚠️ '+e.message)}
 toast(ok?'✅ اتأجلت للمراجعة الجاية':'اتأجلت لبكرة');VIEWS.study()}
async function lessonNote(id){const L=await api('lessons');const l=L.find(x=>x.id===id);if(!l)return;
 const N=await api('notes?lesson='+id);
 V().innerHTML=`<div class="card"><div class="row"><h3>${esc(l.title)}</h3><button class="x" onclick="VIEWS.study()">✕</button></div><small>${esc(l.subject)}</small>
  <div class="grid" style="margin-top:.7rem"><textarea id="lnx" rows="3" maxlength="2000" placeholder="ملاحظة على الدرس ده..."></textarea><button class="btn" onclick="saveLessonNote(${id})">حفظ الملاحظة</button></div></div>
  <div class="card"><h3>ملاحظاتك (${N.length})</h3>${N.length?N.map(n=>`<div class="row" style="margin-top:.6rem"><div class="grow" style="font-size:.9rem;line-height:1.8">${esc(n.text)}</div><button class="x" onclick="delNote(${n.id},${id})">✕</button></div>`).join(''):'<p class="mut">مفيش ملاحظات على الدرس ده لسه.</p>'}</div>`}
async function saveLessonNote(id){const t=($('#lnx').value||'').trim();if(!t)return toast('اكتب الملاحظة الأول');
 try{await api('notes','POST',{text:t,lesson:id});toast('✅ اتحفظت');lessonNote(id)}catch(e){toast('⚠️ '+e.message)}}
async function delNote(nid,lid){try{await api('notes/'+nid,'DELETE')}catch(e){}lessonNote(lid)}
async function tick(id,c,el){const it=el&&el.closest('.item');if(it)it.classList.toggle('done',c);if(navigator.vibrate)navigator.vibrate(c?[12,30,12]:8);
 const nx=c?ymd(new Date(Date.now()+3*864e5)):'';
 try{await Promise.all([api('lessons/'+id,'PUT',{done:c?1:0,rev:c?1:0,nextrev:nx}),sleep(300)])}catch(e){toast('⚠️ '+e.message)}VIEWS.study()}
function addLesson(){const s=val('ls'),t=val('lt');if(!s||!t)return toast('اكتب المادة واسم الدرس');add('lessons',{subject:s,title:t,due:val('ld')},()=>{toast('✅ اتحفظ');VIEWS.study()})}

/* ---------- 2) المصروف ---------- */
const CATS=['أكل','مواصلات','مذاكرة','ترفيه','لبس','أخرى'],COL=['#3f86e0','#c98a4b','#a05a2c','#6fb2f2','#d9b48a','#8fa6a1'];
VIEWS.money=async()=>{
 const E=await api('expenses?days=60'),budget=+ST.budget||0;
 const now=new Date(),today=ymd(now);
 const ws=new Date(now);ws.setDate(now.getDate()-((now.getDay()+1)%7));const wsS=ymd(ws);
 const m30=ymd(new Date(Date.now()-30*864e5));
 const day=E.filter(e=>e.at===today).reduce((a,e)=>a+e.amount,0);
 const week=E.filter(e=>e.at>=wsS).reduce((a,e)=>a+e.amount,0);
 const mon=E.filter(e=>e.at>=m30).reduce((a,e)=>a+e.amount,0);
 const by={};E.filter(e=>e.at>=m30).forEach(e=>by[e.cat]=(by[e.cat]||0)+e.amount);
 const pct=budget?Math.min(100,week/budget*100):0;
 const left=budget?Math.max(0,budget-week):0;
 const WN=['أحد','اثنين','ثلاثاء','أربعاء','خميس','جمعة','سبت'],days=[];let mx7=1;
 for(let di=6;di>=0;di--){const dd=new Date(now);dd.setDate(now.getDate()-di);const kk=ymd(dd);
  const vv=E.filter(e=>e.at===kk).reduce((a,e)=>a+e.amount,0);mx7=Math.max(mx7,vv);days.push({v:vv,w:dd.getDay(),t:kk===today})}
 const warn=budget&&week>=budget?`<div class="alert bad">⚠️ خلصت ميزانية الأسبوع — صرفت ${week.toFixed(0)} من ${budget} ج.</div>`
   :budget&&pct>=80?`<div class="alert">⚠️ قربت تخلص الميزانية (${pct.toFixed(0)}%) — باقي ${left.toFixed(0)} ج بس.</div>`:'';
 V().innerHTML=`${warn}
 <div class="card mhero">
  <small>صرفت النهاردة</small>
  <div class="mbig"><span data-count="${Math.round(day)}">${Math.round(day)}</span><i>ج</i></div>
  <div class="mrow"><span>الأسبوع <b>${Math.round(week)}</b></span><span>الشهر <b>${Math.round(mon)}</b></span>${budget?`<span>باقي <b>${Math.round(left)}</b></span>`:''}</div>
  ${budget?`<div class="bar ${pct>=80?'warn':''}"><i style="width:${pct}%"></i></div>`:''}
  <div class="mbudget"><input id="bd" type="number" inputmode="decimal" min="0" placeholder="ميزانية الأسبوع" value="${budget||''}"><button class="btn sec" style="width:auto" onclick="setBudget()">حفظ</button></div>
 </div>
 <div class="card"><h3>📝 سجل مصروف</h3>
  <div class="mamt"><input id="ea" type="number" inputmode="decimal" step="0.5" min="0" placeholder="0"><span>ج</span></div>
  <div class="mquick">${[5,10,20,50].map(v=>`<button onclick="qaAdd(${v})">+${v}</button>`).join('')}</div>
  <div class="mchips" id="mchips">${CATS.map((c,ix)=>`<button class="mchip${ix===0?' on':''}" data-c="${esc(c)}" onclick="pickCat(this)">${esc(c)}</button>`).join('')}</div>
  <input id="en" placeholder="ملاحظة (اختياري)" maxlength="200">
  <button class="btn" onclick="addExp()">سجّل المصروف</button></div>
 <div class="card"><div class="row"><h3>📊 آخر 7 أيام</h3><small>${Math.round(days.reduce((a,d)=>a+d.v,0))} ج</small></div>
  <div class="hm-chart">${days.map((d,ix)=>`<div class="hc${d.t?' now':''}"><div class="bw"><i style="--h:${Math.max(3,Math.round(d.v/mx7*100))}%;--d:${ix*.06}s"></i></div><span>${WN[d.w]}</span></div>`).join('')}</div></div>
 <div class="card"><h3>📊 فين فلوسك رايحة (30 يوم)</h3>${Object.keys(by).length?`<canvas id="cv" width="300" height="300" style="width:14.5rem"></canvas><div class="legend">${Object.entries(by).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<span><i style="background:${COL[CATS.indexOf(k)]||COL[5]}"></i>${esc(k)}: ${v.toFixed(0)} ج</span>`).join('')}</div>`:'<div class="empty">سجل مصاريفك علشان الرسم يظهر</div>'}</div>
 <div class="card"><h3>📝 آخر العمليات</h3>${E.slice(0,20).map(e=>`<div class="item" data-k="expenses${e.id}"><div class="grow"><b>${esc(e.amount)} ج — ${esc(e.cat)}</b><small>${fd(e.at)} ${esc(e.note)}</small></div><button class="x" onclick="del('expenses',${e.id},VIEWS.money)">✕</button></div>`).join('')||'<div class="empty">مفيش مصاريف لسه</div>'}</div>`;
 if(Object.keys(by).length)donut($('#cv'),Object.entries(by))};
function qaAdd(v){const e=document.getElementById('ea');if(!e)return;e.value=String((+e.value||0)+v)}
function pickCat(b){document.querySelectorAll('#mchips .mchip').forEach(function(x){x.classList.remove('on')});b.classList.add('on')}
function donutDraw(cv,data,prog){const c=cv.getContext('2d'),tot=data.reduce((a,d)=>a+d[1],0),cx=150,cy=150,cs=getComputedStyle(document.documentElement);c.clearRect(0,0,300,300);let a0=-Math.PI/2;
 data.forEach(([k,v])=>{const a1=a0+v/tot*Math.PI*2*prog;c.beginPath();c.moveTo(cx,cy);c.arc(cx,cy,140,a0,a1);c.closePath();c.fillStyle=COL[CATS.indexOf(k)]||COL[5];c.fill();a0=a1});
 c.globalCompositeOperation='destination-out';c.beginPath();c.arc(cx,cy,82,0,7);c.fill();c.globalCompositeOperation='source-over';
 c.fillStyle=cs.getPropertyValue('--tx').trim()||'#fff';c.textAlign='center';c.font='bold 34px '+(getComputedStyle(document.body).fontFamily||'sans-serif');c.fillText(Math.round(tot*prog),cx,cy+6);c.font='16px '+(getComputedStyle(document.body).fontFamily||'sans-serif');c.fillStyle=cs.getPropertyValue('--mut').trim()||'#999';c.fillText('جنيه',cx,cy+30)}
function setBudget(){setSet('budget',Math.max(0,+val('bd')||0));toast('✅ اتحفظت الميزانية');VIEWS.money()}
function addExp(){const a=parseFloat(val('ea'));if(!(a>0))return toast('اكتب مبلغ صحيح');
 const ch=document.querySelector('#mchips .mchip.on'),cat=ch?ch.dataset.c:CATS[0];
 add('expenses',{amount:a,cat:cat,note:val('en'),at:ymd(new Date())},()=>{toast('✅ اتسجل');VIEWS.money()})}

/* ---------- 3) الأماكن ---------- */
const PC=['كافيه','مطعم','خروج','دكتور','سنتر','أخرى'];let P={all:[],f:'الكل',q:''};
VIEWS.places=async()=>{
 P.all=await api('places');
 V().innerHTML=`<div class="card"><h3>📍 أماكنك</h3><input id="pq" placeholder="🔎 دوّر على مكان..." oninput="P.q=this.value;drawPlaces()">
  <div class="chips">${['الكل',...PC].map(c=>`<span class="chip ${c==P.f?'on':''}" onclick="P.f='${c}';VIEWS.places()">${c}</span>`).join('')}</div></div>
  <div id="pl"></div>
  <div class="card"><h3>➕ ضيف مكان</h3><div class="grid">
   <input id="pn" placeholder="اسم المكان" maxlength="100"><div class="grid g2"><select id="pk">${PC.map(c=>`<option>${c}</option>`).join('')}</select>
   <select id="pr">${[5,4,3,2,1].map(n=>`<option value="${n}">${'★'.repeat(n)}</option>`).join('')}</select></div>
   <input id="pp" type="tel" inputmode="tel" placeholder="رقم التليفون (اختياري)" maxlength="30"><input id="pt2" placeholder="ملاحظة / العنوان (اختياري)" maxlength="300">
   <button class="btn" onclick="addPlace()">حفظ المكان</button></div></div>`;
 $('#pq').value=P.q;drawPlaces()};
function drawPlaces(){const q=P.q.toLowerCase();const a=P.all.filter(p=>(P.f=='الكل'||p.cat==P.f)&&(p.name+p.note).toLowerCase().includes(q));
 $('#pl').innerHTML=a.map(p=>`<div class="card" data-k="places${p.id}"><div class="row"><h3 style="margin:0">${esc(p.name)}</h3><button class="x" onclick="del('places',${p.id},VIEWS.places)">✕</button></div>
  <div class="row" style="margin-top:.4rem"><span class="chip">${esc(p.cat)}</span><span class="stars">${'★'.repeat(p.rating)}${'☆'.repeat(5-p.rating)}</span></div>
  ${p.note?`<p class="mut" style="margin:.6rem 0 0">${esc(p.note)}</p>`:''}
  ${p.phone?`<a href="tel:${esc(p.phone)}" style="text-decoration:none"><button class="btn ok" style="margin-top:.6rem">📞 ${esc(p.phone)}</button></a>`:''}</div>`).join('')||'<div class="empty">مفيش أماكن هنا لسه، ضيف أول مكان 👇</div>'}
function addPlace(){const n=val('pn');if(!n)return toast('اكتب اسم المكان');add('places',{name:n,cat:val('pk'),rating:+val('pr'),phone:val('pp'),note:val('pt2')},()=>{toast('✅ اتضاف');VIEWS.places()})}

/* ---------- 4) الأذكار ---------- */
const AZC=[
 {t:'الحماية',n:3,x:'بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ وَهُوَ السَّمِيعُ الْعَلِيمُ'},
 {t:'الرضا',n:3,x:'رَضِيتُ بِاللَّهِ رَبًّا، وَبِالْإِسْلَامِ دِينًا، وَبِمُحَمَّدٍ صَلَّى اللَّهُ عَلَيْهِ وَسَلَّمَ نَبِيًّا'},
 {t:'العافية',n:3,x:'اللَّهُمَّ عَافِنِي فِي بَدَنِي، اللَّهُمَّ عَافِنِي فِي سَمْعِي، اللَّهُمَّ عَافِنِي فِي بَصَرِي، لَا إِلَٰهَ إِلَّا أَنْتَ'},
 {t:'الاستغاثة',n:1,x:'يَا حَيُّ يَا قَيُّومُ بِرَحْمَتِكَ أَسْتَغِيثُ، أَصْلِحْ لِي شَأْنِي كُلَّهُ، وَلَا تَكِلْنِي إِلَىٰ نَفْسِي طَرْفَةَ عَيْنٍ'},
 {t:'التهليل',n:10,x:'لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ'},
 {t:'التسبيح',n:100,x:'سُبْحَانَ اللَّهِ وَبِحَمْدِهِ'},
 {t:'الاستغفار',n:100,x:'أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ'},
 {t:'الصلاة على النبي',n:10,x:'اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَىٰ نَبِيِّنَا مُحَمَّدٍ'}];
const AZM=[{t:'ذكر الصباح',n:1,x:'أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ، لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ'},
 {t:'اللهم بك أصبحنا',n:1,x:'اللَّهُمَّ بِكَ أَصْبَحْنَا، وَبِكَ أَمْسَيْنَا، وَبِكَ نَحْيَا، وَبِكَ نَمُوتُ، وَإِلَيْكَ النُّشُورُ'}];
const AZE=[{t:'ذكر المساء',n:1,x:'أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ، لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ'},
 {t:'اللهم بك أمسينا',n:1,x:'اللَّهُمَّ بِكَ أَمْسَيْنَا، وَبِكَ أَصْبَحْنَا، وَبِكَ نَحْيَا، وَبِكَ نَمُوتُ، وَإِلَيْكَ الْمَصِيرُ'}];
let azTab='m',AZP={},TS={n:0,total:0,target:33};
const azList=t=>t=='m'?[...AZM,...AZC]:[...AZE,...AZC];
const azKey=()=>`az_${ymd(new Date())}_${azTab}`;
VIEWS.azkar=()=>{if(!QD&&azTab=='q')loadQuranFiles();try{AZP=JSON.parse(ST[azKey()]||'{}')}catch(e){AZP={}}try{TS=Object.assign({n:0,total:0,target:33},JSON.parse(ST.tasbih||'{}'))}catch(e){}drawAz()};
function drawAz(){
 const tabs=[['m','🌅 الصباح'],['e','🌙 المساء'],['t','📿 سبحة'],['q','📖 قرآن']];let body='';
 if(azTab=='m'||azTab=='e'){const L=azList(azTab),dn=L.filter((a,i)=>(AZP[i]||0)>=a.n).length;
  body=`<div class="card"><div class="row"><h3>${azTab=='m'?'أذكار الصباح':'أذكار المساء'}</h3><small id="azc">${dn}/${L.length}</small></div><div class="bar"><i id="azb" style="width:${dn/L.length*100}%"></i></div></div>`+
  L.map((a,i)=>{const c=AZP[i]||0;return `<div class="az ${c>=a.n?'done':''}" data-i="${i}"><b>${esc(a.t)}</b><p>${a.x}</p><button class="btn ${c>=a.n?'ok':''}" onclick="azTap(${i})">${c>=a.n?'✓ تم':'اضغط'} (${c}/${a.n})</button></div>`}).join('')}
 else if(azTab=='q')body=quranBody();
 else body=`<div class="card" style="text-align:center"><h3>السبحة الإلكترونية</h3><div class="tw"><svg viewBox="0 0 120 120"><defs><linearGradient id="rg2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--pri2)"/><stop offset="1" style="stop-color:var(--ok)"/></linearGradient></defs><circle class="rbg" cx="60" cy="60" r="56" style="stroke-width:3"/><circle id="tr" class="rfg" cx="60" cy="60" r="56" style="stroke:url(#rg2);stroke-width:3;stroke-dasharray:351.86;stroke-dashoffset:${351.86*(1-TS.n/TS.target)}"/></svg><div class="big" onclick="tsTap(event)">${TS.n}<small>الهدف ${TS.target}</small></div></div>
  <div class="mut">إجمالي تسبيحاتك: <b id="tst" style="color:var(--tx)">${TS.total}</b></div>
  <div class="chips" style="justify-content:center;margin-top:.5rem">${[33,100,1000].map(n=>`<span class="chip ${TS.target==n?'on':''}" onclick="TS.target=${n};tsSave();drawAz()">${n}</span>`).join('')}</div>
  <button class="btn sec" onclick="TS.n=0;tsSave();drawAz()">↺ تصفير العداد</button></div>`;
 V().innerHTML=`<div class="chips">${tabs.map(([k,n])=>`<span class="chip ${azTab==k?'on':''}" onclick="azTab='${k}';VIEWS.azkar()">${n}</span>`).join('')}</div>`+body}
function azTap(i){const a=azList(azTab)[i];if((AZP[i]||0)>=a.n)return;AZP[i]=(AZP[i]||0)+1;if(navigator.vibrate)navigator.vibrate(15);if(AZP[i]>=a.n)toast('✅ تقبل الله');
 setSetSoon(azKey(),JSON.stringify(AZP));azPatch()}
function azPatch(){const L=azList(azTab);let dn=0;
 document.querySelectorAll('.az').forEach(el=>{const i=+el.dataset.i,a=L[i],c=AZP[i]||0,d=c>=a.n,was=el.classList.contains('done'),b=el.querySelector('button');if(d)dn++;
  el.classList.toggle('done',d);b.classList.toggle('ok',d);setTxt(b,(d?'✓ تم':'اضغط')+' ('+c+'/'+a.n+')');
  if(d&&!was){el.classList.remove('bump');void el.offsetWidth;el.classList.add('bump')}});
 const h=$('#azc'),bar=$('#azb');if(h)setTxt(h,dn+'/'+L.length);if(bar)bar.style.width=(dn/L.length*100)+'%'}
function bumpBig(ev){const b=$('.big');if(b){b.classList.remove('bump');void b.offsetWidth;b.classList.add('bump')}
 if(ev&&ev.clientX!==undefined){const s=document.createElement('span');s.className='fl';s.textContent='+1';s.style.left=(ev.clientX-10)+'px';s.style.top=(ev.clientY-24)+'px';document.body.appendChild(s);setTimeout(()=>s.remove(),800)}}
function tsTap(ev){TS.n++;TS.total++;bumpBig(ev);if(navigator.vibrate)navigator.vibrate(TS.n%TS.target==0?[80,50,80]:12);
 if(TS.n>=TS.target){toast('ما شاء الله ✨ كملت '+TS.target);confetti();TS.n=0}
 tsSave();const b=$('.big');if(b)b.firstChild.textContent=TS.n;const rg=$('#tr');if(rg)rg.style.strokeDashoffset=351.86*(1-TS.n/TS.target);const m=$('#tst');if(m)m.textContent=TS.total}
function tsSave(){setSetSoon('tasbih',JSON.stringify(TS))}

/* ---------- 5) الكويز ---------- */
let Q={all:[],list:[],i:0,score:0,correct:0,done:false,cur:null};
function revKey(q){return q&&q.id?('i'+q.id):('h'+Math.abs((function(t){var h=0;for(var i=0;i<t.length;i++)h=(h*31+t.charCodeAt(i))|0;return h})(String(q&&q.q||'')) ))}
function revLoad(){try{var r=ST.rev?JSON.parse(ST.rev):{};return (r&&typeof r==='object')?r:{}}catch(e){return {}}}
function revSave(r){try{ST.rev=JSON.stringify(r);api('settings','POST',{k:'rev',v:ST.rev}).catch(function(){})}catch(e){}}
function revDue(r){var t=ymd(new Date()),n=0;for(var k in r){if((r[k].d||'')<=t)n++}return n}
function revMiss(r,q){var k=revKey(q),e=r[k]||{s:0};e.s=0;e.d=ymd(new Date(Date.now()+864e5));r[k]=e}
function revHit(r,q){var k=revKey(q),e=r[k];if(!e)return;e.s=(e.s||0)+1;if(e.s>=3){delete r[k];return}var iv=[1,3,7];e.d=ymd(new Date(Date.now()+iv[Math.min(e.s,2)]*864e5));r[k]=e}
VIEWS.quiz=async()=>{
 const [all,sc]=await Promise.all([api('quiz_q'),api('scores')]);Q.all=all;const subs=[...new Set(all.map(x=>x.subject))];
 const _rv=revLoad(),_due=revDue(_rv);
 V().innerHTML=`<div class="card"><h3>📝 مراجعة أخطائي</h3>
  <p class="mut">${_due?(_due==1?'عندك سؤال واحد مستحق النهاردة':_due==2?'عندك سؤالين مستحقين النهاردة':'عندك '+_due+' أسئلة مستحقة النهاردة'):'مفيش أسئلة مستحقة — اللي تغلط فيه هييجي هنا لوحده'}</p>
  <button class="btn ${_due?'':'sec'}" ${_due?'':'disabled'} onclick="startReview()">ابدأ المراجعة${_due?' ('+_due+')':''}</button></div>
  <div class="card"><h3>🏆 تحدي الكويز</h3><div class="grid">
  <select id="qs"><option value="">كل المواد (${all.length} سؤال)</option>${subs.map(s=>`<option>${esc(s)}</option>`).join('')}</select>
  <button class="btn" onclick="startQuiz()">▶ ابدأ (10 أسئلة)</button></div></div>
  <div class="card"><h3>🥇 لوحة الصدارة</h3>${sc.map((s,i)=>`<div class="item" data-k="scores${s.id}"><b style="width:1.8rem">${['🥇','🥈','🥉'][i]||i+1}</b><div class="grow"><b>${esc(s.player)}${s.mine?' (أنت)':''}</b><small>${s.correct}/${s.total} صح • ${fd(s.at)}</small></div><b>${s.score}</b></div>`).join('')||'<div class="empty">كن أول واحد على اللوحة!</div>'}</div>
  <div class="card"><h3>➕ ضيف سؤال جديد</h3><div class="grid">
   <input id="nsub" list="nsl" placeholder="المادة" maxlength="60"><datalist id="nsl">${[...new Set([...SUBJECTS,...subs])].map(s=>`<option value="${esc(s)}">`).join('')}</datalist>
   <input id="nq" placeholder="نص السؤال" maxlength="300"><input id="na" placeholder="الإجابة الصحيحة ✅" maxlength="150"><input id="nb" placeholder="اختيار خاطئ 1" maxlength="150"><input id="nc" placeholder="اختيار خاطئ 2" maxlength="150"><input id="nd" placeholder="اختيار خاطئ 3" maxlength="150">
   <select id="nl"><option value="1">سهل (10 نقط)</option><option value="2">متوسط (20)</option><option value="3">صعب (30)</option></select>
   <button class="btn" onclick="addQ()">حفظ السؤال</button></div></div>`};
function startQuiz(){const s=val('qs'),pool=shuffle(Q.all.filter(x=>!s||x.subject==s)).slice(0,10);if(!pool.length)return toast('مفيش أسئلة في المادة دي');
 Object.assign(Q,{list:pool,i:0,score:0,correct:0,rev:false});showQ()}
function startReview(){const r=revLoad(),t=ymd(new Date()),ids=Object.keys(r).filter(function(k){return (r[k].d||'')<=t});
 const pool=Q.all.filter(function(q){return ids.indexOf(revKey(q))>=0});
 if(!pool.length)return toast('مفيش مراجعة النهاردة');
 Object.assign(Q,{list:shuffle(pool).slice(0,15),i:0,score:0,correct:0,rev:true});showQ()}
function showQ(){const q=Q.list[Q.i];Q.cur=q;Q.done=false;const o=shuffle([q.a,q.b,q.c,q.d].map((t,k)=>({t,k})));
 V().innerHTML=`<div class="card slide"><div class="row"><small>سؤال ${Q.i+1}/${Q.list.length} • ${esc(q.subject)}</small><b>⭐ <span id="qsc">${Q.score}</span></b></div><div class="bar"><i style="width:${Q.i/Q.list.length*100}%"></i></div>
  <div class="q">${esc(q.q)}</div>${o.map(x=>`<button class="opt" data-k2="${x.k}" onclick="pick(${x.k})">${esc(x.t)}</button>`).join('')}<div id="nx"></div></div>`}
function pick(k){if(Q.done)return;Q.done=true;const q=Q.cur,ok=k==q.correct;
 document.querySelectorAll('.opt').forEach(b=>{const kk=+b.dataset.k2;if(kk==q.correct)b.classList.add('right');else if(kk==k)b.classList.add('wrong')});
 if(ok){Q.score+=q.level*10;Q.correct++;countTo($('#qsc'),Q.score-q.level*10,Q.score);if(navigator.vibrate)navigator.vibrate(30)}else if(navigator.vibrate)navigator.vibrate([60,40,60]);
 try{var _r=revLoad();if(ok&&Q.rev)revHit(_r,q);else if(!ok)revMiss(_r,q);else if(ok)revHit(_r,q);revSave(_r)}catch(e){}
 const last=Q.i>=Q.list.length-1;$('#nx').innerHTML=`<button class="btn" style="margin-top:.8rem" onclick="${last?'endQuiz()':'Q.i++;showQ()'}">${last?'🏁 النتيجة':'التالي ◀'}</button>`}
async function endQuiz(){try{await api('scores','POST',{score:Q.score,correct:Q.correct,total:Q.list.length})}catch(e){toast('⚠️ '+e.message)}
 const p=Q.correct/Q.list.length;if(p>=.5)setTimeout(confetti,350);
 V().innerHTML=`<div class="card slide" style="text-align:center"><div style="font-size:3.8rem;animation:bounceIn 1s var(--spring) both">${p>=.8?'🏆':p>=.5?'👏':'💪'}</div><h2>${p>=.8?'ممتاز!':p>=.5?'كويس جداً':'كمّل مذاكرة وجرب تاني'}</h2>
  <div class="kpi"><span data-count="${Q.score}">${Q.score}</span> نقطة</div><p class="mut">${Q.correct} إجابة صح من ${Q.list.length}</p><button class="btn" onclick="VIEWS.quiz()">🏠 الرئيسية</button></div>`}
function addQ(){const f=['nsub','nq','na','nb','nc','nd'].map(val);if(f.some(x=>!x))return toast('كمّل كل الحقول');
 const opts=shuffle([f[2],f[3],f[4],f[5]]);add('quiz_q',{subject:f[0],q:f[1],a:opts[0],b:opts[1],c:opts[2],d:opts[3],correct:opts.indexOf(f[2]),level:+val('nl')},()=>{toast('✅ اتضاف السؤال');VIEWS.quiz()})}

/* ---------- 6) ملاحظاتي ---------- */
let NQ='',NQT=null;
const fdt=s=>{const m=String(s||'').match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/);
 return m?(+m[3])+'/'+(+m[2])+'/'+m[1]+' • '+m[4]+':'+m[5]:esc(s)};
const noteRows=L=>L.map(n=>`<div class="item" data-k="notes${n.id}"><div class="grow"><b style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(n.text)}</b><small>📅 ${fdt(n.created)}</small></div><button class="x" onclick="del('notes',${n.id},VIEWS.notes)">✕</button></div>`).join('')||`<div class="empty">${NQ?'مفيش ملاحظة فيها «'+esc(NQ)+'»':'لسه مفيش ملاحظات، اكتب أول واحدة 👆'}</div>`;
const noteUrl=()=>'notes'+(NQ?'?q='+encodeURIComponent(NQ):'');
/* ---------- دفتر أخطائي (تكرار متباعد) ---------- */
var MK={all:[],due:[],mode:'',list:[],i:0,score:0};
function mkSubs(a){const by={};a.forEach(x=>{const s=x.subject||'غير محدد';by[s]=by[s]||[0,0];by[s][1]++;if(+x.box>=2)by[s][0]++});
 return Object.keys(by).map(k=>[k,by[k]]).sort((x,y)=>(x[1][0]/x[1][1])-(y[1][0]/y[1][1]))}
VIEWS.mistakes=async()=>{
 MK.all=await api('mistakes');
 MK.due=MK.all.filter(x=>x.due_today);
 const pct=MK.all.length?Math.round(MK.all.filter(x=>+x.box>=2).length/MK.all.length*100):0;
 const subs=mkSubs(MK.all);
 V().innerHTML=`<div class="card"><h3>دفتر أخطائي</h3>
  <p class="mut" style="margin:.2rem 0 .8rem">كل غلطة بتتسجل هنا وبترجعلك بعد يوم، ٣ أيام، أسبوع، أسبوعين، شهر — لحد ما تتقنها.</p>
  <div class="row"><span class="chip">${pct}% إتقان</span><span class="chip">${MK.all.length} سؤال</span><span class="chip">${MK.due.length} مستحق النهاردة</span></div>
  <button class="btn" style="margin-top:.8rem" onclick="mkStart(0)">امتحن نفسي — ١٠ أسئلة</button>
  ${MK.due.length?`<button class="btn sec" style="margin-top:.5rem" onclick="mkStart(1)">راجع المستحق (${MK.due.length})</button>`:''}</div>
  ${subs.length?`<div class="card"><h3>إتقانك في كل مادة</h3>${subs.map(([k,v])=>{const p=Math.round(v[0]/v[1]*100);
   return `<div class="row" style="margin-top:.6rem"><span>${esc(k)}</span><span class="mut">${v[0]}/${v[1]}</span></div><div class="bar"><i style="width:${p}%"></i></div>`}).join('')}
   <p class="mut" style="margin:.8rem 0 0">أضعف مادة عندك: <b>${esc(subs[0][0])}</b> — ابدأ بيها.</p></div>`:''}
  ${MK.all.length?`<div class="card"><h3>أسئلتك (${MK.all.length})</h3>${MK.all.slice(0,40).map(x=>`<div class="row" style="margin-top:.7rem"><div class="grow"><b style="font-size:.88rem">${esc(String(x.q).slice(0,70))}</b><div class="mut" style="font-size:.75rem">${esc(x.subject||'')} · ${x.due_today?'مستحق دلوقتي':'بعد '+esc(x.due)}</div></div><button class="x" onclick="mkDel(${x.id})">✕</button></div>`).join('')}</div>`:'<div class="card empty">لسه مفيش أخطاء مسجلة — امتحن نفسك وابدأ.</div>'}`;
};
async function mkStart(rev){
 if(rev){MK.mode='r';MK.list=MK.due.slice()}
 else{MK.mode='t';const all=await api('quiz_q');MK.list=shuffle(all).slice(0,10)}
 if(!MK.list.length)return toast('مفيش أسئلة');
 MK.i=0;MK.score=0;mkAsk();
}
function mkAsk(){
 const q=MK.list[MK.i];if(!q)return mkEnd();
 const opts=[q.a,q.b,q.c,q.d];
 V().innerHTML=`<div class="card"><div class="row"><span class="chip">${esc(q.subject||'')}</span><span class="mut">${MK.i+1} / ${MK.list.length}</span></div>
  <h3 style="margin:.7rem 0;line-height:1.8">${esc(q.q)}</h3><div id="mko">${opts.map((t,i)=>`<button class="btn sec" style="margin-top:.45rem;text-align:right" onclick="mkPick(${i})">${'أبجد'[i]}) ${esc(t)}</button>`).join('')}</div><div id="mkf"></div></div>`;
}
async function mkPick(i){
 const q=MK.list[MK.i],corr=+q.correct||0,ok=i===corr,box=$('#mko');
 [...box.children].forEach((b,n)=>{b.disabled=true;if(n===corr)b.classList.add('ok');if(n===i&&!ok)b.classList.add('bad')});
 try{
  if(MK.mode==='t'){if(!ok)await api('mistakes/add','POST',{qid:q.id||0,subject:q.subject,q:q.q,a:q.a,b:q.b,c:q.c,d:q.d,correct:corr})}
  else{await api('mistakes/answer','POST',{id:q.id,ok:ok?1:0})}
 }catch(e){}
 if(ok)MK.score++;
 $('#mkf').innerHTML=`<div class="card" style="margin-top:.6rem"><b>${ok?'صح':'غلط — الصح: '+esc('أبجد'[corr])+') '+esc([q.a,q.b,q.c,q.d][corr])}</b>${(!ok&&MK.mode==='t')?'<div class="mut" style="margin-top:.3rem">اتضاف لدفتر أخطائك</div>':''}<button class="btn" style="margin-top:.6rem" onclick="mkNext()">${MK.i+1<MK.list.length?'السؤال اللي بعده':'خلصت'}</button></div>`;
}
function mkNext(){MK.i++;if(MK.i>=MK.list.length)mkEnd();else mkAsk()}
function mkEnd(){V().innerHTML=`<div class="card"><h3>خلصت — ${MK.score} من ${MK.list.length}</h3><p class="mut">${MK.mode==='t'?'اللي غلطت فيه بقى في دفترك.':'اللي جاوبته صح اتأجل لمرة جاية بعد مدة أطول.'}</p><button class="btn" onclick="VIEWS.mistakes()">رجوع للدفتر</button></div>`}
async function mkDel(id){if(!await ask('تمسح السؤال من الدفتر؟'))return;try{await api('mistakes/'+id,'DELETE')}catch(e){}VIEWS.mistakes()}

VIEWS.notes=async()=>{
 const L=await api(noteUrl());
 V().innerHTML=`<div class="card"><h3>📝 ملاحظاتي</h3><div class="grid">
  <textarea id="ntx" rows="3" maxlength="2000" placeholder="اكتب ملاحظتك هنا..."></textarea>
  <button class="btn" onclick="addNote()">💾 حفظ الملاحظة</button></div></div>
 <div class="card"><div class="row"><h3>📒 كل الملاحظات</h3><small id="ncount">${L.length} ملاحظة</small></div>
  <input id="nsearch" placeholder="🔎 دوّر في الملاحظات..." value="${esc(NQ)}" oninput="noteSearch(this.value)">
  <div id="nlist">${noteRows(L)}</div></div>`};
function noteSearch(v){NQ=v;clearTimeout(NQT);NQT=setTimeout(async()=>{
 try{const L=await api(noteUrl()),b=$('#nlist');if(!b)return;b.innerHTML=noteRows(L);
  const c=$('#ncount');if(c)c.textContent=L.length+' ملاحظة'}catch(e){toast('⚠️ '+e.message)}},300)}
async function addNote(){const t=($('#ntx').value||'').trim();if(!t)return toast('اكتب الملاحظة الأول');
 try{await api('notes','POST',{text:t});NQ='';toast('✅ اتحفظت');VIEWS.notes()}catch(e){toast('⚠️ '+e.message)}}

/* ---------- 8) موسيقى (شكل Spotify) ---------- */
const MU={songs:[],pls:[],plSongs:[],vis:[],liked:{},cur:null,q:[],qi:-1,sh:0,rp:0,open:0,f:0,query:'',au:null,mini:null,full:null,pend:0,drag:0,restored:0,ls:0,lsT:0,eqOpen:0,eq:{b:0,m:0,t:0,g:1,p:'flat'},eqT:0};
const MICO={
 play:'<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>',
 pause:'<svg viewBox="0 0 24 24"><path d="M6 5h4v14H6zm8 0h4v14h-4z"/></svg>',
 heart:'<svg viewBox="0 0 24 24"><path d="M12 21l-1.5-1.3C5.4 15.1 2 12 2 8.5 2 5.4 4.4 3 7.5 3c1.7 0 3.4.8 4.5 2.1C13.1 3.8 14.8 3 16.5 3 19.6 3 22 5.4 22 8.5c0 3.5-3.4 6.6-8.5 11.2zm0-2.7c4.6-4.1 7.5-6.8 7.5-9.8C19.5 6.8 18 5.5 16.5 5.5c-1.4 0-2.8.9-3.3 2.1h-2.4C10.3 6.4 8.9 5.5 7.5 5.5 6 5.5 4.5 6.8 4.5 8.5c0 3 2.9 5.7 7.5 9.8z"/></svg>',
 heartOn:'<svg viewBox="0 0 24 24"><path d="M12 21l-1.5-1.3C5.4 15.1 2 12 2 8.5 2 5.4 4.4 3 7.5 3c1.7 0 3.4.8 4.5 2.1C13.1 3.8 14.8 3 16.5 3 19.6 3 22 5.4 22 8.5c0 3.5-3.4 6.6-8.5 11.2z"/></svg>',
 next:'<svg viewBox="0 0 24 24"><path d="M16 6h2v12h-2zM6 18V6l8.5 6z"/></svg>',
 prev:'<svg viewBox="0 0 24 24"><path d="M6 6h2v12H6zm3.5 6L18 6v12z"/></svg>',
 shuf:'<svg viewBox="0 0 24 24"><path d="M17 3l4 4-4 4V8h-2.6l-3.1 4.4L14.4 17H17v-3l4 4-4 4v-3h-3.6l-3.9-5.5L6.6 17H3v-2h2.6l3.3-4.7L5.6 7H3V5h3.6l3.9 5.5L13.6 6H17z"/></svg>',
 rep:'<svg viewBox="0 0 24 24"><path d="M7 7h10v3l4-4-4-4v3H5v6h2zm10 10H7v-3l-4 4 4 4v-3h12v-6h-2z"/></svg>',
 rep1:'<svg viewBox="0 0 24 24"><path d="M7 7h10v3l4-4-4-4v3H5v6h2zm10 10H7v-3l-4 4 4 4v-3h12v-6h-2z"/><circle cx="12" cy="12" r="2"/></svg>',
 dots:'<svg viewBox="0 0 24 24"><path d="M6 12a2 2 0 104 0 2 2 0 10-4 0zm5 0a2 2 0 104 0 2 2 0 10-4 0zm5 0a2 2 0 104 0 2 2 0 10-4 0z"/></svg>',
 minus:'<svg viewBox="0 0 24 24"><path d="M5 11h14v2H5z"/></svg>',
 trash:'<svg viewBox="0 0 24 24"><path d="M6 19a2 2 0 002 2h8a2 2 0 002-2V7H6zM19 4h-3.5l-1-1h-5l-1 1H5v2h14z"/></svg>',
 down:'<svg viewBox="0 0 24 24"><path d="M7 10l5 5 5-5z"/></svg>',
 back:'<svg viewBox="0 0 24 24"><path d="M9.4 6.4L14.9 12l-5.5 5.6L8 16.2 12.1 12 8 7.8z"/></svg>',
 search:'<svg viewBox="0 0 24 24"><path d="M10.5 3a7.5 7.5 0 015.9 12.1l4.3 4.3-1.4 1.4-4.3-4.3A7.5 7.5 0 1110.5 3zm0 2a5.5 5.5 0 100 11 5.5 5.5 0 000-11z"/></svg>',
 stop:'<svg viewBox="0 0 24 24"><path d="M19 6.4L17.6 5 12 10.6 6.4 5 5 6.4 10.6 12 5 17.6 6.4 19 12 13.4 17.6 19 19 17.6 13.4 12z"/></svg>',
 eq:'<svg viewBox="0 0 24 24"><path d="M3 17v2h6v-2H3zM3 5v2h10V5H3zm10 16v-2h8v-2h-8v-2h-2v6h2zM7 9v2H3v2h4v2h2V9H7zm14 4v-2H11v2h10zm-6-4h2V7h4V5h-4V3h-2v6z"/></svg>'
};
const mSize=b=>{b=+b||0;return b>=1048576?(b/1048576).toFixed(1)+' م.ب':Math.max(1,Math.round(b/1024))+' ك.ب'};
const mClk=s=>{s=Math.max(0,Math.floor(s||0));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
const mHue=t=>{const s=String(t||'♪');let h=0;for(let i=0;i<s.length;i++)h=(h*31+s.charCodeAt(i))%360;return h<150?24+h%18:206+h%22};
const mGrad=t=>{const h=mHue(t);return 'linear-gradient(135deg,hsl('+h+',52%,40%),hsl('+((h+18)%360)+',58%,24%))'};
const mFirst=t=>String(t||'').trim().charAt(0)||'♪';

function mArt(s,lazy){return esc(mFirst(s.title))+'<img alt="" '+(lazy?'loading="lazy" ':'')+'src="/api/music/cover/'+Number(s.id)+'" onerror="this.hidden=true">'}
function mArtSet(el,s){if(el.dataset.song!=s.id){el.dataset.song=s.id;el.innerHTML=mArt(s,false)}}
const mVizHTML=id=>'<canvas class="spviz" id="'+id+'" width="400" height="72" aria-hidden="true"'+(id=='spListViz'?' hidden':'')+'></canvas>';
let mVizRAF=0;
function mViz(){
 if(mVizRAF)return;
 {const _p=!!(MU.au&&!MU.au.paused),_n=performance.now();if(_p&&_n-(mViz.t||0)<32){mVizRAF=requestAnimationFrame(function(){mVizRAF=0;mViz()});return}mViz.t=_n}
 const cv=$('#spViz'), ls=$('#spListViz');
 const list=[cv&&MU.full.classList.contains('open')?cv:null,ls&&!ls.hidden?ls:null].filter(Boolean);
 if(!list.length)return;
 const a=MU.au,play=!!(a&&!a.paused&&!a.ended),real=!!(play&&MEA&&MEA.an);
 let lv=0;if(real){MEA.an.getByteFrequencyData(MEA.bins);MEA.an.getByteTimeDomainData(MEA.td);let z=0;for(let q=0;q<MEA.td.length;q+=4){const d=(MEA.td[q]-128)/128;z+=d*d}lv=Math.min(1,Math.sqrt(z/(MEA.td.length/4))*4.2)}if(MEA)MEA.lvl=Math.max(lv,(MEA.lvl||0)*.82);
 if(play&&MEA&&MEA.an&&MEA.ctx&&MEA.ctx.state==='running'&&a.currentTime>.2){if(lv>.002){MEA.seen=1;MEA.z0=0}else if(!MEA.seen){var z=MEA.z0||0;if(!z)MEA.z0=Date.now();else if(Date.now()-z>5000){MU.na=1;try{mNative()}catch(e){}return}}}const lt=document.documentElement.dataset.theme=='light',t=Date.now()/1000;
 for(const c of list){
  const d=c.getContext('2d');if(!d)continue;
  c.vt=(c.vt||0)+(play?.9:.25);
  const gr=d.createLinearGradient(0,0,400,0);
  for(let k=0;k<=6;k++)gr.addColorStop(k/6,'hsl('+(((c.vt+k*57)%360+360)%360)+',88%,'+(lt?50:62)+'%)');
  d.clearRect(0,0,400,72);d.fillStyle=gr;
  for(let i=0;i<32;i++){
   let v=0;
   if(real){const lo=Math.floor(2*1.19**i),hi=Math.max(lo+1,Math.floor(2*1.19**(i+1)));
    for(let j=lo;j<hi;j++)v=Math.max(v,MEA.bins[j]||0)}
   else if(play){v=120+72*Math.sin(t*2.1+i*.62)+44*Math.sin(t*1.13+i*1.71)+20*Math.sin(t*3.7+i*.29);
    v=v<0?0:v>255?255:v}
   else v=66+34*Math.sin(i*.55)+14*Math.sin(i*1.4)
   const h=3+(real?v/255*(.35+.65*(MEA?MEA.lvl:0)):v/255)*58;
   d.globalAlpha=.35+v/255*.65;d.fillRect(10+i*12,64-h,8,h);
  }
 }
 if(play)mVizRAF=requestAnimationFrame(function(){mVizRAF=0;mViz()});
}
function mMakeAudio(){
 const a=document.createElement('audio');a.id='mau';a.preload='metadata';a.style.display='none';
 a.addEventListener('timeupdate',mTick);
 a.addEventListener('loadedmetadata',mMeta);
 a.addEventListener('ended',mEnded);
 a.addEventListener('play',mBtn);
 a.addEventListener('pause',mBtn);
 a.addEventListener('error',function(){toast('⚠️ الملف مش بيتشغل')});
 document.body.appendChild(a);MU.au=a;return a}
function mInit(){
 if(MU.au)return MU.au;
 const a=mMakeAudio();
 const m=document.createElement('div');m.id='spmini';
 m.innerHTML='<div class="spart" id="spmiArt" onclick="mOpenFull(1)"></div>'
  +'<div class="spmeta" onclick="mOpenFull(1)"><span class="spt" id="spmiT">—</span><span class="sps" id="spmiS"></span></div>'
  +'<button class="spb" id="spmiLike" onclick="mLikeCur()" aria-label="المفضلة">'+MICO.heart+'</button>'
  +'<button class="spb" id="spmiPlay" onclick="mToggle()" aria-label="تشغيل">'+MICO.play+'</button>'
  +'<div class="spbar"><i id="spmiBar"></i></div>';
 document.body.appendChild(m);MU.mini=m;
 const f=document.createElement('div');f.id='spfull';
 f.innerHTML='<div class="spftop">'
  +'<button class="spb" onclick="mOpenFull(0)" aria-label="تصغير">'+MICO.down+'</button>'
  +'<span>قيد التشغيل</span>'
  +'<button class="spb" onclick="mStop()" aria-label="إغلاق">'+MICO.stop+'</button></div>'
  +'<div class="spfbody"><div id="spfCover"></div></div>'+mVizHTML('spViz')
  +'<div class="spftitle"><div class="grow" style="min-width:0"><h2 id="spfT"></h2><span class="sps" id="spfS"></span></div>'
  +'<button class="spb" id="spfLike" onclick="mLikeCur()" aria-label="المفضلة">'+MICO.heart+'</button></div>'
  +'<input type="range" id="spfSeek" min="0" max="1000" value="0" aria-label="الموضع" oninput="mSeekDrag(this.value)" onchange="mSeek(this.value)">'
  +'<div class="spftimes"><small id="spfC0">0:00</small><small id="spfC1">0:00</small></div>'
  +'<div class="spfctrl">'
  +'<button class="spb" id="spfSh" onclick="mShuf()" aria-label="عشوائي">'+MICO.shuf+'</button>'
  +'<button class="spb" onclick="mStep(-1)" aria-label="السابق">'+MICO.prev+'</button>'
  +'<button class="spfplay" id="spfPlay" onclick="mToggle()" aria-label="تشغيل">'+MICO.play+'</button>'
  +'<button class="spb" onclick="mStep(1)" aria-label="التالي">'+MICO.next+'</button>'
  +'<button class="spb" id="spfRp" onclick="mRep()" aria-label="تكرار">'+MICO.rep+'</button>'
  +'</div>';
 document.body.appendChild(f);MU.full=f;
 const w=document.createElement('div');w.id='speqwrap';
 w.innerHTML='<div id="speqsheet"></div>';
 w.addEventListener('click',function(e){if(e.target.id=='speqwrap')mEqOpen(0)});
 document.body.appendChild(w);MU.eqwrap=w;
 document.addEventListener('click',function(e){
  if(MU.eqOpen&&e.target.closest&&e.target.closest('nav button'))mEqOpen(0)},true);
 return a}

function mOpenFull(on){if(!MU.full)return;MU.full.classList.toggle('open',!!on);document.body.classList.toggle('mfull',!!on);if(on)mPaint()}
function mSong(id){let s=MU.songs.find(x=>x.id==id);if(!s)s=MU.plSongs.find(x=>x.id==id);
 if(!s&&MU.cur&&MU.cur.id==id)s=MU.cur;return s||null}
function mLikedLoad(){let o={};try{const j=JSON.parse((ST&&ST.mus_liked)||'{}');
 if(Array.isArray(j))j.forEach(i=>{o[i]=1});else if(j&&typeof j=='object')Object.keys(j).forEach(k=>{if(j[k])o[k]=1})}catch(e){}MU.liked=o}
function mLikedSave(){const v=JSON.stringify(MU.liked);ST.mus_liked=v;clearTimeout(MU.lsT);
 MU.lsT=setTimeout(function(){api('settings','POST',{k:'mus_liked',v:v}).catch(function(){toast('⚠️ المفضلة مش بتتحفظ')})},200)}
function mSave(){try{if(!MU.cur||!MU.au)return;
 localStorage.setItem('mus',JSON.stringify({id:MU.cur.id,pos:Math.floor(MU.au.currentTime||0),sh:MU.sh,rp:MU.rp}))}catch(e){}}

function mPaint(){
 const on=!!(MU.cur&&MU.au&&MU.au.src);
 if(MU.mini)MU.mini.style.display=on?'flex':'none';
 document.body.classList.toggle('mplay',on);
 const viz=$('#spListViz');if(viz)viz.hidden=!on;
 if(!on){document.body.style.removeProperty('--spc');
  if(MU.full&&MU.full.classList.contains('open'))mOpenFull(0);return}
 const g=mGrad(MU.cur.title),h=mHue(MU.cur.title);
 const lt=document.documentElement.dataset.theme=='light';
 $('#spmiArt').style.background=g;mArtSet($('#spmiArt'),MU.cur);
 $('#spmiT').textContent=MU.cur.title||'—';$('#spmiS').textContent=MU.cur.artist||'';
 const lk=!!MU.liked[MU.cur.id];
 $('#spmiLike').innerHTML=lk?MICO.heartOn:MICO.heart;$('#spmiLike').classList.toggle('liked',lk);
 $('#spfLike').innerHTML=lk?MICO.heartOn:MICO.heart;$('#spfLike').classList.toggle('liked',lk);
 const cv=$('#spfCover');cv.style.background=g;mArtSet(cv,MU.cur);
 $('#spfT').textContent=MU.cur.title||'—';$('#spfS').textContent=MU.cur.artist||'';
 MU.full.style.setProperty('--spf','hsla('+h+','+(lt?48:45)+'%,'+(lt?86:26)+'%,'+(lt?.78:.62)+')');
 MU.full.style.setProperty('--spfb',lt?'rgba(238,245,243,.9)':'rgba(8,14,16,.88)');
 document.body.style.setProperty('--spc','hsla('+h+',55%,'+(lt?62:38)+'%,'+(lt?.28:.22)+')');
 $('#spfSh').classList.toggle('on',!!MU.sh);
 $('#spfRp').classList.toggle('on',!!MU.rp);
 $('#spfRp').innerHTML=MU.rp==2?MICO.rep1:MICO.rep;
 mBtn();mTimes()}
function mBtn(){if(!MU.au)return;const p=!MU.au.paused;
 if(p&&MEA&&MEA.ctx.state!=='running'){try{MEA.ctx.resume()}catch(e){}}
 const a=$('#spmiPlay'),b=$('#spfPlay');if(a)a.innerHTML=p?MICO.pause:MICO.play;if(b)b.innerHTML=p?MICO.pause:MICO.play;
 if(mVizRAF){cancelAnimationFrame(mVizRAF);mVizRAF=0}mViz()}
function mTimes(){const a=MU.au;if(!a)return;const d=isFinite(a.duration)?a.duration:0;
 const s=$('#spfSeek');
 if(s&&(!MU.drag||Date.now()-MU.drag>900))s.value=String(d?Math.round(a.currentTime/d*1000):0);
 const c0=$('#spfC0'),c1=$('#spfC1');if(c0)c0.textContent=mClk(a.currentTime);if(c1)c1.textContent=mClk(d);
 const b=$('#spmiBar');if(b)b.style.width=(d?a.currentTime/d*100:0)+'%'}
function mTick(){mTimes();if(Date.now()-(MU.ls||0)>2000){MU.ls=Date.now();mSave()}}
function mMeta(){if(!MU.au)return;if(MU.pend){try{MU.au.currentTime=MU.pend}catch(e){}MU.pend=0}mTimes()}
function mMarks(){document.querySelectorAll('#splist .sprow').forEach(function(r){
 r.classList.toggle('cur',!!(MU.cur&&MU.cur.id==r.dataset.id))})}

function mLoad(id,pos,play){
 const a=mInit();const s=mSong(id);
 MU.cur=s||{id:id,title:'أغنية',artist:''};
 MU.pend=pos||0;try{a.preload='metadata'}catch(e){}a.src=auUrl(id);
 if(play){mEqApply();const p=a.play();if(p&&p.catch)p.catch(function(){})}
 mPaint();mSave();mMarks();
 if('mediaSession' in navigator){try{
  navigator.mediaSession.metadata=new MediaMetadata({title:MU.cur.title||'',artist:MU.cur.artist||''});
  navigator.mediaSession.setActionHandler('play',function(){a.play().catch(function(){})});
  navigator.mediaSession.setActionHandler('pause',function(){a.pause()});
  navigator.mediaSession.setActionHandler('previoustrack',mPrev);
  navigator.mediaSession.setActionHandler('nexttrack',function(){mStep(1)})}catch(e){}}}
function mPlay(id){
 try{if(MU.dplaying){MU.dplaying=0;var _dp=document.getElementById('dpv');if(_dp)_dp.pause();dMark()}}catch(e){}
 const ids=((MU.vis&&MU.vis.length)?MU.vis:MU.songs).map(function(s){return s.id});
 MU.q=ids.length?ids.slice():[id];
 let i=MU.q.indexOf(id);if(i<0){MU.q.push(id);i=MU.q.length-1}
 MU.qi=i;mLoad(id,0,true)}
function mPlayAll(){
 const list=(MU.vis&&MU.vis.length)?MU.vis:(MU.open?MU.plSongs:MU.songs);
 if(!list.length)return toast('مفيش أغاني تشغّل');
 MU.q=list.map(function(s){return s.id});
 MU.qi=MU.sh?Math.floor(Math.random()*MU.q.length):0;
 mLoad(MU.q[MU.qi],0,true)}
function mToggle(){const a=mInit();if(!MU.cur)return;
 if(a.paused){mEqApply();a.play().catch(function(e){toast('⚠️ '+e.message)})}else a.pause()}
function mStep(d){const a=MU.au;if(!a||!MU.q.length)return;let i=MU.qi;
 if(MU.sh&&MU.q.length>1){i=Math.floor(Math.random()*MU.q.length);if(i==MU.qi)i=(i+1)%MU.q.length}
 else{i=i+d;if(i<0)i=MU.q.length-1;if(i>=MU.q.length)i=0}
 MU.qi=i;mLoad(MU.q[i],0,true)}
function mPrev(){const a=MU.au;if(!a)return;
 if(a.currentTime>3){a.currentTime=0;return}mStep(-1)}
function mEnded(){const a=MU.au;if(!a)return;
 if(MU.rp==2){try{a.currentTime=0}catch(e){}a.play().catch(function(){});return}
 let i=MU.qi;
 if(MU.sh&&MU.q.length>1){i=Math.floor(Math.random()*MU.q.length);if(i==MU.qi)i=(i+1)%MU.q.length}
 else i=i+1;
 if(i>=MU.q.length){if(MU.rp==1)i=0;else{mBtn();mSave();return}}
 MU.qi=i;mLoad(MU.q[i],0,true)}
function mSeekDrag(v){MU.drag=Date.now();const a=MU.au;if(!a||!isFinite(a.duration))return;
 const c0=$('#spfC0');if(c0)c0.textContent=mClk((+v)/1000*a.duration)}
function mSeek(v){const a=MU.au;if(!a||!isFinite(a.duration))return;MU.drag=Date.now();
 try{a.currentTime=a.duration*(+v)/1000}catch(e){}mTimes()}
function mShuf(){MU.sh=MU.sh?0:1;mPaint();mSave();
 const b=$('.spact .spico');if(b)b.classList.toggle('on',!!MU.sh);
 toast(MU.sh?'🔀 التشغيل العشوائي شغال':'التشغيل بالترتيب')}
function mRep(){MU.rp=(MU.rp+1)%3;mPaint();mSave();
 toast(MU.rp==0?'التكرار مقفول':(MU.rp==1?'🔁 تكرار الليستة':'🔂 تكرار الأغنية'))}
function mStop(){const a=MU.au;if(a){a.pause();try{a.removeAttribute('src');a.load()}catch(e){}}
 MU.cur=null;MU.q=[];MU.qi=-1;try{localStorage.removeItem('mus')}catch(e){}
 mOpenFull(0);mPaint();mMarks()}

function mLike(id){
 if(MU.liked[id])delete MU.liked[id];else MU.liked[id]=1;
 mLikedSave();
 const row=document.querySelector('#splist .sprow[data-id="'+id+'"]');
 if(row){const b=row.querySelector('[data-a=like]');
  if(b){b.classList.toggle('liked',!!MU.liked[id]);b.innerHTML=MU.liked[id]?MICO.heartOn:MICO.heart}}
 if(MU.cur&&MU.cur.id==id)mPaint();
 if(!MU.open&&MU.f==1)mDrawList();
 mCount();
 toast(MU.liked[id]?'❤️ اتضافت للمفضلة':'اتشالت من المفضلة')}
function mLikeCur(){if(MU.cur)mLike(MU.cur.id)}

function mRows(list,inPl){
 return list.map(function(s){
  const lk=!!MU.liked[s.id];
  return '<div class="sprow'+(MU.cur&&MU.cur.id==s.id?' cur':'')+'" data-k="mus'+s.id+'" data-id="'+s.id+'">'
   +'<div class="spart" style="background:'+mGrad(s.title)+'">'+mArt(s,true)+'</div>'
   +'<div class="spmeta"><span class="spt">'+esc(s.title||'بدون اسم')+'</span>'
   +'<span class="sps">'+(s.artist?esc(s.artist)+' • ':'')+mSize(s.size)+'</span></div>'
   +'<button class="spb'+(lk?' liked':'')+'" data-a="like" aria-label="المفضلة">'+(lk?MICO.heartOn:MICO.heart)+'</button>'
   +(inPl?'<button class="spb" data-a="rm" aria-label="شيل من الليستة">'+MICO.minus+'</button>'
        :'<button class="spb" data-a="menu" aria-label="خيارات">'+MICO.dots+'</button>')
   +'</div>'}).join('')}
function mPlGrid(){
 const g=MU.pls.map(function(p){
  return '<button class="spcard" onclick="mOpenPl('+p.id+')"><span class="spcv">'+esc(mFirst(p.name))+'</span>'
   +'<span class="spmeta"><span class="spt">'+esc(p.name)+'</span><span class="sps">'+p.n+' أغنية</span></span></button>'}).join('');
 return (g?'<div class="spgrid">'+g+'</div>'
   :'<div class="spempty"><b>لسه مفيش ليستات</b>اعمل ليستة وضم فيها أغانيك</div>')
  +'<div class="spnew"><input id="mpln" maxlength="40" placeholder="اسم ليستة جديدة...">'
  +'<button class="spadd" onclick="mNewPl()">إنشاء</button></div>'}
function mDrawList(){
 const el=$('#splist');if(!el)return;
 const q=(MU.query||'').trim().toLowerCase();
 const pl=MU.open?(MU.pls.find(function(p){return p.id==MU.open})||null):null;
 if(!pl&&MU.f==2){MU.vis=[];el.innerHTML=mPlGrid();return}
 let list=pl?MU.plSongs.slice():MU.songs.slice();
 if(!pl&&MU.f==1)list=list.filter(function(s){return MU.liked[s.id]});
 if(q)list=list.filter(function(s){return ((s.title||'')+' '+(s.artist||'')).toLowerCase().indexOf(q)>=0});
 MU.vis=list;var sg=(MU.query||"")+MU.open+MU.f+list.length;if(MU.sig!==sg){MU.sig=sg;MU.pg=60}
 if(!list.length){
  el.innerHTML='<div class="spempty"><b>'+(q?'مفيش نتائج':(pl?'الليستة فاضية':(MU.f==1?'مفيش مفضلة':'مكتبتك فاضية')))+'</b>'
   +(q?'جرّب كلمة تانية':'دوس على «+ أضف أغاني» واختار أغانيك من الموبايل')+'</div>';
  return}
 el.innerHTML=mRows(list.slice(0,MU.pg),!!pl)+mMore(list.length);var sb=$('#spsub');if(sb&&q)sb.textContent=list.length+' نتيجة';mMoreObs()}
function mCount(){
 const el=$('#spsub');if(!el)return;
 const S=MU.songs,pl=MU.open?(MU.pls.find(function(p){return p.id==MU.open})||null):null;
 if(pl){el.textContent=MU.plSongs.length+' أغنية في الليستة';return}
 const tot=S.reduce(function(a,s){return a+(+s.size||0)},0);
 const lk=S.filter(function(s){return MU.liked[s.id]}).length;
 el.textContent=S.length+' أغنية • '+mSize(tot)+(MU.quota&&MU.quota.limit?' من '+mSize(MU.quota.limit):'')+' • '+lk+' في المفضلة'}
function mListClick(e){
 const b=e.target.closest('[data-a]'),row=e.target.closest('.sprow');
 if(!row)return;
 const id=+row.dataset.id;
 if(b){e.preventDefault();
  if(b.dataset.a=='like')return mLike(id);
  if(b.dataset.a=='rm')return mRm(id);
  if(b.dataset.a=='menu')return mMenu(id);
  return}
 mPlay(id)}
function dscHTML(){
 var r=MU.dres||[];
 return '<div class="dschd"><b>اكتشف أغاني</b><small>بحث وتشغيل ٣٠ ثانية + كلمات</small></div>'
  +'<div class="dscs"><input id="dq" placeholder="اكتب اسم أغنية أو مطرب" value="'+esc(MU.dq||'')+'" onkeydown="if(event.key===\'Enter\')dSearch()"><button onclick="dSearch()">بحث</button></div>'
  +'<div id="dlist">'+(MU.dbusy?'<div class="empty">بيدوّر…</div>':(r.length?r.map(dRow).join(''):(MU.dq?'<div class="empty">مفيش نتايج</div>':'<div class="empty">جرّب تكتب اسم أغنية</div>')))+'</div>'
  +(MU.dlyr!==null&&MU.dlyr!==undefined?'<div class="dlyr"><div class="row"><b>كلمات: '+esc(MU.dlyrt||'')+'</b><button class="x" onclick="MU.dlyr=null;dPaint()">✕</button></div><pre>'+esc(MU.dlyr||'لا يوجد كلمات')+'</pre></div>':'')
}
function dRow(x){
 var on=MU.dcur===x.id;
 return '<div class="drow'+(on?' on':'')+'" data-did="'+x.id+'"><img src="'+esc(x.cover||'')+'" alt="" loading="lazy">'
  +'<div class="grow"><b>'+esc(x.title)+'</b><small>'+esc(x.artist)+'</small></div>'
  +'<button class="dplay" onclick="dPlay('+x.id+')">'+(on&&MU.dplaying?'⏸':'▶')+'</button>'
  +'<button class="dly" onclick="dLyr('+x.id+')">كلمات</button></div>'}
function dAudio(){var a=document.getElementById('dpv');if(!a){a=document.createElement('audio');a.id='dpv';a.preload='none';document.body.appendChild(a)}return a}
function dMark(){var rs=document.querySelectorAll('#dlist .drow');for(var i=0;i<rs.length;i++){var r=rs[i],id=+r.dataset.did,on=MU.dcur===id;r.classList.toggle('on',!!on);var b=r.querySelector('.dplay');if(b)b.textContent=(on&&MU.dplaying)?'⏸':'▶'}}
function dPaint(){var el=document.getElementById('dsc');if(el){el.innerHTML=dscHTML();dMark()}}
async function dSearch(){
 var q=((document.getElementById('dq')||{}).value||'').trim();
 if(q.length<2)return;
 MU.dq=q;MU.dbusy=1;MU.dlyr=null;dPaint();
 try{var r=await api('discover?q='+encodeURIComponent(q));MU.dres=r.items||[]}catch(e){MU.dres=[];toast('⚠️ '+e.message)}
 MU.dbusy=0;MU.dplaying=0;try{var _a=document.getElementById('dpv');if(_a)_a.pause()}catch(e){}dPaint()}
function dPlay(id){
 var x=(MU.dres||[]).find(function(i){return i.id===id});if(!x)return;
 var a=dAudio();if(!a)return;
 if(MU.dcur===id&&MU.dplaying){a.pause();MU.dplaying=0;dMark();return}
 if(!x.preview){toast('مفيش مقطع لهذي الأغنية');return}
 MU.dcur=id;MU.dplaying=1;
 a.src=x.preview;a.play().catch(function(){MU.dplaying=0;dMark();toast('مش قادر يشغّل المقطع')});
 a.onended=function(){MU.dplaying=0;dMark()};
 dMark()}
async function dLyr(id){
 var x=(MU.dres||[]).find(function(i){return i.id===id});if(!x)return;
 MU.dlyrt=x.title+' — '+x.artist;MU.dlyr='';dPaint();
 try{var r=await api('lyrics?t='+encodeURIComponent(x.title)+'&a='+encodeURIComponent(x.artist));MU.dlyr=r.lyrics||''}catch(e){MU.dlyr=''}
 dPaint()}
window.dSearch=dSearch;window.dPlay=dPlay;window.dLyr=dLyr;
function mRender(){
 const pl=MU.open?(MU.pls.find(function(p){return p.id==MU.open})||null):null;
 let h='<div class="sphero"><div class="row" style="align-items:flex-start">'
  +'<div class="grow"><h2>'+(pl?esc(pl.name):'مكتبتك')+'</h2><div class="spsub" id="spsub"></div></div>';
 if(pl)h+='<button class="spb" onclick="mDelPl('+pl.id+')" aria-label="مسح الليستة">'+MICO.trash+'</button>'
  +'<button class="spb" onclick="mBack()" aria-label="رجوع">'+MICO.back+'</button>';
 h+='</div>';
 if(!pl)h+='<div class="spchips">'
  +'<button class="spchip'+(MU.f==0?' on':'')+'" onclick="mTab(0)">الكل</button>'
  +'<button class="spchip'+(MU.f==1?' on':'')+'" onclick="mTab(1)">المفضلة</button>'
  +'<button class="spchip'+(MU.f==2?' on':'')+'" onclick="mTab(2)">الليستات</button></div>';
 h+='</div>';
 h+='<div class="spsearch">'+MICO.search+'<input id="mq" placeholder="ابحث عن أغنية أو فنان" autocomplete="off" oninput="mFind(this.value)" value="'+esc(MU.query||'')+'"></div>';
 h+='<div class="spact"><button class="spplay" onclick="mPlayAll()" aria-label="تشغيل الكل">'+MICO.play+'</button>'
  +'<button class="spico'+(MU.sh?' on':'')+'" onclick="mShuf()" aria-label="عشوائي">'+MICO.shuf+'</button>'
  +'<button class="spico'+(MU.eqOpen?' on':'')+'" id="speqbtn" onclick="mEqToggle()" aria-label="ضبط الصوت">'+MICO.eq+'</button>'
  +'<label class="spadd" for="mup">+ أضف أغاني</label>'
  +'<input type="file" id="mup" accept="audio/*,.mp3,.m4a,.ogg,.oga,.wav,.opus,.aac,.flac,.webm" multiple hidden onchange="mUp(this)"></div>';
 h+='<div class="dsc" id="dsc">'+dscHTML()+'</div>';
 h+='<div class="spbar2" id="mpr" hidden><i id="mpri"></i></div>';
 h+=mVizHTML('spListViz');
 h+='<div class="splist" id="splist"></div>';
 V().innerHTML=h;
 mDrawList();mCount();mPaint();
 const el=$('#splist');if(el)el.onclick=mListClick}
function mTab(f){MU.f=f;MU.open=0;MU.plSongs=[];MU.query='';mRender()}
function mFind(v){MU.query=v;mDrawList()}
function mBack(){MU.open=0;MU.plSongs=[];mRender()}
async function mOpenPl(id){
 MU.open=id;MU.plSongs=[];MU.query='';
 try{const r=await api('music/pl/'+id);MU.plSongs=r.songs||[]}catch(e){toast('⚠️ '+e.message)}
 mRender()}
async function mNewPl(){
 const n=val('mpln');if(!n)return toast('اكتب اسم الليستة');
 try{const r=await api('music/pl','POST',{name:n});MU.open=r.id;MU.plSongs=[];toast('✅ اتعملت الليستة');await VIEWS.music()}catch(e){toast('⚠️ '+e.message)}}
async function mDelPl(id){
 if(!await ask('تمسح الليستة؟ (الأغاني نفسها مش هتتمسح)'))return;
 try{await api('music/pl/'+id,'DELETE');MU.open=0;MU.plSongs=[];await VIEWS.music()}catch(e){toast('⚠️ '+e.message)}}
async function mMenu(id){
 const s=mSong(id)||{title:''};
 const v=await choose('«'+(s.title||'أغنية')+'»',[{t:'ضيف لليستة',v:'pl'},{t:'امسح الأغنية',v:'del',c:'bad'},{t:'إلغاء',v:null,c:'sec'}]);
 if(v=='pl')return mAddPick(id);
 if(v=='del')return mDel(id)}
async function mAddPick(id){
 if(!MU.pls.length)return toast('اعمل ليستة الأول من تبويب «الليستات»');
 const s=mSong(id)||{title:''};
 const opts=MU.pls.map(function(p){return {t:p.name,v:p.id}});
 opts.push({t:'إلغاء',v:null,c:'sec'});
 const pid=await choose('ضم «'+(s.title||'أغنية')+'» لليستة',opts);
 if(!pid)return;
 try{await api('music/pl/'+pid+'/add','POST',{song:id});toast('✅ اتضافت لليستة');await VIEWS.music()}catch(e){toast('⚠️ '+e.message)}}
async function mRm(id){
 if(!MU.open)return;
 try{await api('music/pl/'+MU.open+'/song/'+id,'DELETE');toast('اتشالت من الليستة');await VIEWS.music()}catch(e){toast('⚠️ '+e.message)}}
async function mDel(id){
 if(!await ask('تمسح الأغنية من المكتبة؟'))return;
 try{await api('music/'+id,'DELETE');
  if(MU.cur&&MU.cur.id==id)mStop();
  delete MU.liked[id];mLikedSave();
  MU.q=MU.q.filter(function(x){return x!=id});
  MU.plSongs=MU.plSongs.filter(function(x){return x.id!=id});
  await VIEWS.music()}catch(e){toast('⚠️ '+e.message)}}
function mUpOne(f,onp){return new Promise(function(res,rej){
 var x=new XMLHttpRequest();x.open('POST','/api/music/upload2');
 x.setRequestHeader('Content-Type','application/octet-stream');x.setRequestHeader('X-Fox','1');
 x.setRequestHeader('X-Filename',encodeURIComponent(f.name));
 x.upload.onprogress=function(e){if(e.lengthComputable)onp(e.loaded/e.total)};
 x.onload=function(){var j={};try{j=JSON.parse(x.responseText)}catch(e){}
  if(x.status>=200&&x.status<300)return res(j);
  if(x.status===401){ME=null;showAuth();return rej(new Error('سجّل دخولك من جديد'))}
  if(x.status===404||x.status===405){return rej({legacy:1})}
  rej(new Error(j.error||'فشل رفع الأغنية'))};
 x.onerror=function(){rej(new Error('الاتصال اتقطع'))};
 x.send(f)})}
function mUpLegacy(f){return new Promise(function(res,rej){
 var fr=new FileReader();fr.onload=function(){api('music/upload','POST',{filename:f.name,data:String(fr.result)}).then(res,rej)};
 fr.onerror=function(){rej(new Error('مش قادر يقرا '+f.name))};fr.readAsDataURL(f)})}
function mUp(inp){
 const fs=Array.prototype.slice.call(inp.files||[]);inp.value='';
 if(!fs.length)return;
 const ok=['mp3','m4a','ogg','oga','wav','opus','aac','flac','webm','mp4'];
 const good=fs.filter(function(f){return ok.indexOf((f.name.split('.').pop()||'').toLowerCase())>=0});
 if(!good.length)return toast('اختار ملف صوت (mp3 / m4a / ogg / wav)');
 const bar=$('#mpr'),pr=$('#mpri');if(bar)bar.hidden=false;
 let i=0,okn=0,stop=0;
 const next=function(){
  if(stop||i>=good.length){if(bar)bar.hidden=true;if(pr)pr.style.width='0';
   if(okn)toast('✅ اترفعت '+okn+' أغنية');VIEWS.music();return}
  const f=good[i++],at=i-1;
  if(f.size>22*1024*1024){toast('⚠️ '+f.name+' أكبر من 22 م.ب');return next()}
  const prog=function(p){if(pr)pr.style.width=Math.round((at+p)/good.length*100)+'%'};
  mUpOne(f,prog).catch(function(e){if(e&&e.legacy)return mUpLegacy(f);throw e})
   .then(function(){okn++;next()},function(e){
    toast('⚠️ '+(e&&e.message||'فشل الرفع'));
    if(e&&e.message&&/المساحة|أغانيك|السيرفر/.test(e.message))stop=1;
    next()})};
 next()}
/* ---------- إيكولايزر حقيقي (Web Audio) ---------- */
const MEQP=[
 {id:'flat',n:'مسطح',b:0,m:0,t:0,g:1},
 {id:'bass',n:'باس',b:9,m:1,t:-2,g:1},
 {id:'clear',n:'صوت واضح',b:-1,m:5,t:3,g:1},
 {id:'treble',n:'تريبل',b:-3,m:1,t:9,g:1},
 {id:'loud',n:'صوت عالي',b:3,m:2,t:3,g:1.35}
];
let MEA=null;
function mEqMode(){const e=MU.eq;
 if(e.p==='loud')return 'loud';
 if((+e.b||0)||(+e.m||0)||(+e.t||0)||Math.abs((+e.g||1)-1)>.001)return 'eq';
 return 'flat'}
function mAudioGraph(){
 if(MEA)return MEA;
 if(MU.na)return null;
 if(!MU.au)return null;
 const AC=window.AudioContext||window.webkitAudioContext;
 if(!AC)return null;
 let ctx=null;
 try{
  try{ctx=new AC({latencyHint:'playback'})}catch(e0){ctx=new AC()}
  let _src=null;try{_src=ctx.createMediaElementSource(MU.au)}catch(e0){_src=null}
  const b=ctx.createBiquadFilter();b.type='lowshelf';b.frequency.value=180;
  const m=ctx.createBiquadFilter();m.type='peaking';m.frequency.value=1000;m.Q.value=.9;
  const t=ctx.createBiquadFilter();t.type='highshelf';t.frequency.value=3200;
  const gn=ctx.createGain();gn.gain.value=1;
  const an=ctx.createAnalyser();an.fftSize=2048;an.smoothingTimeConstant=.68;
  const lm=ctx.createDynamicsCompressor();
  lm.threshold.value=-2;lm.knee.value=0;lm.ratio.value=20;lm.attack.value=.003;lm.release.value=.12;
  b.connect(m);m.connect(t);t.connect(gn);gn.connect(lm);lm.connect(an);an.connect(ctx.destination);
  MEA={ctx:ctx,src:_src,el:MU.au,bass:b,mid:m,treb:t,gain:gn,lim:lm,an:an,bins:new Uint8Array(an.frequencyBinCount),td:new Uint8Array(an.fftSize),mode:'',lvl:0};
  if(_src){try{_src.connect(an);MEA.mode='flat'}catch(e0){}}
 }catch(e){MEA=null;return null}
 return MEA}
function mEqApply(){
 const mode=mEqMode();
 MU.na=0;
 const g=mAudioGraph();if(!g)return;
 try{if(g.ctx.state==='suspended')g.ctx.resume().catch(()=>{})}catch(e){}
 if(MU.au&&g.el!==MU.au){try{if(g.src)g.src.disconnect()}catch(e){}
   try{g.src=g.ctx.createMediaElementSource(MU.au);g.el=MU.au;g.mode=''}catch(e){g.src=null}}
 if(!g.src){try{if(MU.au)MU.au.volume=Math.max(0,Math.min(1,+MU.eq.g))}catch(e){}return}
 try{if(MU.au)MU.au.volume=1}catch(e){}
 try{
  if(g.mode!==mode){
   g.src.disconnect();
   g.src.connect(mode==='flat'?g.an:g.bass);
   g.mode=mode;
  }
  const bb=+MU.eq.b||0,mm=+MU.eq.m||0,tt=+MU.eq.t||0;
  const head=Math.pow(10,-Math.max(0,bb,mm,tt)*.55/20)*.98;
  const gu=Math.max(0,Math.min(1.5,+MU.eq.g));
  const now=g.ctx.currentTime,k=.03;
  g.bass.gain.setTargetAtTime(bb,now,k);
  g.mid.gain.setTargetAtTime(mm,now,k);
  g.treb.gain.setTargetAtTime(tt,now,k);
  g.gain.gain.setTargetAtTime(gu*head,now,k);
 }catch(e){}}
function mNative(){
 if(!MEA)return;
 const a=MU.au,id=MU.cur&&MU.cur.id,pos=a?a.currentTime:0,was=!!(a&&!a.paused);
 try{MEA.src.disconnect()}catch(e){}
 try{MEA.an.disconnect()}catch(e){}
 try{MEA.ctx.close()}catch(e){}
 MEA=null;
 if(a){try{a.removeAttribute('src');a.load()}catch(e){}a.remove()}
 MU.au=null;mMakeAudio();
 if(id)mLoad(id,pos,was)}

function mEqLoad(){
 let o={};
 try{o=JSON.parse((ST&&ST.mus_eq)||'{}')||{}}catch(e){}
 const num=function(v,d,lo,hi){v=+v;if(!isFinite(v))return d;return Math.max(lo,Math.min(hi,v))};
 MU.eq={b:num(o.b,0,-12,12),m:num(o.m,0,-12,12),t:num(o.t,0,-12,12),g:num(o.g,1,0,1.5),p:String(o.p||'flat')};
 if(!MEQP.some(function(p){return p.id==MU.eq.p}))MU.eq.p=mEqMatch()}
function mEqSave(){
 const v=JSON.stringify(MU.eq);ST.mus_eq=v;
 clearTimeout(MU.eqT);
 MU.eqT=setTimeout(function(){api('settings','POST',{k:'mus_eq',v:v}).catch(function(){toast('⚠️ إعدادات الصوت مش بتتحفظ')})},250)}
function mEqMatch(){
 for(let i=0;i<MEQP.length;i++){const p=MEQP[i];
  if(Math.abs(p.b-MU.eq.b)<.01&&Math.abs(p.m-MU.eq.m)<.01&&Math.abs(p.t-MU.eq.t)<.01&&Math.abs(p.g-MU.eq.g)<.01)return p.id}
 return 'custom'}
function mEqChips(){
 const i=MEQP.findIndex(function(p){return p.id==MU.eq.p});
 document.querySelectorAll('#speq .spchip').forEach(function(b){b.classList.toggle('on',+b.dataset.eq==i)})}
function mEqRow(id,lab,val,min,max,step){
 const txt=(id=='g')?(Math.round(val)+'%'):((val>0?'+':'')+val+' dB');
 return '<div class="speqr"><span>'+lab+'</span>'
  +'<input type="range" id="eq'+id+'" min="'+min+'" max="'+max+'" step="'+step+'" value="'+val+'" oninput="mEqSet(\''+id+'\',this.value)">'
  +'<small id="eqv'+id+'">'+txt+'</small></div>'}
function mEqHTML(){
 const e=MU.eq,ci=MEQP.findIndex(function(p){return p.id==e.p});
 const chips=MEQP.map(function(p,k){return '<button class="spchip'+(k==ci?' on':'')+'" data-eq="'+k+'" onclick="mEqPreset('+k+')">'+p.n+'</button>'}).join('');
 return '<div class="speq" id="speq"><div class="row"><b>🎚 ضبط الصوت</b>'
  +'<button class="spb" onclick="mEqOpen(0)" aria-label="إغلاق">'+MICO.stop+'</button></div>'
  +'<div class="spchips">'+chips+'</div>'
  +mEqRow('b','الباس',e.b,-12,12,1)
  +mEqRow('m','الوسط',e.m,-12,12,1)
  +mEqRow('t','التريبل',e.t,-12,12,1)
  +mEqRow('g','الصوت العام',Math.round(e.g*100),0,150,5)
  +'<div class="speqnote" id="eqstate" style="font-weight:700"></div>'
  +'<div class="speqnote">بيتحفظ لوحده في حسابك — بيفضل زي ما هو بعد ما تقفل الصفحة، وشغّال وانت بتتنقل بين التابات.</div></div>'}
function mEqOpen(on){
 MU.eqOpen=on?1:0;
 const sh=$('#speqsheet');if(sh)sh.innerHTML=on?mEqHTML():'';
 if(MU.eqwrap)MU.eqwrap.classList.toggle('on',!!on);
 document.body.classList.toggle('eqopen',!!on);
 const b=$('#speqbtn');if(b)b.classList.toggle('on',!!on);
 if(on){mEqApply();clearInterval(MU.eqSi);MU.eqSi=setInterval(function(){var d=$('#eqstate');if(!d){clearInterval(MU.eqSi);return}
   var ok=!!(MEA&&MEA.src&&MEA.ctx&&MEA.ctx.state==='running');
   var lv=MEA?Math.round((MEA.lvl||0)*100):0;
   var dbg=' ['+(MEA?'g':'noG')+(MEA&&MEA.src?'+src':'')+(MEA?','+MEA.ctx.state:'')+(MU.na?',native':'')+']';
   d.textContent=(ok?('متوصل ✓ — مستوى الصوت '+lv+'%'):'مش متوصل ✗')+dbg;
   d.style.color=ok?'var(--ok)':'var(--danger,#e05)';},700)}}
function mEqToggle(){mEqOpen(MU.eqOpen?0:1)}
function mEqSet(k,v){
 v=+v||0;
 if(k=='g')MU.eq.g=Math.max(0,Math.min(1.5,v/100));else MU.eq[k]=v;
 MU.eq.p=mEqMatch();if(MU.eq.p==='loud')MU.eq.p='custom';
 const lab=$('#eqv'+k);
 if(lab)lab.textContent=(k=='g'?Math.round(v)+'%':((v>0?'+':'')+v+' dB'));
 mEqChips();mEqApply();mEqSave()}
function mEqPreset(k){
 const p=MEQP[k];if(!p)return;
 MU.eq={b:p.b,m:p.m,t:p.t,g:p.g,p:p.id};
 ['b','m','t'].forEach(function(x){
  const el=$('#eq'+x);if(el)el.value=String(MU.eq[x]);
  const lb=$('#eqv'+x);if(lb)lb.textContent=(MU.eq[x]>0?'+':'')+MU.eq[x]+' dB'});
 const gs=$('#eqg');if(gs)gs.value=String(Math.round(MU.eq.g*100));
 const gl=$('#eqvg');if(gl)gl.textContent=Math.round(MU.eq.g*100)+'%';
 mEqChips();mEqSave();if(p.id==='flat'){mEqApply();toast('🎚 رجعت للصوت الأصلي');return}mEqApply();toast('🎚 '+p.n)}
function mEqReset(){mEqPreset(0)}

VIEWS.music=async()=>{
 mInit();mLikedLoad();mEqLoad();
 const d=await api('music');
 MU.songs=d.songs||[];MU.pls=d.playlists||[];MU.quota=d.quota||null;
 if(MU.open&&!MU.pls.some(function(p){return p.id==MU.open})){MU.open=0;MU.plSongs=[]}
 if(MU.open){try{const r=await api('music/pl/'+MU.open);MU.plSongs=r.songs||[]}catch(e){MU.plSongs=[]}}
 if(!MU.restored){MU.restored=1;
  try{const s=JSON.parse(localStorage.getItem('mus')||'{}');
   if(s.id&&mSong(s.id)){MU.sh=+s.sh||0;MU.rp=+s.rp||0;mLoad(s.id,s.pos||0,false)}}catch(e){}}
 mRender()}

/* ---------- الإعدادات ---------- */
VIEWS.settings=()=>{
 if(!ME){showAuth();return}
 const th=document.documentElement.dataset.theme,fs=Math.min(22,Math.max(14,+ST.fs||16));
 V().innerHTML=`<div class="card"><h3>👤 الحساب</h3><small>اسم المستخدم: <b style="color:var(--tx)">${esc(ME.username)}</b></small>
  <div class="grid" style="margin-top:.6rem"><label class="l">الاسم الظاهر</label><input id="sdn" value="${esc(ME.display_name)}" maxlength="40"><button class="btn" onclick="saveName()">حفظ الاسم</button></div></div>
 <div class="card"><h3>🔑 تغيير الباسورد</h3><form onsubmit="return savePw(event)"><div class="grid">
  <input id="op" type="password" autocomplete="current-password" placeholder="الباسورد الحالي" maxlength="128" required>
  <input id="np" type="password" autocomplete="new-password" placeholder="الباسورد الجديد (6 على الأقل)" maxlength="128" required>
  <input id="np2" type="password" autocomplete="new-password" placeholder="أكّد الباسورد الجديد" maxlength="128" required>
  <div id="perr" class="err"></div><button class="btn" type="submit">تغيير الباسورد</button></div></form></div>
 <div class="card"><h3>🎨 المظهر</h3><div class="seg"><button class="${th=='dark'?'on':''}" onclick="setTheme('dark')">🌙 دارك</button><button class="${th=='light'?'on':''}" onclick="setTheme('light')">☀️ فاتح</button><button class="${th=='anime'?'on':''}" onclick="setTheme('anime')">أنمي</button></div>
  <div class="seg" style="margin-top:.55rem"><button class="${th=='tanjiro'?'on':''}" onclick="setTheme('tanjiro')">تانجيرو</button><button class="${th=='jjk'?'on':''}" onclick="setTheme('jjk')">جوجوتسو</button></div>
  <small class="mut" style="display:block;margin-top:.4rem">طابع أنمي بألوان ونقش مستوحى من الجو العام (من غير صور رسمية).</small>
  <div class="row" style="margin-top:.7rem;gap:.5rem"><label class="btn sec" style="flex:1;text-align:center;margin:0">خلفية من صورك<input type="file" accept="image/*" hidden onchange="bgPick(this)"></label><button class="btn sec" style="flex:.6" onclick="bgClear()">امسح</button></div>
  <small class="mut" style="display:block;margin-top:.4rem">الصورة بتتخزن على موبايلك بس وبتتصغّر لوحدها.</small>
  <div class="row" style="margin-top:.9rem"><span>حجم الخط</span><b id="fsv">${fs}</b></div>
  <input type="range" id="fsr" min="14" max="22" step="1" value="${fs}" oninput="previewFs(this.value)" onchange="setSet('fs',this.value)">
  <p class="mut" style="margin:.3rem 0 0">نص تجريبي علشان تشوف الحجم ده مناسب ولا لأ.</p></div>
 <div class="card"><h3>تخصيص الشكل</h3><p class="mut" style="margin:0 0 .6rem">اختار لونك واستدارة الحواف — زي الجود لوك كده.</p>
  <div class="row" style="gap:.45rem;flex-wrap:wrap">${[['#7c5cff','#ff5ea8'],['#12c3a5','#ffb347'],['#3f86e0','#39e6ff'],['#ff5470','#ffb347'],['#ff5ea8','#b388ff'],['#6ea8fe','#3ce6a8']].map(function(p){
    var on=(ST.c1||'')===p[0];return '<button onclick="setCol(\''+p[0]+'\',\''+p[1]+'\')" style="width:2.4rem;height:2.4rem;border-radius:50%;border:'+(on?'3px solid #fff':'2px solid rgba(255,255,255,.25)')+';background:linear-gradient(135deg,'+p[0]+','+p[1]+')"></button>'}).join('')}
   <button onclick="setCol('','')" style="padding:.5rem .7rem;border-radius:.8rem;background:var(--card2);color:var(--tx);font-size:.75rem">افتراضي</button></div>
  <div class="row" style="margin-top:.9rem"><span>استدارة الحواف</span><b id="rdv">${Math.min(30,Math.max(2,+ST.rad||16))}</b></div>
  <input type="range" id="rdr" min="2" max="30" step="1" value="${Math.min(30,Math.max(2,+ST.rad||16))}" oninput="previewRad(this.value)" onchange="setSet('rad',this.value)">
  <div class="row" style="margin-top:.6rem"><span>نجوم في الخلفية (ثيم الأنمي)</span><button class="btn sec" style="width:auto;padding:.45rem .8rem;font-size:.8rem" onclick="setSet('stars',ST.stars==='0'?'1':'0');applyPrefs();VIEWS.settings()">${ST.stars==='0'?'شغّلها':'قفلها'}</button></div></div>
 <div class="card"><h3>💾 البيانات</h3><div class="grid g2"><button class="btn" onclick="exportData()">⬇️ تصدير JSON</button><button class="btn sec" onclick="$('#impf').click()">⬆️ استيراد JSON</button></div>
  <input type="file" id="impf" accept="application/json,.json" hidden onchange="importFile(this)"></div>
 <div class="card" id="mobcard"><h3>📲 التطبيق على موبايلك</h3>
  <p class="mut" style="margin:.15rem 0 .6rem">أول فتح بينزّل التطبيق على الموبايل، وبعدها بيفتح فورًا ومن غير نت.</p>
  <div class="grid g2"><button class="btn" onclick="shareApp()">ابعت التطبيق لموبايل تاني</button><button class="btn sec" onclick="checkUpdates()">شوف تحديث</button></div>
  <div class="row" style="margin-top:.7rem"><span class="mut" style="font-size:.82rem">الإصدار الحالي</span><b style="font-size:.85rem" id="vnow">v3.8.1</b></div>
  <div class="row"><span class="mut" style="font-size:.82rem">أغاني محفوظة أوفلاين</span><b style="font-size:.85rem" id="aucnt">—</b></div>
  <button class="btn sec" style="margin-top:.55rem" onclick="offlineAll()">نزّل أغانيك أوفلاين</button>
  <button class="btn sec" style="margin-top:.4rem" onclick="offlineClear()">🗑 امسح الأغاني المحفوظة</button>
  <small class="mut" id="aumsg" style="display:block;margin-top:.55rem">لو عايز تثبّته على موبايل تاني: افتح اللينك من كروم، وبعدين من قايمة كروم اختار «إضافة إلى الشاشة الرئيسية».</small></div>
 <div class="card"><button class="btn bad" onclick="logout()">🚪 تسجيل الخروج</button></div>`};
(function(){var c=document.createElement('style');c.id='animecss';c.textContent="[data-theme=anime]{--bg:#0a0716;--bg2:#110a24;--card:#171030;--card2:#221545;--pri:#7c5cff;--pri2:#ff5ea8;--ok:#3ce6a8;--bad:#ff5470;--warn:#ffd166;--tx:#f4efff;--mut:#a89acb;--line:rgba(255,255,255,.11);--inp:#150d2a;--nav:#0f0a1e;--glow1:#452a9c;--glow2:rgba(255,94,168,.3);--sh:rgba(0,0,0,.5);--onpri:#fff;--priGlow:rgba(124,92,255,.35)}"+"[data-theme=anime] body{background-image:radial-gradient(1.6px 1.6px at 12% 8%,rgba(255,255,255,.5) 50%,transparent 51%),radial-gradient(1.4px 1.4px at 78% 18%,rgba(255,255,255,.38) 50%,transparent 51%),radial-gradient(1.8px 1.8px at 42% 62%,rgba(255,255,255,.28) 50%,transparent 51%),radial-gradient(1.3px 1.3px at 88% 74%,rgba(255,255,255,.35) 50%,transparent 51%),radial-gradient(1.5px 1.5px at 22% 88%,rgba(255,255,255,.3) 50%,transparent 51%)}"+"[data-theme=anime] .card{box-shadow:0 0 0 1px rgba(124,92,255,.22),0 .7rem 1.8rem rgba(124,92,255,.1),inset 0 1px 0 rgba(255,255,255,.05)}"+"[data-theme=anime] h1{background:linear-gradient(90deg,#ff5ea8,#7c5cff 60%,#39e6ff);-webkit-background-clip:text;background-clip:text;color:transparent}"+"[data-theme=anime] .btn{background:linear-gradient(135deg,#7c5cff,#ff5ea8)}"+"[data-theme=anime] .btn.sec{background:rgba(124,92,255,.18);color:var(--tx)}"+"[data-theme=anime] .hero{background:linear-gradient(150deg,#1b1140,#2a1250 60%,#3a1450)}"+"[data-theme=anime] .chip{background:rgba(124,92,255,.22);color:#cfc0ff}"+".hm-hero{display:flex;align-items:center;gap:.9rem}.hm-hero svg{width:80px;height:80px;flex:none}"+".hm-lv{font-size:1.55rem;font-weight:800;line-height:1.1}.hm-xp{height:.5rem;border-radius:99px;background:rgba(255,255,255,.13);overflow:hidden;margin-top:.45rem}"+".hm-xp i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#39e6ff,#7c5cff,#ff5ea8)}"+".qrow{display:flex;justify-content:space-between;font-size:.82rem;color:var(--mut);margin-top:.55rem}"+".qbar{height:.45rem;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden;margin-top:.28rem}"+".qbar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#3ce6a8,#39e6ff)}"+".qdone{color:#3ce6a8}"+"[data-theme=anime] .card,[data-theme=anime] .btn{border-radius:var(--rad,16px)}"+".card{border-radius:var(--rad,1.1rem)}"+".btn{border-radius:var(--rad,.8rem)}"+".item{border-radius:calc(var(--rad,16px) * .6)}"+".nostars body{background-image:none!important}";document.head.appendChild(c)})();
function setTheme(t){setSet('theme',t);applyPrefs();VIEWS.settings()}
function setCol(a,b){if(a){ST.c1=a;ST.c2=b;setSet('c1',a);setSet('c2',b)}else{ST.c1='';ST.c2='';setSet('c1','');setSet('c2','');document.documentElement.style.removeProperty('--pri');document.documentElement.style.removeProperty('--pri2')}applyPrefs();VIEWS.settings()}
function previewRad(v){var e=$('#rdv');if(e)e.textContent=v;document.documentElement.style.setProperty('--rad',v+'px')}
function previewFs(v){$('#fsv').textContent=v;document.documentElement.style.setProperty('--fs',v+'px')}
async function saveName(){const dn=val('sdn');if(!dn)return toast('اكتب الاسم');try{ME=await api('account/profile','POST',{display_name:dn});$('#hello').textContent='أهلاً '+ME.display_name;toast('✅ اتحفظ الاسم')}catch(e){toast('⚠️ '+e.message)}}
async function savePw(e){e.preventDefault();const err=$('#perr');err.textContent='';const o=$('#op').value,n=$('#np').value;
 try{if(n!==$('#np2').value)throw new Error('الباسورد الجديد مش متطابق');await api('account/password','POST',{old:o,new:n});toast('✅ اتغير الباسورد');VIEWS.settings()}catch(x){err.textContent=x.message}return false}
async function exportData(){try{const d=await api('export'),b=new Blob([JSON.stringify(d,null,2)],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='bac-backup-'+ymd(new Date())+'.json';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1500);toast('✅ اتصدّرت البيانات')}catch(e){toast('⚠️ '+e.message)}}
async function importFile(inp){const f=inp.files[0];inp.value='';if(!f)return;if(f.size>3e6)return toast('الملف كبير قوي');let d;try{d=JSON.parse(await f.text())}catch(e){return toast('الملف مش JSON صحيح')}
 if(!d||typeof d!=='object'||!d.data)return toast('الملف ده مش نسخة احتياطية من التطبيق');
 const mode=await choose('استيراد البيانات',[{t:'دمج مع بياناتي الحالية',v:'merge'},{t:'استبدال كل بياناتي',v:'replace',c:'bad'},{t:'إلغاء',v:null,c:'sec'}]);if(!mode)return;
 try{const r=await api('import','POST',{data:d.data,mode}),n=Object.values(r.added).reduce((a,b)=>a+b,0);toast('✅ اتضاف '+n+' عنصر'+(r.skipped?' • اتخطى '+r.skipped:''));ST=await api('settings');applyPrefs();VIEWS.settings()}catch(e){toast('⚠️ '+e.message)}}

/* ---------- القرآن الكامل ---------- */
let QD=null,QN=null,QSEARCH='',QOPEN=0,QERR=0;
async function loadQuranFiles(){
 QERR=0;
 const jf=u=>fetch(u).then(x=>{if(!x.ok)throw new Error('missing');return x.json()});
 try{const r=await Promise.all([jf('/quran.json'),jf('/chapters.json')]);
  QD=r[0];QN=r[1];if(window.tab=='azkar'&&azTab=='q')drawAz();return true}
 catch(e){QD=null;QERR=1;if(window.tab=='azkar')drawAz();return false}
}
let QV=40,QT=0;
function qRow(n,x){return `<div class="az"><p class="quran">${x.text} <small>${n}:${x.id}</small></p></div>`}
function qListHTML(){
 const q=QSEARCH.trim(),ql=q.toLowerCase();
 const list=QN.filter(c=>!q||c.name.includes(q)||(c.transliteration||'').toLowerCase().includes(ql)||String(c.id)==q);
 return list.length?list.map(c=>`<div class="item" onclick="openSurah(${c.id})"><div class="grow"><b>${c.id}. ${esc(c.name)}</b><small>${c.total_verses} آية • ${c.type=='meccan'?'مكية':'مدنية'}</small></div><b>◀</b></div>`).join(''):'<div class="empty">مفيش سورة بالاسم ده</div>'}
function qFind(v){QSEARCH=v;clearTimeout(QT);QT=setTimeout(function(){var b=document.getElementById('qlist');if(b&&QN)b.innerHTML=qListHTML()},120)}
function quranBody(){
 if(!QD)return QERR?`<div class="card"><h3>📖 القرآن الكريم</h3><div class="empty">ملفات القرآن (quran.json و chapters.json) مش موجودة جنب التطبيق.</div><button class="btn sec" onclick="loadQuranFiles().then(drawAz)">↻ حاول تاني</button></div>`:`<div class="card"><h3>📖 القرآن الكريم</h3><div class="skl" style="height:.9rem;width:60%;margin:.4rem 0"></div><div class="skl" style="height:.9rem;width:80%;margin:.4rem 0"></div></div>`;
 if(QOPEN){const n=QOPEN,c=QN[n-1],v=QD[n-1].verses,k=Math.min(v.length,QV);
  if(k<v.length)setTimeout(qObs,60);
  return `<div class="card"><button class="btn sec" onclick="QOPEN=0;drawAz()">◀ رجوع للسور</button><h3 style="margin-top:.8rem">${esc(c.name)}</h3><small>${c.type=='meccan'?'مكية':'مدنية'} • ${v.length} آية</small></div>`+
  v.slice(0,k).map(x=>qRow(n,x)).join('')+(k<v.length?`<button class="btn sec" id="qmore" onclick="qMore()">عرض المزيد (${v.length-k} آية)</button>`:'')}
 return `<div class="card"><h3>📖 القرآن الكريم</h3><input placeholder="🔎 دوّر على سورة..." value="${esc(QSEARCH)}" oninput="qFind(this.value)"></div><div id="qlist">${qListHTML()}</div>`}
function qMore(){const n=QOPEN,v=QD&&QD[n-1]&&QD[n-1].verses,b=document.getElementById('qmore');if(!v||!b)return;
 const a=QV;QV=Math.min(v.length,QV+60);b.insertAdjacentHTML('beforebegin',v.slice(a,QV).map(x=>qRow(n,x)).join(''));
 if(QV>=v.length)b.remove();else{b.textContent='عرض المزيد ('+(v.length-QV)+' آية)';setTimeout(qObs,60)}}
function qObs(){const b=document.getElementById('qmore');if(!b||!('IntersectionObserver' in window))return;
 const o=new IntersectionObserver(function(es){if(es[0].isIntersecting){o.disconnect();qMore()}},{rootMargin:'500px'});o.observe(b)}
function openSurah(n){QOPEN=n;QV=40;drawAz();scrollTo(0,0)}

/* ---------- سبلاش الترحيب 2 ---------- */
(function(){
 const s=$('#splash');if(!s)return;
  if(document.documentElement.classList.contains('lite')){s.remove();return}
 try{if(sessionStorage.getItem('sp')){s.remove();return}sessionStorage.setItem('sp','1')}catch(e){}
 let rm=false;try{rm=window.matchMedia('(prefers-reduced-motion:reduce)').matches}catch(e){}
 const k=s.querySelector('.w2k');
 if(k&&!rm){
  for(let i=0;i<18;i++){const p=document.createElement('i'),a=i/18*6.2832+Math.random()*.35,d=80+Math.random()*95;
   p.style.setProperty('--x',(Math.cos(a)*d).toFixed(1)+'px');p.style.setProperty('--y',(Math.sin(a)*d).toFixed(1)+'px');
   p.style.animationDelay=(450+(Math.random()*90|0))+'ms';k.appendChild(p)}
  for(let i=0;i<6;i++){const p=document.createElement('b');
   p.style.setProperty('--a',(i*60+i*7+Math.random()*20|0)+'deg');p.style.setProperty('--d',(120+Math.random()*70|0)+'px');
   p.style.animationDelay=(448+(Math.random()*50|0))+'ms';k.appendChild(p)}}
 const bye=()=>{s.classList.add('w2out');s.addEventListener('transitionend',()=>s.remove(),{once:true});setTimeout(()=>s.remove(),700)};
 setTimeout(bye,rm?900:1500);
})();

/* ---------- تشغيل ---------- */
(async()=>{
 applyPrefs();
 const c=bcRead();let cached=false;
 if(c){try{ME=Object.assign({},c.me);ST=c.st||{};_BT=JSON.parse(JSON.stringify(c.data));await enterApp();cached=true;bcSync(1)}catch(e){cached=false;_BT=null;ME=null;ST={}}}
 try{
  const ok=await bootPrime();
  if(!ok){if(!cached){ME=await api('auth/me');await enterApp()}bcSync(0);return}
  if(cached&&c.me&&ME&&c.me.username&&ME.username!==c.me.username){bcClear();location.reload();return}
  if(cached){try{ST=await api('settings');applyPrefs();go(window.tab||'home')}catch(e){}bcSync(0)}
  else await enterApp();
 }catch(e){bcSync(0);if(!cached)showAuth()}
})();
/* ---------- التطبيق على الموبايل: تثبيت + أوفلاين + تحديث ---------- */
const APP_V='3.8.1';
const AU_CACHE='fox-audio-1';
var _swReg=null;
if('serviceWorker' in navigator){
 addEventListener('load',function(){setTimeout(function(){navigator.serviceWorker.register('/sw.js').then(function(r){_swReg=r},function(){})},1200)});
 var _swReloaded=0;navigator.serviceWorker.addEventListener('controllerchange',function(){if(_swReloaded)return;_swReloaded=1;try{location.reload()}catch(e){}});
 navigator.serviceWorker.addEventListener('message',function(e){var d=e.data||{};
  if(d.type==='song-progress'){var m=document.getElementById('aumsg');if(m)m.textContent='بنزّل '+d.done+' من '+d.total+' أغنية…'}
  if(d.type==='songs-done'){var m2=document.getElementById('aumsg');if(m2)m2.textContent='خلص التنزيل ✅ الأغاني بقت على الموبايل';auStatus();toast('الأغاني بقت على الموبايل ✅')}
 });
}
function copyTxt(t){
 if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(function(){toast('اتنسخ ✅ ابعت اللينك لأي حد')},function(){toast(t)})}
 else toast(t)}
function shareApp(){
 var url=location.origin+'/';
 try{if(navigator.share){navigator.share({title:'رفيق البكالوريا',text:'تطبيق رفيق البكالوريا — افتح اللينك وثبّته على موبايلك',url:url}).catch(function(){});return}}catch(e){}
 copyTxt(url)}
async function auStatus(){
 var el=document.getElementById('aucnt');if(!el)return;
 try{
  if(!('caches' in window)){el.textContent='مش متاح';return}
  var c=await caches.open(AU_CACHE),ks=await c.keys(),b=0;
  for(var i=0;i<ks.length;i++){var r=await c.match(ks[i]);if(r){var n=r.headers.get('content-length');b+=n?+n:0}}
  el.textContent=ks.length?(ks.length+' أغنية · '+Math.round(b/1048576)+' ميجا'):'مفيش حاجة محفوظة';
 }catch(e){el.textContent='—'}}
async function offlineAll(){
 if(!('serviceWorker' in navigator))return toast('المتصفح ده مش بيدعم الحفظ أوفلاين');
 var msg=document.getElementById('aumsg');
 try{
  var d=await (await fetch('/api/music',{credentials:'same-origin',cache:'no-store'})).json(),urls=(d.songs||[]).map(function(s){return auUrl(s.id)});
  if(!urls.length)return toast('مفيش أغاني عندك لسه');
  var reg=await navigator.serviceWorker.ready;
  if(reg.active)reg.active.postMessage({type:'CACHE_SONGS',urls:urls});
  if(msg)msg.textContent='بنزّل '+urls.length+' أغنية في الخلفية… سيب التطبيق مفتوح شوية';
  toast('بدأ التنزيل — '+urls.length+' أغنية');
 }catch(e){toast('⚠️ '+e.message)}}
async function offlineClear(){
 try{if(!('caches' in window))return toast('مش متاح');
  await caches.delete(AU_CACHE);
  var msg=document.getElementById('aumsg');if(msg)msg.textContent='اتمسحت الأغاني المحفوظة';
  auStatus();toast('اتمسحت ✅');
 }catch(e){toast('⚠️ '+e.message)}}
async function checkUpdates(){
 var msg=document.getElementById('aumsg');
 if(!('serviceWorker' in navigator))return toast('التحديث التلقائي مش مدعوم في المتصفح ده');
 try{
  if(msg)msg.textContent='بندوّر على تحديث…';
  var reg=_swReg||await navigator.serviceWorker.getRegistration();
  if(reg){try{await reg.update()}catch(e){}}
  var srv='';
  try{var t=await (await fetch('/?v='+Date.now(),{cache:'no-store'})).text();var m=t.match(/v(\d+\.\d+\.\d+)/);if(m)srv=m[1]}catch(e){}
  var w=reg?(reg.waiting||reg.installing):null;
  if((srv&&srv!==APP_V)||w){
   if(msg)msg.textContent='في إصدار جديد'+(srv?' ('+srv+')':'');
   var ok=await ask('في إصدار جديد'+(srv?' '+srv:'')+' — تحدّث دلوقتي؟','تحديث');
   if(!ok){if(msg)msg.textContent='سيبت التحديث';return}
   try{if(reg&&reg.waiting)reg.waiting.postMessage({type:'SKIP_WAITING'})}catch(e){}
   toast('بنحدّث…');
   setTimeout(function(){location.reload()},900);
  }else{
   if(msg)msg.textContent='أنت على آخر إصدار — v'+APP_V;
   toast('أنت على آخر إصدار — v'+APP_V);
  }
 }catch(e){if(msg)msg.textContent='مش قادر أتأكد من التحديثات';toast('⚠️ مش قادر أتأكد من التحديثات')}}
try{var _vc=document.getElementById('vchip');if(_vc)_vc.textContent='v'+APP_V}catch(e){}
try{setTimeout(auStatus,1500)}catch(e){}
/* PLAYER_FULLBLEED_V1 */
(function(){
 function pf(){
  var f=document.getElementById('spfull'),vz=document.getElementById('spViz'),cv=document.getElementById('spfCover');
  if(!f||!vz||!cv||f.dataset.pf)return;
  var p=document.createElement('div');p.className='spfpanel';
  var n=vz;while(n&&n!==p){var x=n.nextSibling;p.appendChild(n);n=x}
  f.appendChild(p);f.dataset.pf='1';
 }
 var o=window.mOpenFull;
 if(typeof o==='function')window.mOpenFull=function(on){pf();return o(on)};
 pf();
})();
/* PLAYER_AUTONEXT_XFADE_V1 */
(function(){
if(window.__mxf)return;window.__mxf=1;
var XF=3.0,X={on:0,from:null,to:null,i:-1,t0:0,tm:0,eq:0},SP=null,SESS=0,SRC=new WeakMap(),VOLOK=(function(){try{var q=new Audio();q.volume=.5;return Math.abs(q.volume-.5)<.01}catch(e){return false}})();
/* ---------- عناصر الصوت ---------- */
function newEl(id){
var a=document.createElement('audio');a.id=id;a.preload='metadata';a.style.display='none';
a.addEventListener('timeupdate',function(){if(a!==MU.au)return;mTick();xfCheck(a)});
a.addEventListener('loadedmetadata',function(){if(a===MU.au)mMeta()});
a.addEventListener('ended',function(){if(a===X.from){xfDone();return}if(a===MU.au)xfHard()});
a.addEventListener('play',function(){if(a===MU.au)mBtn()});
a.addEventListener('pause',function(){if(a===MU.au)mBtn()});
a.addEventListener('error',function(){if(a===MU.au)toast('⚠️ الملف مش بيتشغل')});
document.body.appendChild(a);return a}
function spare(){if(!SP||!SP.isConnected||SP===MU.au)SP=newEl('mau2');return SP}
/* ---------- الأغنية اللي بعدها ---------- */
function ensureQ(){if(MU.q.length)return;var l=(MU.vis&&MU.vis.length)?MU.vis:MU.songs;if(!l||!l.length)return;
MU.q=l.map(function(s){return s.id});MU.qi=MU.q.indexOf(MU.cur&&MU.cur.id);if(MU.qi<0)MU.qi=0}
function nextIdx(){var n=MU.q.length;if(n<1)return -1;
if(MU.rp==2)return MU.qi;
if(MU.sh&&n>1){var i=Math.floor(Math.random()*n);if(i==MU.qi)i=(i+1)%n;return i}
var j=MU.qi+1;if(j<n)return j;return MU.rp==1?0:-1}
/* ---------- الويب أوديو: بيتفتح بس لما يختار إعداد ---------- */
function srcOf(el){if(!MEA||!MEA.ctx)return null;var e=SRC.get(el);if(e&&e.ctx===MEA.ctx)return e.node;
try{var n=MEA.ctx.createMediaElementSource(el);SRC.set(el,{ctx:MEA.ctx,node:n});return n}catch(x){return null}}
function eqIn(){return MEA.mode==='flat'?MEA.an:MEA.bass}
function eqAdd(el){var n=srcOf(el);if(!n)return 0;try{n.connect(eqIn());return 1}catch(e){return 0}}
function rebind(el){if(!MEA||!MEA.ctx||MEA.ctx.state==='closed')return;
var n=srcOf(el);if(!n)return;try{MEA.src.disconnect()}catch(e){}MEA.src=n;MEA.mode='';try{mEqApply()}catch(e){}}
/* ---------- الانتقال الناعم ---------- */
function xfCheck(a){if(X.on)return;ensureQ();if(!MU.q.length)return;var d=a.duration;
if(!isFinite(d)||d<XF+2)return;if(d-a.currentTime<=XF)xfStart()}
function xfStart(){var f=MU.au;if(!f)return;var i=nextIdx();if(i<0)return;
if(!VOLOK&&!(MEA&&MEA.ctx&&MEA.ctx.state!=='closed'))return;
var t=spare();X.on=1;X.from=f;X.to=t;X.i=i;X.t0=Date.now();
X.eq=(MEA&&MEA.ctx&&MEA.ctx.state!=='closed')?eqAdd(t):0;
try{t.volume=0;t.src=auUrl(MU.q[i]);t.load();var p=t.play();if(p&&p.catch)p.catch(function(){xfAbort()})}catch(e){xfAbort();return}
X.tm=setInterval(xfRun,30);xfRun()}
function xfRun(){if(!X.on)return;var p=(Date.now()-X.t0)/(XF*1000);if(p>1)p=1;
var ea=Math.sin(p*Math.PI/2),eb=Math.cos(p*Math.PI/2);try{X.to.volume=ea;X.from.volume=eb}catch(x){}
if(p>=1)xfDone()}
function xfDone(){if(!X.on)return;X.on=0;clearInterval(X.tm);X.tm=0;
var f=X.from,t=X.to,i=X.i,wasEq=X.eq;X.from=X.to=null;X.eq=0;
try{f.pause();f.removeAttribute('src');f.load();f.volume=1}catch(e){}
try{t.volume=1}catch(e){}
MU.au=t;SP=f;MU.qi=i;var s=mSong(MU.q[i]);if(s)MU.cur=s;
if(MEA&&MEA.ctx&&MEA.ctx.state!=='closed'){
if(wasEq){var so=SRC.get(f),sn=SRC.get(t);
 if(so){try{so.node.disconnect()}catch(e){}}
 if(sn){MEA.src=sn.node;MEA.mode=mEqMode()}else rebind(t)}
else rebind(t)}
mPaint();mSave();mMarks();
if('mediaSession' in navigator){try{navigator.mediaSession.metadata=new MediaMetadata({title:MU.cur.title||'',artist:MU.cur.artist||''})}catch(e){}}}
function xfAbort(){if(!X.on)return;X.on=0;clearInterval(X.tm);X.tm=0;X.eq=0;
var t=X.to;X.from=X.to=null;
try{if(t){t.pause();t.removeAttribute('src');t.load();t.volume=0}}catch(e){}
try{if(MU.au)MU.au.volume=1}catch(e){}}
function xfHard(){ensureQ();if(MU.rp==2&&MU.au){try{MU.au.currentTime=0}catch(e){}var p=MU.au.play();if(p&&p.catch)p.catch(function(){});return}
var i=nextIdx();if(i<0){mBtn();mSave();return}MU.qi=i;mLoad(MU.q[i],0,true)}
/* ---------- الربط مع المشغل الأصلي ---------- */
mMakeAudio=function(){var a=newEl('mau');MU.au=a;return a};
var l0=mLoad;mLoad=function(id,pos,play){xfAbort();var r=l0(id,pos,play);try{if(MU.au)MU.au.volume=1}catch(e){}return r};
var s0=mStep;mStep=function(d){xfAbort();return s0(d)};
var p0=mPrev;mPrev=function(){xfAbort();return p0()};
var t0=mToggle;mToggle=function(){if(X.on)xfAbort();return t0()};
var k0=mSeek;mSeek=function(v){xfAbort();return k0(v)};
var q0=mStop;mStop=function(){xfAbort();try{if(SP){SP.pause();SP.removeAttribute('src');SP.load()}}catch(e){}return q0()};
/* ---------- الصوت الطبيعي: مفيش ويب أوديو غير لما هو يختار ---------- */
var mEqMode0=mEqMode;
mEqMode=function(){if(!SESS)return 'flat';var m=mEqMode0();return m==='loud'?'eq':m};
var ea=mEqApply;
mEqApply=function(){if(+MU.eq.g>1)MU.eq.g=1;return ea()};
var es=mEqSet;
mEqSet=function(k,v){SESS=1;if(k=='g'&&+v>100)v=100;return es(k,v)};
var ep=mEqPreset;
mEqPreset=function(k){SESS=1;return ep(k)};
var eo=mEqOpen;
mEqOpen=function(on){var r=eo(on);
if(on&&MU.eqwrap){
var g=$('#eqg');if(g&&+g.max>100)g.max='100';
if(!SESS){var n=document.createElement('div');n.className='speqnote';
n.textContent='الصوت شغال طبيعي — اختار إعداد علشان تفعّل المؤثر';
var sh=$('#speq');if(sh)sh.appendChild(n)}}
return r};
(function(){for(var i=0;i<MEQP.length;i++)if(MEQP[i].g>1)MEQP[i].g=1})();
/* ---------- سحب المشغل لتحت بدل ما الصفحة تتعمل ريفريش ---------- */
var STY=document.createElement('style');
STY.textContent='#spfull.open .spftop,#spfull.open .spfbody{touch-action:none}'
+'#spfull.open{overscroll-behavior:contain}'
+'html.nopull,html.nopull body{overscroll-behavior-y:contain}';
(document.head||document.documentElement).appendChild(STY);
var of=mOpenFull;
mOpenFull=function(on){var r=of(on);
var open=!!(MU.full&&MU.full.classList.contains('open'));
document.documentElement.classList.toggle('nopull',open);
if(MU.full&&!open){MU.full.style.transition='';MU.full.style.transform=''}
return r};
var DR={on:0,y0:0,dy:0,t0:0};
document.addEventListener('touchstart',function(e){
var f=MU.full;if(!f||!f.classList.contains('open'))return;
if(!e.touches||e.touches.length!==1)return;
var t=e.target;if(t&&t.closest&&(t.closest('.spfpanel')||t.closest('input')))return;
DR.on=1;DR.y0=e.touches[0].clientY;DR.dy=0;DR.t0=Date.now();
f.style.transition='none';
},{passive:true});
document.addEventListener('touchmove',function(e){
if(!DR.on)return;var f=MU.full;if(!f)return;
var dy=(e.touches&&e.touches[0]?e.touches[0].clientY:DR.y0)-DR.y0;
if(dy<0)dy=0;DR.dy=dy;
f.style.transform='translateY('+dy+'px)';
if(e.cancelable)e.preventDefault();
},{passive:false});
function drEnd(){
if(!DR.on)return;DR.on=0;var f=MU.full;if(!f)return;
var h=f.offsetHeight||window.innerHeight||600;
var dt=Math.max(1,Date.now()-DR.t0),v=DR.dy/dt;
var close=DR.dy>Math.min(150,h*0.24)||(DR.dy>70&&v>0.55);
if(DR.dy>10){var sw=function(ev){ev.stopPropagation();ev.preventDefault();
document.removeEventListener('click',sw,true)};
document.addEventListener('click',sw,true);
setTimeout(function(){document.removeEventListener('click',sw,true)},450)}
if(close){f.style.transition='transform .22s ease-out';f.style.transform='translateY(100%)';
setTimeout(function(){mOpenFull(0);f.style.transition='';f.style.transform=''},210)}
else{f.style.transition='transform .3s cubic-bezier(.2,.9,.25,1)';f.style.transform='';
setTimeout(function(){if(MU.full&&MU.full.classList.contains('open'))MU.full.style.transition=''},320)}}
document.addEventListener('touchend',drEnd,{passive:true});
document.addEventListener('touchcancel',drEnd,{passive:true});
window.mxfState=function(){return {on:X.on,qi:MU.qi,cur:MU.cur&&MU.cur.id,au:MU.au&&MU.au.volume,
sp:X.to?X.to.volume:(SP?SP.volume:null),ct:MU.au&&+MU.au.currentTime.toFixed(2),
dur:MU.au&&+((MU.au.duration||0).toFixed(2)),spct:X.to?+X.to.currentTime.toFixed(2):null,
playing:!!(MU.au&&!MU.au.paused),mea:!!MEA,sess:SESS,comp:!!(MEA&&MEA.comp),
gain:MEA?MEA.gain.gain.value:null,meaEl:!!(MEA&&MEA.src&&MEA.src.mediaElement===MU.au),
auds:document.querySelectorAll('audio').length}};
})();
</script><style id="sk3">#spfull input[type=range]{border:0;filter:brightness(calc(1 + .35*var(--a,0)));background:linear-gradient(90deg,#7fb9f6,#cfe6ff 55%,#e9a458) 6.5px center/calc((100% - 13px)*var(--f,0)) calc(4px + 3px*var(--a,0)) no-repeat,linear-gradient(#fff3,#fff3) 6.5px center/calc(100% - 13px) 4px no-repeat;border-radius:99px}#spfull input[type=range]::-webkit-slider-runnable-track{height:4px;background:none;border:0}#spfull input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:13px;height:13px;border:0;border-radius:50%;background:linear-gradient(165deg,#fff,#dceaf9);margin-top:-4.5px;box-shadow:0 0 0 3px #ffffff29,0 0 calc(10px + 9px*var(--a,0)) 2px #8ec1f8b3,0 0 20px 7px #d59a5c47,0 2px 6px #0006;transition:transform .16s var(--ease),box-shadow .2s}#spfull input[type=range]:active::-webkit-slider-thumb{transform:scale(1.45);box-shadow:0 0 0 4px #ffffff33,0 0 14px 4px #8ec1f8d9,0 0 26px 10px #d59a5c66}#spmini .spbar{height:calc(3px + 2px*var(--a,0));overflow:visible}#spmini .spbar i{position:relative;filter:brightness(calc(1 + .5*var(--a,0)));background:linear-gradient(270deg,#7fb9f6,#cfe6ff 55%,#e9a458);box-shadow:0 0 6px #8ec1f88c}#spmini .spbar i::after{content:"";position:absolute;left:-4px;top:50%;width:8px;height:8px;margin-top:-4px;border-radius:50%;background:#fff;box-shadow:0 0 6px 2px #8ec1f8b3,0 0 12px 4px #d59a5c47}[data-theme=light] #spmini .spbar i::after{box-shadow:0 0 0 1px #1d63b859,0 0 6px 2px #8ec1f8b3,0 0 12px 4px #d59a5c47}</style><script id="sk3js">(function(){function f(){var s=document.getElementById("spfSeek");if(s)s.style.setProperty("--f",(s.value||0)/1000)}function h(e){if(e.target&&e.target.id=="spfSeek")f()}document.addEventListener("input",h,true);document.addEventListener("change",h,true);document.addEventListener("click",function(){setTimeout(f,0)},true);var o=new MutationObserver(function(){var a=document.getElementById("mau");if(!a)return;o.disconnect();["timeupdate","seeked","loadedmetadata","durationchange","play","pause"].forEach(function(t){a.addEventListener(t,f)});f()});o.observe(document.body,{childList:true});var A=0,R=0,LQ=-1,P=CanvasRenderingContext2D.prototype,F=P.fillRect;P.fillRect=function(x,y,w,h){var c=this.canvas;if(c&&(c.id=="spViz"||c.id=="spListViz")&&h>R)R=h;return F.apply(this,arguments)};setInterval(function(){if(document.hidden)return;var st=null;try{st=window.mxfState?window.mxfState():null}catch(e){}var t=0;if(st&&st.mea&&st.playing){t=(R-14)/34;t=t<0?0:t>1?1:t}R=0;A=t>A*.72?t:A*.72;var Qn=Math.round(A*16)/16;if(Qn!==LQ){LQ=Qn;var qs=Qn.toFixed(3),qm=document.getElementById("spmini"),qf=document.getElementById("spfull");if(qm)qm.style.setProperty("--a",qs);if(qf)qf.style.setProperty("--a",qs)}},100)})();</script><style id="pol2">*{-webkit-tap-highlight-color:transparent}h1,h2,h3{letter-spacing:-.021em;line-height:1.24}.ei{width:1.05em;height:1.05em;display:inline-block;vertical-align:-.14em;flex:none}.ei svg{width:100%;height:100%;display:block;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}#view.enter>*:nth-child(2){animation-delay:.04s}#view.enter>*:nth-child(n+3){animation-delay:.08s}#view.enter .item,#view.enter .sprow{animation:rise .45s var(--ease) both}.card,.item,.sprow{transition:transform .4s var(--spring),box-shadow .4s var(--ease),background .3s}@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-delay:0s!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}</style><script id="pol2js">(function(){var M={"📚":"<path d=\"M4 4.5h6a2.5 2.5 0 0 1 2 2v13a2 2 0 0 0-2-1.5H4z\"/><path d=\"M20 4.5h-6a2.5 2.5 0 0 0-2 2v13a2 2 0 0 1 2-1.5h6z\"/>","💸":"<rect x=\"2.5\" y=\"6\" width=\"19\" height=\"12\" rx=\"2.4\"/><circle cx=\"12\" cy=\"12\" r=\"2.6\"/><path d=\"M6 9.5v5M18 9.5v5\"/>","📍":"<path d=\"M12 21s7-6.1 7-11a7 7 0 1 0-14 0c0 4.9 7 11 7 11z\"/><circle cx=\"12\" cy=\"10\" r=\"2.6\"/>","🕌":"<path d=\"M4 21V11a8 8 0 0 1 16 0v10\"/><path d=\"M9 21v-5a3 3 0 0 1 6 0v5\"/><path d=\"M2 21h20\"/>","🎵":"<circle cx=\"7\" cy=\"17.5\" r=\"2.8\"/><circle cx=\"18\" cy=\"15\" r=\"2.8\"/><path d=\"M9.8 17.5V6.5l11-2v10.5\"/>","🏆":"<path d=\"M7 4h10v4a5 5 0 0 1-10 0z\"/><path d=\"M7 5.5H4.6a2.4 2.4 0 0 0 2.4 4M17 5.5h2.4a2.4 2.4 0 0 1-2.4 4M12 13v3.4M8.6 20h6.8\"/>","⚠":"<path d=\"M12 4 3 20h18zM12 9.5v4M12 16.6v.1\"/>","📝":"<path d=\"M5 3.5h8L19 9.5v11H5z\"/><path d=\"M13 3.5v6h6\"/>","🎓":"<path d=\"M3 9.4 12 5l9 4.4-9 4.4z\"/><path d=\"M7 11.4v4.6c0 1.2 2.2 2.1 5 2.1s5-.9 5-2.1v-4.6\"/>"};Object.assign(M,{"🏠":'<path d="M3.5 11.2 12 4l8.5 7.2"/><path d="M5.6 9.8V20h12.8V9.8"/><path d="M10 20v-5.2h4V20"/>',"☰":'<path d="M4 7h16M4 12h16M4 17h16"/>',"🔔":'<path d="M6 17v-6a6 6 0 0 1 12 0v6l1.6 2H4.4z"/><path d="M10 21.2h4"/>',"⚡":'<path d="M13 2.5 5 13.5h6l-1 8 8-11h-6z"/>',"📲":'<rect x="7" y="2.5" width="10" height="19" rx="2.2"/><path d="M11 18.5h2"/>',"🗑":'<path d="M4.5 7h15M9.5 7V4.5h5V7M6.5 7l.8 12.5h9.4L17.5 7"/>',"⚠":'<path d="M12 3.8 2.8 19.6h18.4z"/><path d="M12 10v4.4M12 17.2v.1"/>',"📊":'<path d="M5 20V11M12 20V4M19 20v-6"/>',"🧮":'<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M8.5 7.5h7M9 12h.01M12 12h.01M15 12h.01M9 16h.01M12 16h.01M15 16h.01"/>',"🌐":'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/>',"✨":'<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M18.5 15.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>',"⚙":"<path d=\"M4 7h9M17.5 7H20M4 12h2.5M11 12h9M4 17h9M17.5 17H20\"/><circle cx=\"15.2\" cy=\"7\" r=\"1.9\"/><circle cx=\"8.7\" cy=\"12\" r=\"1.9\"/><circle cx=\"15.2\" cy=\"17\" r=\"1.9\"/>","☀":"<circle cx=\"12\" cy=\"12\" r=\"4.1\"/><path d=\"M12 2.6v2.3M12 19.1v2.3M2.6 12h2.3M19.1 12h2.3M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M18.7 5.3l-1.6 1.6M6.9 17.1l-1.6 1.6\"/>","🌙":"<path d=\"M20 14.6A8.6 8.6 0 0 1 9.4 4 8.6 8.6 0 1 0 20 14.6z\"/>","▶":"<path d=\"M7.5 4.6v14.8L20 12z\"/>","⏸":"<path d=\"M9 4.6v14.8M15.5 4.6v14.8\"/>","✅":"<path d=\"m4.4 12.4 4.8 4.8L20 6.6\" stroke=\"#2fbf71\"/>"});var K=Object.keys(M).join(""),RE=new RegExp("["+K+"]","gu"),HAS=new RegExp("["+K+"]","u");var STRIP=/[\uFE0F\u2B00-\u2BFF\u2600-\u27BF\uD83C-\uDBFF\uDC00-\uDFFF]/g;function fix(n){var s=n.nodeValue;if(!s||!HAS.test(s))return;var f=document.createDocumentFragment(),i=0,m;RE.lastIndex=0;while((m=RE.exec(s))){var t=s.slice(i,m.index).replace(STRIP,"");if(t)f.appendChild(document.createTextNode(t));var w=document.createElement("span");w.className="ei";w.innerHTML="<svg viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\">"+M[m[0]]+"</svg>";f.appendChild(w);i=m.index+m[0].length}var t=s.slice(i).replace(STRIP,"");if(t)f.appendChild(document.createTextNode(t));n.parentNode.replaceChild(f,n)}function walk(r){var w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT,null),n,a=[];while((n=w.nextNode())){var p=n.parentNode;if(p&&/^(SCRIPT|STYLE|TEXTAREA|svg)$/i.test(p.nodeName))continue;a.push(n)}for(var i=0;i<a.length;i++)fix(a[i])}walk(document.body);var T=0,Qd=[],ob=new MutationObserver(function(ms){for(var i=0;i<ms.length;i++){var ad=ms[i].addedNodes;for(var j=0;j<ad.length;j++){var nd=ad[j];if(nd.nodeType===1||nd.nodeType===3)Qd.push(nd)}}if(T||!Qd.length)return;T=setTimeout(function(){T=0;var q=Qd;Qd=[];ob.disconnect();for(var k=0;k<q.length;k++){var n=q[k];if(!n.isConnected)continue;if(n.nodeType===3){var pn=n.parentNode;if(pn&&!/^(SCRIPT|STYLE|TEXTAREA|svg)$/i.test(pn.nodeName))fix(n)}else walk(n)}ob.observe(document.body,{childList:true,subtree:true})},30)});ob.observe(document.body,{childList:true,subtree:true})})();</script><style id="pg1">.spmore{display:block;width:100%;margin:.45rem 0 .1rem;padding:.6rem;border:1px dashed var(--line);border-radius:.9rem;background:transparent;color:var(--mut);font:inherit;font-size:.8rem}.sprow.new{animation:rise .42s var(--ease) both}</style><script id="pg1js">(function(){function mMore(n){return n>MU.pg?'<button class="spmore" id="mMore" onclick="mMoreGo()">+ '+(n-MU.pg)+' أغنية</button>':''}function mMoreGo(){var el=$('#splist');if(!el||!MU.vis)return;var b=$('#mMore'),f=MU.pg;MU.pg=Math.min(MU.pg+60,MU.vis.length);if(b)b.remove();el.insertAdjacentHTML("beforeend",mRows(MU.vis.slice(f,MU.pg),!!MU.open).replace(/class="sprow/g,'class="sprow new'));var w=document.createElement("div");w.innerHTML=mMore(MU.vis.length);while(w.firstChild)el.appendChild(w.firstChild);mMoreObs()}function mMoreObs(){var b=$('#mMore');if(!b||!window.IntersectionObserver)return;var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){o.disconnect();mMoreGo()}},{rootMargin:"700px 0px"});o.observe(b)}window.mMore=mMore;window.mMoreGo=mMoreGo;window.mMoreObs=mMoreObs})();</script>
<style id="v5css">
/* ===================== V5 ===================== */
/* ---------- الخط ---------- */
:root{
#bcsync{position:fixed;top:0;left:0;right:0;height:3px;z-index:99;background:linear-gradient(90deg,transparent,var(--pri),var(--pri2,var(--pri)),transparent);background-size:200% 100%;animation:bcs 1.1s linear infinite;pointer-events:none}
#bcsync i{display:none}
@keyframes bcs{0%{background-position:200% 0}100%{background-position:-200% 0}}
--font:"Cairo","Tajawal","Almarai","IBM Plex Sans Arabic","Noto Sans Arabic","Noto Kufi Arabic","SF Arabic","Geeza Pro","Segoe UI",Tahoma,system-ui,-apple-system,Roboto,Arial,sans-serif;
--font-naskh:"Amiri Quran","Amiri","Scheherazade New","Noto Naskh Arabic","Traditional Arabic","Geeza Pro","Segoe UI",Tahoma,serif}
html{-webkit-text-size-adjust:100%;text-size-adjust:100%}
body{font-family:var(--font);line-height:1.75;font-kerning:normal;text-rendering:optimizeLegibility;font-feature-settings:"kern","liga","calt"}
button,input,select,textarea{font-family:inherit}
/* الحروف العربية بتتوصّل ببعض: ممنوع letter-spacing سالب */
h1,h2,h3,.sphero h2,.spftitle h2,.spt,.tag{letter-spacing:0!important}
h1,h2,h3{line-height:1.5}
h1{padding-block:.08em}
.kpi,.timer,.big,.spftimes,.speqr small{font-variant-numeric:lining-nums tabular-nums;line-height:1.25}
.btn,.chip,.spchip,nav button,.opt{line-height:1.55}
.q{line-height:2}
.az p,.quran{font-family:var(--font-naskh);line-height:2.15;font-size:1.18rem;text-align:justify;text-justify:inter-word}
.quran{font-size:1.32rem;line-height:2.4}
.quran small{font-family:var(--font);font-size:.7rem;opacity:.75;white-space:nowrap}
.mut,small{line-height:1.6}

/* ---------- أداء: الخلفية كانت بتعمل blur على طبقة ضخمة كل فريم ---------- */
body::before{filter:none}
body.mfull header .logo,body.mfull .tag::after{animation-play-state:paused}

/* ---------- عمق وواقعية ---------- */
.card{position:relative;box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 .12rem .35rem rgba(0,0,0,.16),0 .9rem 2rem var(--sh)}
.card::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;background:linear-gradient(135deg,rgba(255,255,255,.065),transparent 36%)}
[data-theme=light] .card{box-shadow:inset 0 1px 0 #fff,0 .1rem .3rem rgba(84,54,24,.08),0 .9rem 2rem var(--sh)}
[data-theme=light] .card::before{background:linear-gradient(135deg,rgba(255,255,255,.7),transparent 40%)}
.item,.az,.sprow{box-shadow:inset 0 1px 0 rgba(255,255,255,.05)}
.btn{background-size:170% 170%;background-position:0 0;transition:transform .35s var(--spring),background-position .7s var(--ease),box-shadow .3s,opacity .5s;box-shadow:0 .35rem 1rem rgba(42,99,176,.28),inset 0 1px 0 rgba(255,255,255,.22)}
.btn:hover{background-position:100% 100%}
.btn.sec,.btn.ok,.btn.bad{background-size:auto}
.btn:active{box-shadow:0 .1rem .4rem rgba(42,99,176,.25),inset 0 2px 4px rgba(0,0,0,.18)}
.chip,.spchip{box-shadow:inset 0 1px 0 rgba(255,255,255,.08)}
.chip.on{animation:chipOn .5s var(--spring)}
@keyframes chipOn{0%{transform:scale(.88)}60%{transform:scale(1.07)}100%{transform:scale(1)}}
header .logo{animation:bob 5s ease-in-out infinite}
.authbox .alogo{animation:bounceIn .9s var(--spring) both,bob 4.5s ease-in-out 1s infinite}
nav button.on span{animation:navJump .6s var(--spring)}
@keyframes navJump{0%{transform:translateY(0) scale(1)}35%{transform:translateY(-.45rem) scale(1.3)}100%{transform:translateY(-.1rem) scale(1.2)}}
.bar i{position:relative;overflow:hidden}
.bar i::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.38),transparent);transform:translateX(-110%);animation:barShine 3s ease-in-out infinite}
@keyframes barShine{55%,100%{transform:translateX(110%)}}
.alert.bad{animation:pulseb 2.4s ease-in-out infinite,alertIn .5s var(--spring) both}
.alert{animation:alertIn .5s var(--spring) both}
@keyframes alertIn{from{opacity:0;transform:translateY(-10px) scale(.97)}to{opacity:1;transform:none}}
.big{transition:transform .4s var(--spring),box-shadow .4s}
.big:active{box-shadow:0 0 0 .9rem rgba(90,160,242,.12),0 .4rem 1.4rem rgba(90,160,242,.35)}
.empty{animation:fadeUp .8s var(--ease) both}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}

/* ---------- شريط التحميل ---------- */
#tbar{position:fixed;top:0;left:0;right:0;height:3px;z-index:70;pointer-events:none;opacity:0;transition:opacity .25s;
background:linear-gradient(90deg,transparent,var(--pri),var(--pri2),transparent) no-repeat;background-size:45% 100%}
#tbar.on{opacity:1;animation:tbar 1.1s linear infinite}
@keyframes tbar{from{background-position:-45% 0}to{background-position:145% 0}}
#view.loading{opacity:.55}

/* ---------- انفجار صغير لما تخلص درس ---------- */
.burst{position:fixed;width:7px;height:7px;margin:-3px 0 0 -3px;border-radius:50%;pointer-events:none;z-index:60;background:var(--c,#6fb2f2);animation:burst .75s cubic-bezier(.1,.7,.3,1) forwards}
@keyframes burst{from{opacity:1;transform:translate(0,0) scale(1)}to{opacity:0;transform:translate(var(--bx),var(--by)) scale(.2)}}

/* ---------- المشغل ---------- */
.eqb{position:absolute;inset:0;z-index:2;display:none;align-items:flex-end;justify-content:center;gap:3px;padding-bottom:26%;background:rgba(0,0,0,.45)}
.sprow.cur .eqb{display:flex}
.eqb i{display:block;width:3px;height:52%;border-radius:2px;background:#fff;transform-origin:bottom;transform:scaleY(.28)}
body.mplaying .sprow.cur .eqb i{animation:eqb .85s ease-in-out infinite}
.eqb i:nth-child(2){animation-delay:-.28s!important}
.eqb i:nth-child(3){animation-delay:-.57s!important}
@keyframes eqb{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}
#spmini .spart{transition:border-radius .6s var(--ease)}
body.mplaying #spmini .spart{border-radius:50%;animation:vinyl 12s linear infinite}
body.mfull #spmini .spart{animation-play-state:paused}
@keyframes vinyl{to{transform:rotate(360deg)}}
.spfplay{position:relative}
.spfplay::after{content:"";position:absolute;inset:0;border-radius:50%;border:2px solid rgba(255,255,255,.6);opacity:0;pointer-events:none}
body.mplaying .spfplay::after{animation:pring 2.2s ease-out infinite}
@keyframes pring{0%{transform:scale(1);opacity:.7}100%{transform:scale(1.6);opacity:0}}
#spfull #spfCover{transform:scale(calc(1 + .022*var(--a,0)));transition:transform .25s ease-out}
body.mplaying #spfCover img{transform-origin:50% 40%;animation:kb 28s ease-in-out infinite alternate}
@keyframes kb{from{transform:scale(1.02)}to{transform:scale(1.13) translate3d(-1.5%,-1%,0)}}
.spchip.on,.spplay{animation:chipOn .5s var(--spring)}

/* ---------- اختيار المؤثرات في الإعدادات ---------- */
.seg.s3{grid-template-columns:repeat(3,1fr)}

/* ---------- وضع الأداء (للموبايلات الضعيفة / لو الصوت بيقطّع) ---------- */
.lite body::before,.lite body::after,.lite #orbs i,.lite header .logo,.lite .tag::after,.lite .bar i::after,.lite .authbox .alogo,.lite body.mplaying #spmini .spart,.lite body.mplaying #spfCover img,.lite body.mplaying .spfplay::after{animation:none!important}
.lite #orbs{display:none}
.lite *,.lite *::before,.lite *::after{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}
.lite #spmini,.lite .speq,.lite .spsearch,.lite .spchip,.lite .spcard,.lite .spadd,.lite .sprow{background:var(--card2)}
.lite #spfull .spfpanel{background:rgba(10,8,6,.86)}
.lite .card{box-shadow:0 .4rem 1rem var(--sh)}
.lite .card::before{display:none}
.lite #spfull #spfCover{transform:none}

@media (prefers-reduced-motion:reduce){#orbs i,.bar i::after,header .logo,.eqb i,.spfplay::after,#spfCover img,#spmini .spart{animation:none!important}}

/* ===================== البروفايل ===================== */
.avt{padding:0;overflow:hidden;border:2px solid var(--line)}
.avt img,.avt .avl{width:100%;height:100%;object-fit:cover;border-radius:50%}
.avl{display:grid;place-items:center;font-weight:800;font-size:.95rem;color:#fff;text-shadow:0 1px 2px rgba(0,0,0,.3)}
.pfhead{display:flex;align-items:center;gap:1rem}
.pfav{position:relative;width:5.6rem;height:5.6rem;flex:none;border-radius:50%;padding:0;background:none;border:0}
.pfin{display:block;width:100%;height:100%;border-radius:50%;overflow:hidden;box-shadow:0 0 0 3px var(--card),0 0 0 5px var(--pri),0 .5rem 1.2rem rgba(0,0,0,.35)}
.pfin img,.pfin .avl{width:100%;height:100%;object-fit:cover;font-size:1.8rem}
.pfcam{position:absolute;bottom:-.15rem;inset-inline-end:-.15rem;width:1.9rem;height:1.9rem;border-radius:50%;display:grid;place-items:center;font-style:normal;font-size:.9rem;background:var(--pri);border:2px solid var(--card);box-shadow:0 .2rem .6rem rgba(0,0,0,.35)}
.pfwho{display:grid;gap:.15rem;min-width:0}
.pfwho b{font-size:1.2rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.pfbio{color:var(--mut);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
textarea{resize:none;min-height:4.2rem;line-height:1.7}
input:focus,textarea:focus{box-shadow:0 0 0 .22rem rgba(90,160,242,.22)}

/* ===================== حركة زي iOS ===================== */
:root{--ease:cubic-bezier(.32,.72,0,1);--spring:cubic-bezier(.34,1.5,.64,1)}
html{overscroll-behavior-y:contain}
body{-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}
button,a,input,select,textarea,label,.item,.sprow,.chip,.spchip,nav{touch-action:manipulation}
@keyframes iosIn{from{opacity:0;transform:translate3d(0,16px,0) scale(.985)}to{opacity:1;transform:none}}
#view.enter>*{animation:iosIn .55s var(--ease) both}
#view.enter>*:nth-child(4){animation-delay:.10s}
#view.enter>*:nth-child(5){animation-delay:.13s}
#view.enter>*:nth-child(6){animation-delay:.16s}
#view.enter>*:nth-child(7){animation-delay:.19s}
#view.enter>*:nth-child(n+8){animation-delay:.22s}
.item,.sprow,.chip,.spchip,.opt,.ic,.pfav{transition:transform .5s var(--spring),background-color .25s,box-shadow .3s,opacity .3s}
.item:active,.sprow:active,.chip:active,.spchip:active,.opt:active,.ic:active,.pfav:active{transform:scale(.95);transition-duration:.1s}
/* البلور على عناصر القوائم الصغيرة كان بيتقل السكرول، الزجاج بيفضل على المشغل والـ EQ بس */
.spchip,.spsearch,.spadd,.spcard,.speq{-webkit-backdrop-filter:none;backdrop-filter:none}
.sprow{content-visibility:auto;contain-intrinsic-size:auto 4.3rem}

header .logo.hasav{padding:0;overflow:hidden;cursor:pointer;border-radius:50%;box-shadow:0 0 0 2px var(--pri),0 .3rem .9rem rgba(0,0,0,.35)}
header .logo.hasav img{width:100%;height:100%;object-fit:cover;border-radius:50%;display:block}
.tag{white-space:nowrap}

</style>
<script id="v5js">
(function(){
"use strict";
/* ---------- شريط التحميل ---------- */
try{
 var tb=document.createElement('div');tb.id='tbar';tb.setAttribute('aria-hidden','true');document.body.appendChild(tb);
}catch(e){}

/* ---------- وضع الأداء ---------- */
function fxMode(){
 var m='';
 try{m=(typeof ST==='object'&&ST&&ST.fx)||localStorage.getItem('fx')||''}catch(e){}
 return (m==='full'||m==='lite')?m:'auto';
}
function applyFx(){
 var m=fxMode(),lite=m==='lite'||(m==='auto'&&(!!window.__lowfps||!!window.__weak));
 document.documentElement.classList.toggle('lite',lite);
}
window.setFx=function(v){
 if(v!=='full'&&v!=='lite')v='auto';
 try{localStorage.setItem('fx',v)}catch(e){}
 try{setSet('fx',v)}catch(e){}
 applyFx();
 document.querySelectorAll('#fxcard [data-fx]').forEach(function(b){b.classList.toggle('on',b.dataset.fx===v)});
 try{toast(v==='lite'?'⚡ المؤثرات الخفيفة شغالة':v==='full'?'✨ المؤثرات الكاملة شغالة':'🔄 تلقائي حسب سرعة جهازك')}catch(e){}
};
var ap0=applyPrefs;
applyPrefs=function(){var r=ap0.apply(this,arguments);applyFx();return r};
applyFx();
/* قياس سرعة الفريمات بعد السبلاش: لو الجهاز تعبان نخفف المؤثرات لوحده (حماية للصوت) */
setTimeout(function(){
 var n=0,t0=0,done=0;
 function f(t){
  if(done)return;if(!t0)t0=t;n++;
  if(t-t0>1500){done=1;window.__lowfps=(n/((t-t0)/1000))<38;applyFx();return}
  requestAnimationFrame(f)}
 requestAnimationFrame(f);
},2700);

/* ---------- البروفايل ---------- */
function initials(n){n=(n||'').trim();if(!n)return '👤';var p=n.split(/\s+/);return (p[0][0]||'')+(p[1]?p[1][0]:'')}
function hue(n){var h=0;for(var i=0;i<n.length;i++)h=(h*31+n.charCodeAt(i))%360;return h}
function avInner(){
 if(ME&&ME.avatar_ver>0)return '<img alt="" src="/api/avatar?v='+ME.avatar_ver+'">';
 var n=(ME&&ME.display_name)||'',h=hue(n);
 return '<span class="avl" style="background:linear-gradient(135deg,hsl('+h+',62%,52%),hsl('+((h+40)%360)+',66%,40%))">'+esc(initials(n))+'</span>';
}
function paintAvatar(){
 var lg=document.querySelector('header .logo');
 if(lg){
  if(ME&&ME.avatar_ver>0){lg.classList.add('hasav');lg.innerHTML='<img alt="" src="/api/avatar?v='+ME.avatar_ver+'">';lg.onclick=function(){go('settings')}}
  else{lg.classList.remove('hasav');lg.textContent='🎓';lg.onclick=null}
 }
 var p=document.getElementById('pfavin');if(p)p.innerHTML=avInner();
}
var draft=null;
function profileCard(){
 var d=draft||ME;
 return '<div class="card" id="pfcard"><div class="pfhead"><button class="pfav" onclick="document.getElementById(\'pfile\').click()" aria-label="تغيير الصورة"><span class="pfin" id="pfavin">'+avInner()+'</span><i class="pfcam">📷</i></button>'
 +'<div class="pfwho"><b>'+esc(ME.display_name)+'</b><small dir="ltr">@'+esc(ME.username)+'</small>'+(ME.bio?'<small class="pfbio">'+esc(ME.bio)+'</small>':'')+'</div></div>'
 +'<input type="file" id="pfile" accept="image/*" hidden onchange="pfPick(this)">'
 +'<div class="grid" style="margin-top:.8rem">'
 +'<label class="l">الاسم</label><input id="pfn" maxlength="40" value="'+esc(d.display_name||'')+'" autocomplete="name">'
 +'<label class="l">رقم التليفون</label><input id="pfp" type="tel" inputmode="tel" dir="ltr" maxlength="20" placeholder="01xxxxxxxxx" value="'+esc(d.phone||'')+'" autocomplete="tel">'
 +'<label class="l">الإيميل</label><input id="pfe" type="email" inputmode="email" dir="ltr" maxlength="120" placeholder="name@example.com" value="'+esc(d.email||'')+'" autocomplete="email">'
 +'<label class="l">نبذة عنك</label><textarea id="pfb" maxlength="160" rows="2" placeholder="جملة عن نفسك...">'+esc(d.bio||'')+'</textarea>'
 +'<div class="grid g2"><button class="btn" id="pfsave" onclick="pfSave()">حفظ البيانات</button>'+(ME.avatar_ver>0?'<button class="btn sec" onclick="pfRemove()">مسح الصورة</button>':'<button class="btn sec" onclick="document.getElementById(\'pfile\').click()">إضافة صورة</button>')+'</div></div></div>';
}
function pfRefreshCard(keep){
 var c=document.getElementById('pfcard');if(!c)return;
 if(keep){var g=function(i){var e=document.getElementById(i);return e?e.value:''};draft={display_name:g('pfn'),phone:g('pfp'),email:g('pfe'),bio:g('pfb')}}
 c.outerHTML=profileCard();draft=null;
}
window.pfPick=async function(inp){
 var f=inp.files&&inp.files[0];inp.value='';if(!f)return;
 if(!/^image\//.test(f.type)){toast('⚠️ اختار صورة');return}
 try{
  var bmp;
  try{bmp=await createImageBitmap(f,{imageOrientation:'from-image'})}
  catch(e){bmp=await new Promise(function(res,rej){var im=new Image(),u=URL.createObjectURL(f);im.onload=function(){URL.revokeObjectURL(u);res(im)};im.onerror=rej;im.src=u})}
  var w=bmp.width||bmp.naturalWidth,h=bmp.height||bmp.naturalHeight,m=Math.min(w,h),S=320;
  var c=document.createElement('canvas');c.width=c.height=S;
  var x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,S,S);x.imageSmoothingQuality='high';
  x.drawImage(bmp,(w-m)/2,(h-m)/2,m,m,0,0,S,S);
  var r=await api('account/avatar','POST',{data:c.toDataURL('image/jpeg',.86)});
  ME=Object.assign({},ME,r);paintAvatar();pfRefreshCard(true);toast('✅ اتغيرت الصورة');
 }catch(e){toast('⚠️ '+(e&&e.message?e.message:'الصورة مش مقبولة'))}
};
window.pfRemove=async function(){
 if(!await ask('تمسح صورة البروفايل؟','مسح'))return;
 try{var r=await api('account/avatar','POST',{remove:true});ME=Object.assign({},ME,r);paintAvatar();pfRefreshCard(true);toast('اتمسحت الصورة')}
 catch(e){toast('⚠️ '+e.message)}
};
window.pfSave=async function(){
 var dn=val('pfn');if(!dn)return toast('اكتب الاسم');
 var btn=document.getElementById('pfsave');if(btn)btn.disabled=true;
 try{
  var r=await api('account/profile','POST',{display_name:dn,phone:val('pfp'),email:val('pfe'),bio:document.getElementById('pfb').value.trim()});
  ME=Object.assign({},ME,r);
  document.getElementById('hello').textContent='أهلاً '+ME.display_name;
  paintAvatar();pfRefreshCard(false);toast('✅ اتحفظت بياناتك');
 }catch(e){toast('⚠️ '+e.message);if(btn)btn.disabled=false}
};
var en0=enterApp;
enterApp=async function(){
 try{ME=Object.assign({},ME,await api('account/profile'))}catch(e){}
 paintAvatar();
 try{var qt=new URLSearchParams(location.search).get('tab');if(qt&&VIEWS[qt]){localStorage.setItem('fox_tab',qt);history.replaceState(null,'',location.pathname)}}catch(e){}
 return en0.apply(this,arguments);
};

/* ---------- الإعدادات: بروفايل فوق + المؤثرات تحت ---------- */
var s0=VIEWS.settings;
VIEWS.settings=function(){
 var r=s0.apply(this,arguments),m=fxMode(),v=V();
 try{
  var first=v.firstElementChild;
  if(first&&first.querySelector&&first.querySelector('#sdn'))first.remove();
  v.insertAdjacentHTML('afterbegin',profileCard());
  v.insertAdjacentHTML('beforeend','<div class="card" id="fxcard"><h3>✨ المؤثرات والأداء</h3>'
   +'<div class="seg s3"><button data-fx="auto" class="'+(m==='auto'?'on':'')+'" onclick="setFx(\'auto\')">تلقائي</button>'
   +'<button data-fx="full" class="'+(m==='full'?'on':'')+'" onclick="setFx(\'full\')">كاملة</button>'
   +'<button data-fx="lite" class="'+(m==='lite'?'on':'')+'" onclick="setFx(\'lite\')">خفيفة</button></div>'
   +'<p class="mut" style="margin:.6rem 0 0">لو الصوت بيقطّع أو الموبايل بيهنج، اختار «خفيفة» — بتقفل الحركة الخلفية والزجاج المطفي وبتسيب الصوت لوحده.</p></div>');
 }catch(e){}
 return r};

/* ---------- شريط التحميل لما الصفحة تجيب بيانات ---------- */
var lc=0,lt=0,lf=0;
function loadOn(){
 lc++;
 clearTimeout(lt);
 lt=setTimeout(function(){var v=V(),b=document.getElementById('tbar');if(v)v.classList.add('loading');if(b)b.classList.add('on')},140);
 clearTimeout(lf);lf=setTimeout(function(){loadOff(1)},9000);
}
function loadOff(force){
 if(force)lc=0;else lc=Math.max(0,lc-1);
 if(lc)return;
 clearTimeout(lt);clearTimeout(lf);
 var v=V(),b=document.getElementById('tbar');if(v)v.classList.remove('loading');if(b)b.classList.remove('on');
}
Object.keys(VIEWS).forEach(function(k){
 var f=VIEWS[k];
 VIEWS[k]=function(){
  var r=f.apply(this,arguments);
  if(r&&typeof r.then==='function'){loadOn();r.then(function(){loadOff()},function(){loadOff()})}
  return r}});

/* ---------- انفجار صغير لما تعلّم درس ---------- */
document.addEventListener('change',function(e){
 var t=e.target;
 if(!t||t.type!=='checkbox'||!t.checked||!t.closest||!t.closest('.item'))return;
 if(document.documentElement.classList.contains('lite'))return;
 var r=t.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2,cols=['#6fb2f2','#d59a5c','#4fb783','#8ec1f8','#e0a94a'];
 for(var i=0;i<10;i++){
  var p=document.createElement('i'),a=i/10*6.2832+Math.random()*.5,d=26+Math.random()*30;
  p.className='burst';p.style.left=cx+'px';p.style.top=cy+'px';
  p.style.setProperty('--bx',(Math.cos(a)*d).toFixed(1)+'px');p.style.setProperty('--by',(Math.sin(a)*d).toFixed(1)+'px');
  p.style.setProperty('--c',cols[i%cols.length]);
  document.body.appendChild(p);setTimeout((function(n){return function(){n.remove()}})(p),800)}
},true);

/* ---------- المشغل: أعمدة الإيكولايزر على الأغنية الشغالة + حالة التشغيل ---------- */
var a0=mArt;
mArt=function(s,l){return a0(s,l)+(l?'<span class="eqb"><i></i><i></i><i></i></span>':'')};
var b0=mBtn;
mBtn=function(){
 var r=b0.apply(this,arguments);
 try{document.body.classList.toggle('mplaying',!!(MU.au&&!MU.au.paused))}catch(e){}
 return r};
})();

</script>
<style id="v6css">
/* ===================== V6: شكل التطبيق الحقيقي ===================== */
/* الحواف الآمنة (نوتش / شريط الحالة) */
header{padding-top:calc(1.2rem + env(safe-area-inset-top))}
nav,header,.btn,.chip,.ic,.mtile,.qa,#ctb,button{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
input,textarea{-webkit-user-select:text;user-select:text}
img{-webkit-user-drag:none}

/* ---------- الرئيسية ---------- */
.hero{padding:1.2rem 1.15rem 1.1rem;background:linear-gradient(135deg,rgba(90,160,242,.2),rgba(213,154,92,.14) 70%,transparent),var(--card)}
.hero h2{margin:.15rem 0 0;font-size:1.55rem}
.hero small{display:block;opacity:.85}
.hm-name{margin-top:.15rem;color:var(--mut);font-size:1.02rem}
.hm-tiles{display:grid;grid-template-columns:1fr 1fr;gap:.7rem;margin:.75rem 0}
.hm-tile{margin:0!important;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.45rem;text-align:center;padding:1rem .7rem;color:var(--tx);font:inherit}
.hm-tile .bar{width:100%}
.hm-ring{position:relative;width:5.4rem;height:5.4rem}
.hm-ring svg{width:100%;height:100%;transform:rotate(-90deg)}
.hm-ring circle{fill:none;stroke-width:9;stroke-linecap:round}
.hm-ring .rb{stroke:var(--line)}
.hm-ring .rf{stroke:var(--pri);stroke-dasharray:calc(var(--p)*2.7646) 277;animation:ringIn 1.2s var(--ease) both}
@keyframes ringIn{from{stroke-dasharray:0 277}}
.hm-ring b{position:absolute;inset:0;display:grid;place-items:center;font-size:1.15rem}
.hm-big{font-size:2rem;font-weight:800;line-height:1.1;font-variant-numeric:lining-nums}
.hm-big i{font-style:normal;font-size:.95rem;font-weight:600;color:var(--mut)}
.hm-due{cursor:pointer}
.hm-chip{flex:none;padding:.2rem .65rem;border-radius:99px;font-size:.78rem;background:var(--card2);color:var(--tx)}
.hm-chip.bad{background:rgba(255,107,107,.18);color:var(--bad)}
.hm-qa{display:grid;grid-template-columns:repeat(3,1fr);gap:.6rem;margin-top:.7rem}
.qa{display:flex;flex-direction:column;align-items:center;gap:.3rem;padding:.8rem .3rem;border-radius:1.1rem;background:var(--card2);color:var(--tx);border:1px solid var(--line);font:inherit;font-size:.85rem;transition:transform .5s var(--spring),background-color .25s}
.qa span{font-size:1.6rem;line-height:1}
.qa:active{transform:scale(.92);transition-duration:.1s}

/* ---------- المزيد ---------- */
.mprof{display:flex;align-items:center;gap:.9rem;width:100%;padding:1rem;color:var(--tx);font:inherit;text-align:start}
.mprof small{display:block;color:var(--mut)}
.mpav{width:3.4rem;height:3.4rem;flex:none;border-radius:50%;overflow:hidden;display:grid;place-items:center;background:var(--card2);box-shadow:0 0 0 2px var(--pri)}
.mpav img,.mpav .avl{width:100%;height:100%;object-fit:cover;font-size:1.3rem;background:linear-gradient(135deg,var(--pri),var(--pri2))}
.mch{font-size:1.6rem;color:var(--mut)}
.moreg{display:grid;grid-template-columns:1fr 1fr;gap:.7rem}
.mtile{margin:0!important;display:flex;flex-direction:column;align-items:flex-start;gap:.15rem;padding:1rem;color:var(--tx);font:inherit;text-align:start;transition:transform .5s var(--spring)}
.mtile:active,.mprof:active,.hm-tile:active{transform:scale(.96);transition-duration:.1s}
.mtile .mi{font-size:1.9rem;line-height:1.2;margin-bottom:.2rem}
.mtile b{font-size:1.05rem}
.mtile small{color:var(--mut)}
.moreg .mtile:last-child:nth-child(odd){grid-column:1/-1}
#view.enter .moreg>*{animation:iosIn .55s var(--ease) both}
#view.enter .moreg>*:nth-child(2){animation-delay:.05s}
#view.enter .moreg>*:nth-child(3){animation-delay:.1s}
#view.enter .moreg>*:nth-child(4){animation-delay:.15s}
#view.enter .moreg>*:nth-child(5){animation-delay:.2s}

/* ---------- شريط العنوان الصغير ---------- */
#ctb{position:fixed;top:0;left:0;right:0;z-index:15;display:flex;align-items:center;justify-content:center;
height:calc(2.9rem + env(safe-area-inset-top));padding-top:env(safe-area-inset-top);
background:color-mix(in srgb,var(--nav) 82%,transparent);-webkit-backdrop-filter:blur(18px) saturate(170%);backdrop-filter:blur(18px) saturate(170%);
border-bottom:1px solid var(--line);transform:translateY(-105%);transition:transform .45s var(--ease);pointer-events:none}
#ctb.show{transform:none;pointer-events:auto}
#ctb b{font-size:1.02rem}
#ctbk{position:absolute;inset-inline-start:.6rem;bottom:.2rem;width:2.4rem;height:2.4rem;border-radius:50%;background:transparent;color:var(--pri);font-size:2rem;line-height:1;padding:0}
.lite #ctb{background:var(--nav);-webkit-backdrop-filter:none;backdrop-filter:none}

/* ---------- سحب للتحديث ---------- */
#ptr{position:fixed;top:calc(env(safe-area-inset-top) + .6rem);left:50%;z-index:60;width:2.4rem;height:2.4rem;border-radius:50%;display:grid;place-items:center;
background:var(--card2);border:1px solid var(--line);box-shadow:0 .4rem 1.2rem rgba(0,0,0,.35);opacity:0;transform:translate(-50%,-30px);pointer-events:none;transition:opacity .25s,transform .45s var(--spring)}
#ptr i{width:1.1rem;height:1.1rem;border-radius:50%;border:2.5px solid var(--mut);border-top-color:var(--pri);transition:border-color .2s}
#ptr.rdy i{border-color:var(--pri)}
#ptr.spin i{border-color:var(--line);border-top-color:var(--pri);animation:spin360 .75s linear infinite}
@keyframes spin360{to{transform:rotate(360deg)}}

/* ---------- نت واقف ---------- */
#offbar{position:fixed;top:0;left:0;right:0;z-index:80;text-align:center;font-size:.85rem;padding:calc(.35rem + env(safe-area-inset-top)) .5rem .35rem;background:#8a3b2e;color:#fff;transform:translateY(-110%);transition:transform .4s var(--ease)}
#offbar.on{transform:none}

/* ---------- منطقة الخطر ---------- */
.card.danger{border-color:rgba(255,107,107,.35)}
.card.danger h3{color:var(--bad)}

/* ---------- النافيجيشن: 5 تابات ---------- */
nav button{flex:1 1 0;min-width:0}

.hm-ring b{display:flex;direction:ltr;align-items:center;justify-content:center}
header .grow{min-width:0}
.tag{display:flex;width:fit-content;max-width:100%}
#hello{display:block;margin-top:.3rem}

.hm-chart{display:flex;align-items:stretch;gap:.45rem;height:8rem;margin-top:.8rem}
.hc{flex:1;display:flex;flex-direction:column;align-items:center;gap:.35rem;font-size:.7rem;color:var(--mut);min-width:0}
.hc .bw{flex:1;width:100%;display:flex;align-items:flex-end;justify-content:center}
.hc i{display:block;width:100%;max-width:2rem;height:var(--h);min-height:4px;border-radius:.5rem .5rem .2rem .2rem;background:linear-gradient(180deg,var(--pri),var(--pri2));transform-origin:bottom;animation:growY .9s var(--ease) both;animation-delay:var(--d)}
@keyframes growY{from{transform:scaleY(0)}}

</style>
<script id="v6js">
(function(){
"use strict";
var TITLES={home:'الرئيسية',study:'مذاكرة',money:'مصروفك',music:'موسيقى',more:'المزيد',places:'أماكن',azkar:'أذكار',quiz:'كويز',mistakes:'دفتر أخطائي',notes:'ملاحظاتي',calc:'الحاسبة',translate:'المترجم',settings:'الإعدادات'};
var MORE=['more','places','azkar','quiz','mistakes','notes','calc','translate','settings'];
function hap(n){try{if(navigator.vibrate)navigator.vibrate(n)}catch(e){}}

/* ---------- الرئيسية ---------- */
function greet(h){
 if(h<5)return 'لسه سهران؟ 🌙';
 if(h<12)return 'صباح الخير ☀️';
 if(h<17)return 'نهارك سعيد 🌤️';
 if(h<20)return 'مساء الخير';
 return 'مساء النور 🌙';
}
function ring(p,label){
 return '<div class="hm-ring"><svg viewBox="0 0 100 100"><circle class="rb" cx="50" cy="50" r="44"/><circle class="rf" cx="50" cy="50" r="44" style="--p:'+p+'"/></svg><b><span data-count="'+p+'">'+p+'</span>%</b></div>';
}
function tkStreakText(){try{var s=JSON.parse(ST.tkstreak||'{}'),t=ymd(new Date());if(s.d===t&&s.n)return 'خلصت '+(s.n===1?'مهمة واحدة':s.n+' مهام')+' النهاردة — كمّل كده';var y=ymd(new Date(Date.now()-864e5));if(s.d===y&&s.n>=3)return 'امبارح خلصت '+s.n+' — النهاردة كمل السلسلة';}catch(e){}return ''}
function tkBump(dir){try{var s=JSON.parse(ST.tkstreak||'{}'),t=ymd(new Date());if(s.d!==t&&dir>0){s={d:t,n:0}}s.n=Math.max(0,(s.n||0)+dir);ST.tkstreak=JSON.stringify(s);api('settings','POST',{k:'tkstreak',v:ST.tkstreak}).catch(function(){})}catch(e){}
 try{var p=Math.max(0,(+ST.tkpts||0)+10*dir);ST.tkpts=String(p);api('settings','POST',{k:'tkpts',v:ST.tkpts}).catch(function(){})}catch(e){}}
async function tAdd(){var el=document.getElementById('tkt');if(!el)return;var v=(el.value||'').trim();if(!v)return;
 try{await api('tasks','POST',{title:v,at:ymd(new Date()),done:0,pri:2});el.value='';VIEWS.home()}catch(e){toast('⚠️ '+e.message)}}
async function tDone(id,done){try{await api('tasks/'+id,'PUT',{done:done});if(done){confetti();toast('+10 نقطة');tkBump(1)}else tkBump(-1);VIEWS.home()}catch(e){toast('⚠️ '+e.message)}}
async function tDel(id){try{await api('tasks/'+id,'DELETE');VIEWS.home()}catch(e){toast('⚠️ '+e.message)}}
window.tAdd=tAdd;window.tDel=tDel;window.tDone=tDone;
VIEWS.home=async function(){
 var r=await Promise.all([api('lessons'),api('expenses?days=60')]);
 var L=r[0],E=r[1],now=new Date(),today=ymd(now),soon=ymd(new Date(Date.now()+2*864e5));
 var tot=L.length,dn=L.filter(function(x){return x.done}).length,pc=tot?Math.round(dn/tot*100):0;
 var over=L.filter(function(x){return !x.done&&x.due&&x.due<today});
 var near=L.filter(function(x){return !x.done&&x.due&&x.due>=today&&x.due<=soon});
 var next=over.concat(near).slice(0,4);
 var ws=new Date(now);ws.setDate(now.getDate()-((now.getDay()+1)%7));var wsS=ymd(ws);
 var week=E.filter(function(e){return e.at>=wsS}).reduce(function(a,e){return a+e.amount},0);
 var day=E.filter(function(e){return e.at===today}).reduce(function(a,e){return a+e.amount},0);
 var budget=+ST.budget||0,bp=budget?Math.min(100,Math.round(week/budget*100)):0;
 var dt='';
 try{dt=new Intl.DateTimeFormat('ar-EG-u-nu-latn',{weekday:'long',day:'numeric',month:'long'}).format(now)}catch(e){dt=today}
 var nm=esc((ME&&ME.display_name)||'');
 var h='<div class="card hero"><small>'+esc(dt)+'</small><h2>'+greet(now.getHours())+'</h2><div class="hm-name">'+nm+'</div></div>';
 var MKX=[],TKA=[];
 try{var _r3=await Promise.all([api('mistakes'),api('tasks')]);MKX=_r3[0]||[];TKA=_r3[1]||[]}catch(e){}
 var tasksDone=TKA.filter(function(x){return x.done}).length;
 var mastered=MKX.filter(function(x){return +x.box>=2}).length;
 var xp=tasksDone*10+dn*25+mastered*15;
 var lvl=Math.floor(Math.sqrt(xp/60))+1;
 var base=60*Math.pow(lvl-1,2),nxt=60*Math.pow(lvl,2);
 var prog=Math.max(0,Math.min(100,Math.round((xp-base)/Math.max(1,nxt-base)*100)));
 var TIER=[['مبتدئ','#6ea8fe'],['متعلّم','#3ce6a8'],['محارب','#ffd166'],['بطل','#ff5ea8'],['أسطورة','#b388ff']];
 var ti=lvl<=2?0:lvl<=4?1:lvl<=6?2:lvl<=8?3:4,col=TIER[ti][1];
 var avUrl=(ME&&ME.avatar_ver)?('/api/avatar?v='+ME.avatar_ver):'';
 h+='<div class="card"><div class="hm-hero">'
  +(avUrl?('<img src="'+avUrl+'" alt="" style="width:80px;height:80px;border-radius:50%;object-fit:cover;border:2px solid '+col+';box-shadow:0 0 18px '+col+'66">'):'')
  +'<svg viewBox="0 0 120 120" style="'+(avUrl?'display:none':'')+'"><defs><radialGradient id="hg"><stop offset="0" stop-color="'+col+'" stop-opacity=".5"/><stop offset="1" stop-color="'+col+'" stop-opacity="0"/></radialGradient></defs>'
  +'<circle cx="60" cy="60" r="57" fill="url(#hg)"/>'
  +'<circle cx="60" cy="60" r="50" fill="none" stroke="'+col+'" stroke-opacity=".35" stroke-width="2" stroke-dasharray="'+(314*prog/100).toFixed(1)+' 314" stroke-linecap="round" transform="rotate(-90 60 60)"/>'
  +'<circle cx="60" cy="43" r="16" fill="none" stroke="'+col+'" stroke-width="2.6"/>'
  +'<path d="M30 98c4-17 15-25 30-25s26 8 30 25" fill="none" stroke="'+col+'" stroke-width="2.6" stroke-linecap="round"/></svg>'
  +'<div class="grow"><div class="row"><b style="font-size:1.05rem">'+TIER[ti][0]+'</b><span class="chip">مستوى '+lvl+'</span></div>'
  +'<div class="hm-xp"><i style="width:'+prog+'%"></i></div>'
  +'<small class="mut" style="display:block;margin-top:.35rem">'+xp+' XP · باقي '+(nxt-xp)+' للمستوى '+(lvl+1)+'</small></div></div></div>';
 var qTasks=TKA.filter(function(x){return x.done&&(x.at||'')>=wsS}).length;
 var qs=[['مهام الأسبوع',qTasks,10],['أسئلة اتقنتها',mastered,10],['دروس خلصتها',dn,5]];
 var allq=qs.every(function(q){return q[1]>=q[2]});
 h+='<div class="card"><div class="row"><h3>كويست الأسبوع</h3><small'+(allq?' class="qdone"':'')+'>'+(allq?'خلصت الكل':'شغال')+'</small></div>'
  +qs.map(function(q){var p=Math.min(100,Math.round(q[1]/q[2]*100));return '<div class="qrow"><span>'+q[0]+'</span><span>'+Math.min(q[1],q[2])+' / '+q[2]+'</span></div><div class="qbar"><i style="width:'+p+'%"></i></div>'}).join('')+'</div>';
 var TK=[];try{TK=(await api('tasks?at='+today)).filter(function(x){return (x.at||today)===today})}catch(e){}
 var tdone=TK.filter(function(x){return x.done}).length,tpc=TK.length?Math.round(tdone/TK.length*100):0;
 h+='<div class="card tk"><div class="row"><h3>✅ مهام النهاردة</h3><small>'+(TK.length?tdone+' من '+TK.length:'')+'</small></div>'
  +'<div class="tkpts">⚡ '+(+ST.tkpts||0)+' نقطة</div>'
  +'<div class="tkbar"><i style="width:'+tpc+'%"></i></div>'
  +'<div class="tklist">'+(TK.length?TK.map(function(x){
     return '<div class="tki '+(x.done?'ok':'')+'" data-tk="'+x.id+'"><button class="tkb" onclick="tDone('+x.id+','+(x.done?0:1)+')">'+(x.done?'✓':'')+'</button><span class="grow">'+esc(x.title)+'</span><button class="x" onclick="tDel('+x.id+')">✕</button></div>';
    }).join(''):'<div class="empty">لسه مفيش مهام. زوّد أول حاجة.</div>')+'</div>'
  +'<div class="tkadd"><input id="tkt" placeholder="اكتب مهمة للنهاردة…" maxlength="200" onkeydown="if(event.key===\'Enter\')tAdd()"><button class="btn" onclick="tAdd()">زوّد</button></div>'
  +'<div class="tkstreak">'+(tkStreakText())+'</div></div>';
 h+='<div class="hm-tiles">'
  +'<button class="card hm-tile" onclick="go(\'study\')"><small>تقدّمك في المذاكرة</small>'+ring(pc)+'<small>'+dn+' من '+tot+' درس</small></button>'
  +'<button class="card hm-tile" onclick="go(\'money\')"><small>مصروف الأسبوع</small><div class="hm-big"><span data-count="'+Math.round(week)+'">'+Math.round(week)+'</span><i> ج</i></div>'
  +(budget?'<div class="bar"><i style="width:'+bp+'%"></i></div><small>'+bp+'% من ميزانيتك</small>':'<small>النهاردة: '+Math.round(day)+' ج</small>')+'</button></div>';
 h+='<div class="card"><div class="row"><h3>🔔 قدّامك</h3><small>'+(next.length?next.length+' درس':'')+'</small></div>'
  +(next.length?next.map(function(x){
    var late=x.due<today;
    return '<div class="item hm-due '+(late?'late':'')+'" onclick="go(\'study\')"><div class="grow"><b>'+esc(x.title)+'</b><small>'+esc(x.subject)+'</small></div><span class="hm-chip '+(late?'bad':'')+'">'+(late?'متأخر':x.due===today?'النهاردة':fd(x.due))+'</span></div>';
   }).join(''):'<div class="empty">مفيش حاجة مستعجلة، استمتع بيومك 🎉</div>')+'</div>';
 var WN=['أحد','اثنين','ثلاثاء','أربعاء','خميس','جمعة','سبت'],days=[],tot7=0;
 for(var di=6;di>=0;di--){var dd=new Date(now);dd.setDate(now.getDate()-di);var kk=ymd(dd);var vv=E.filter(function(e){return e.at===kk}).reduce(function(a,e){return a+e.amount},0);tot7+=vv;days.push({v:vv,w:dd.getDay()})}
 var mx=Math.max.apply(null,days.map(function(d){return d.v}).concat([1]));
 h+='<div class="card"><div class="row"><h3>📊 مصروفك آخر 7 أيام</h3><small>'+Math.round(tot7)+' ج</small></div><div class="hm-chart">'
  +days.map(function(d,i){return '<div class="hc"><div class="bw"><i style="--h:'+Math.max(3,Math.round(d.v/mx*100))+'%;--d:'+(i*.06)+'s"></i></div><span>'+WN[d.w]+'</span></div>'}).join('')+'</div></div>';
 var qa=[['study','📚','درس جديد'],['money','💸','مصروف'],['notes','📝','ملاحظة'],['music','🎵','موسيقى'],['azkar','🕌','أذكار'],['quiz','🏆','كويز'],['calc','🧮','حاسبة'],['translate','🌐','ترجمة']];
 h+='<div class="card"><h3>⚡ اختصارات</h3><div class="hm-qa">'+qa.map(function(q){return '<button class="qa" onclick="go(\''+q[0]+'\')"><span>'+q[1]+'</span>'+q[2]+'</button>'}).join('')+'</div></div>';
 V().innerHTML=h;
};

/* ---------- المزيد ---------- */
VIEWS.more=function(){
 var items=[['places','📍','أماكن','أماكنك المحفوظة'],['azkar','🕌','أذكار','أذكار وقرآن وسبحة'],['quiz','🏆','كويز','اختبر نفسك'],['mistakes','🧠','دفتر أخطائي','اللي بتغلط فيه بيرجعلك'],['notes','📝','ملاحظاتي','اكتب بسرعة'],['calc','🧮','الحاسبة','علمية بكل الدوال'],['translate','🌐','المترجم','18 لغة'],
 ['sched','🗓','جدول الدروس','دروسك وتنبيه قبلها'],['week','📊','ملخص الأسبوع','مذاكرتك ومصاريفك'],
 ['search','🔎','بحث شامل','دوّر في كل حاجة'],['grade','🎯','مجموع البكالوريا','درجاتك ونسبتك'],
 ['settings','⚙️','الإعدادات','حسابك والمظهر']];
 var av=(ME&&ME.avatar_ver>0)?'<img alt="" src="/api/avatar?v='+ME.avatar_ver+'">':'<span class="avl">'+esc(((ME&&ME.display_name)||'?').trim().charAt(0))+'</span>';
 V().innerHTML='<button class="card mprof" onclick="go(\'settings\')"><span class="mpav">'+av+'</span><span class="grow"><b>'+esc((ME&&ME.display_name)||'')+'</b><small dir="ltr">@'+esc((ME&&ME.username)||'')+'</small></span><span class="mch">‹</span></button>'
  +'<div class="moreg">'+items.map(function(i){return '<button class="card mtile" onclick="go(\''+i[0]+'\')"><span class="mi">'+i[1]+'</span><b>'+i[2]+'</b><small>'+i[3]+'</small></button>'}).join('')+'</div>';
};

/* ---------- التنقل: تبويب "المزيد" يفضل منور وإحنا جواه ---------- */
var g0=go;
go=function(t){
 var r=g0.apply(this,arguments);
 try{
  if(MORE.indexOf(t)>=0&&t!=='more'||t==='more'){
   document.querySelectorAll('nav button').forEach(function(b){b.classList.remove('on')});
   var m=document.querySelector('nav button[data-t=more]');if(m){m.classList.add('on');movePill()}
  }
  setCtb(t);
 }catch(e){}
 return r};

/* ---------- شريط العنوان الصغير (بيظهر لما تنزل) ---------- */
var ctb=document.createElement('div');
ctb.id='ctb';ctb.setAttribute('aria-hidden','true');
ctb.innerHTML='<button id="ctbk" hidden aria-label="رجوع">›</button><b id="ctt"></b>';
document.body.appendChild(ctb);
document.getElementById('ctbk').onclick=function(){go('more')};
function setCtb(t){
 var tt=document.getElementById('ctt');if(tt)tt.textContent=TITLES[t]||'';
 var bk=document.getElementById('ctbk');if(bk)bk.hidden=!(MORE.indexOf(t)>=0&&t!=='more');
}
var sp=0;
addEventListener('scroll',function(){
 if(sp)return;sp=1;
 requestAnimationFrame(function(){sp=0;ctb.classList.toggle('show',(window.scrollY||0)>70)});
},{passive:true});

/* ---------- سحب للتحديث ---------- */
var ind=document.createElement('div');ind.id='ptr';ind.innerHTML='<i></i>';document.body.appendChild(ind);
var py=0,pd=0,pa=0,pb=0;
function ptrOk(t){
 if(pb||(window.scrollY||0)>0)return false;
 var app=document.getElementById('app');if(!app||app.hidden)return false;
 if(['quiz','settings','calc','translate'].indexOf(window.tab)>=0)return false;
 return !(t.closest&&t.closest('#spfull,#sheet,#sbg,#speqwrap,#spmini,input,textarea,select,nav'));
}
function ptrReset(){ind.classList.remove('rdy','spin');ind.style.opacity=0;ind.style.transform='translate(-50%,-30px)'}
document.addEventListener('touchstart',function(e){
 if(e.touches.length!==1||!ptrOk(e.target)){pa=0;return}
 py=e.touches[0].clientY;pd=0;pa=1;ind.style.transition='none';
},{passive:true});
document.addEventListener('touchmove',function(e){
 if(!pa)return;
 if((window.scrollY||0)>0){pa=0;ptrReset();return}
 var dy=e.touches[0].clientY-py;
 if(dy<=0){pd=0;ptrReset();return}
 pd=Math.min(dy*.5,92);
 ind.style.opacity=Math.min(1,pd/46);
 ind.style.transform='translate(-50%,'+(pd-8)+'px) rotate('+(pd*5)+'deg)';
 var rdy=pd>=62;if(rdy&&!ind.classList.contains('rdy'))hap(10);
 ind.classList.toggle('rdy',rdy);
},{passive:true});
function ptrEnd(){
 if(!pa)return;pa=0;
 ind.style.transition='';
 if(pd>=62&&VIEWS[window.tab]){
  pb=1;ind.classList.add('spin');ind.style.transform='translate(-50%,62px)';hap([10,30,10]);
  Promise.resolve().then(function(){return VIEWS[window.tab]()}).catch(function(){}).then(function(){
   setTimeout(function(){ptrReset();pb=0},450)});
 }else ptrReset();
 pd=0;
}
document.addEventListener('touchend',ptrEnd,{passive:true});
document.addEventListener('touchcancel',ptrEnd,{passive:true});

/* ---------- نت واقف ---------- */
var off=document.createElement('div');off.id='offbar';off.textContent='📡 مفيش اتصال بالإنترنت';document.body.appendChild(off);
function net(){off.classList.toggle('on',!navigator.onLine)}
addEventListener('online',function(){net();try{toast('✅ رجع النت')}catch(e){}});
addEventListener('offline',net);net();

/* ---------- تثبيت التطبيق ---------- */
var dip=null;
addEventListener('beforeinstallprompt',function(e){e.preventDefault();dip=e;var b=document.getElementById('instbtn');if(b)b.hidden=false});
addEventListener('appinstalled',function(){dip=null;try{toast('✅ اتثبّت التطبيق')}catch(e){}var c=document.getElementById('instcard');if(c)c.remove()});
window.doInstall=async function(){
 if(!dip)return;
 try{dip.prompt();await dip.userChoice}catch(e){}
 dip=null;var b=document.getElementById('instbtn');if(b)b.hidden=true;
};
function standalone(){try{return matchMedia('(display-mode: standalone)').matches||navigator.standalone===true}catch(e){return false}}
function installCard(){
 if(standalone())return '<div class="card" id="instcard"><h3>📲 التطبيق</h3><p class="mut" style="margin:0">✅ التطبيق متثبّت على جهازك وشغال زي أي تطبيق.</p></div>';
 var ios=/iphone|ipad|ipod/i.test(navigator.userAgent);
 return '<div class="card" id="instcard"><h3>📲 ثبّت التطبيق</h3>'
  +'<p class="mut" style="margin:0 0 .6rem">يتفتح من الشاشة الرئيسية بملء الشاشة وبيشتغل أسرع.</p>'
  +'<button class="btn" id="instbtn" onclick="doInstall()" '+(dip?'':'hidden')+'>⬇️ تثبيت دلوقتي</button>'
  +(dip?'':'<small class="mut">'+(ios?'من زرار المشاركة في سفاري اختار «إضافة إلى الشاشة الرئيسية».':'من قايمة المتصفح اختار «تثبيت التطبيق» أو «إضافة إلى الشاشة الرئيسية».')+'</small>')
  +'</div>';
}

/* ---------- كود رفع مؤقت ---------- */
window.showUploadCode=async function(){
 var box=document.getElementById('ucbox');if(!box)return;
 box.textContent='...';
 try{var r=await api('uploadcode','POST',{});box.textContent=r.code}
 catch(e){box.textContent='—';toast('⚠️ '+e.message)}
};

/* ---------- حذف الحساب ---------- */
window.delAccount=async function(){
 var pw=document.getElementById('dpw');pw=pw?pw.value:'';
 if(!pw)return toast('اكتب الباسورد الأول');
 if(!await ask('هتمسح حسابك وكل بياناتك وأغانيك نهائياً. مفيش رجوع.','احذف نهائياً'))return;
 try{await api('account/delete','POST',{password:pw});location.replace('/')}
 catch(e){toast('⚠️ '+e.message)}
};

/* ---------- الإعدادات: تثبيت + منطقة الخطر، وتسجيل الخروج في الآخر ---------- */
var s1=VIEWS.settings;
VIEWS.settings=function(){
 var r=s1.apply(this,arguments),v=V();
 try{
  var lg=Array.prototype.slice.call(v.children).filter(function(c){return c.querySelector&&c.querySelector('[onclick="logout()"]')})[0];
  v.insertAdjacentHTML('beforeend','<div class="card"><h3>نسخة احتياطية</h3><p class="mut" style="margin:0 0 .6rem">نزّل ملف فيه كل بياناتك دلوقتي (الدروس، الأخطاء، المصاريف، الأغاني). خليه على الموبايل أو في الدرايف.</p><a href="/api/backup" download><button class="btn">تنزيل نسخة احتياطية</button></a></div>'
   +'<div class="card"><h3>🔑 كود رفع مؤقت</h3><p class="mut" style="margin:0 0 .6rem">كود صالح ٣٠ دقيقة، بيسمح برفع أغاني على حسابك من غير الباسورد.</p><div style="display:flex;gap:.6rem;align-items:center"><button class="btn sec" onclick="showUploadCode()">اعمل كود</button><b id="ucbox" style="font-size:1.3rem;letter-spacing:.15em;color:var(--pri)">—</b></div></div>'
  +installCard()
   +'<div class="card danger"><h3>⚠️ منطقة الخطر</h3><p class="mut" style="margin:0 0 .6rem">حذف الحساب بيمسح كل بياناتك وأغانيك نهائياً.</p>'
   +'<div class="grid"><input id="dpw" type="password" autocomplete="current-password" placeholder="اكتب الباسورد للتأكيد" maxlength="128"><button class="btn bad" onclick="delAccount()">🗑 حذف حسابي نهائياً</button></div></div>');
  if(lg)v.appendChild(lg);
 }catch(e){}
 return r};

setCtb(window.tab||'home');
})();

</script>
<style id="v7css">
/* ===================== V7: التعديل ===================== */
#ebg{position:fixed;inset:0;background:rgba(0,0,0,.52);opacity:0;pointer-events:none;transition:opacity .35s;z-index:32}
#ebg.on{opacity:1;pointer-events:auto}
#esheet{position:fixed;left:.6rem;right:.6rem;bottom:calc(.6rem + env(safe-area-inset-bottom));max-width:44rem;margin:auto;max-height:86vh;overflow-y:auto;overscroll-behavior:contain;
background:var(--card);border:1px solid var(--line);border-radius:1.7rem;padding:.7rem 1.1rem 1.1rem;z-index:33;transform:translateY(130%);transition:transform .55s var(--spring),bottom .2s;box-shadow:0 -.5rem 2.5rem rgba(0,0,0,.4)}
#esheet.on{transform:none}
#esheet .grab{margin-bottom:.6rem;touch-action:none}
#esheet h3{margin:0 0 .8rem;text-align:center}
.lite #ebg{background:rgba(0,0,0,.7)}
/* تلميح إن الصف ينفع تتعدّل */
.item[data-k^="lessons"] .grow>b::after,.item[data-k^="expenses"] .grow>b::after{content:"\270E";opacity:.3;margin-inline-start:.45rem;font-size:.85em}
.item[data-k] .grow,.card[data-k^="places"] h3{cursor:pointer}
#esheet .grab{width:2.8rem;height:.3rem;border-radius:9px;background:rgba(255,255,255,.28);margin:.25rem auto .8rem;display:block}
[data-theme=light] #esheet .grab{background:rgba(0,0,0,.2)}

</style>
<script id="v7js">
(function(){
"use strict";
function hap(n){try{if(navigator.vibrate)navigator.vibrate(n)}catch(e){}}

/* ---------- نخزّن آخر قوايم اتحمّلت علشان نعرف نعدّل منها ---------- */
var CACHE={};
var api0=api;
api=async function(p,m){
 var r=await api0.apply(this,arguments);
 if(!m||m==='GET')CACHE[String(p).split('?')[0]]=r;
 return r};

/* ---------- شاشة التعديل (Bottom Sheet) ---------- */
var bg=document.createElement('div');bg.id='ebg';
var sh=document.createElement('div');sh.id='esheet';sh.setAttribute('role','dialog');sh.setAttribute('aria-modal','true');
sh.innerHTML='<div class="grab"></div><h3 id="eh"></h3><div id="ef" class="grid"></div>'
 +'<div class="grid g2" style="margin-top:.9rem"><button class="btn" id="eok">حفظ</button><button class="btn sec" id="ecx">إلغاء</button></div>';
document.body.appendChild(bg);document.body.appendChild(sh);
var cur=null,fields=[];
function close(v){
 if(!cur)return;var r=cur;cur=null;
 bg.classList.remove('on');sh.classList.remove('on');sh.style.transform='';sh.style.bottom='';
 try{if(document.activeElement&&document.activeElement.blur)document.activeElement.blur()}catch(e){}
 r(v)}
function collect(){var o={};fields.forEach(function(f){var e=document.getElementById('ef_'+f.k);o[f.k]=e?e.value:''});return o}
document.getElementById('eok').onclick=function(){close(collect())};
document.getElementById('ecx').onclick=function(){close(null)};
bg.onclick=function(){close(null)};
document.addEventListener('keydown',function(e){if(e.key==='Escape')close(null)});
window.editSheet=function(title,fs){
 return new Promise(function(res){
  if(cur)close(null);
  cur=res;fields=fs;
  document.getElementById('eh').textContent=title;
  document.getElementById('ef').innerHTML=fs.map(function(f){
   var id='ef_'+f.k,lab='<label class="l" for="'+id+'">'+esc(f.l)+'</label>';
   if(f.t==='select')return lab+'<select id="'+id+'">'+f.o.map(function(o){return '<option value="'+esc(o)+'"'+(String(o)===String(f.v)?' selected':'')+'>'+esc(o)+'</option>'}).join('')+'</select>';
   if(f.t==='area')return lab+'<textarea id="'+id+'" rows="'+(f.rows||5)+'" maxlength="'+(f.max||2000)+'">'+esc(f.v||'')+'</textarea>';
   return lab+'<input id="'+id+'" type="'+(f.t==='number'?'text':(f.t||'text'))+'"'+(f.t==='number'?' inputmode="decimal" autocomplete="off"':'')+(f.t==='tel'?' inputmode="tel" dir="ltr"':'')+' maxlength="'+(f.max||200)+'" value="'+esc(f.v==null?'':f.v)+'"'+(f.list?' list="'+f.list+'"':'')+'>';
  }).join('');
  bg.classList.add('on');
  requestAnimationFrame(function(){sh.classList.add('on')});
  hap(8);
 });
};
/* سحب من المقبض علشان تقفل */
var gy=0,gd=0;
sh.addEventListener('touchstart',function(e){if(!e.target.closest('.grab'))return;gy=e.touches[0].clientY;gd=0;sh.style.transition='none'},{passive:true});
sh.addEventListener('touchmove',function(e){if(!gy)return;gd=Math.max(0,e.touches[0].clientY-gy);sh.style.transform='translateY('+gd+'px)'},{passive:true});
function gend(){if(!gy)return;gy=0;sh.style.transition='';if(gd>90)close(null);else sh.style.transform=''}
sh.addEventListener('touchend',gend,{passive:true});sh.addEventListener('touchcancel',gend,{passive:true});
/* الكيبورد ما يغطيش الشاشة */
if(window.visualViewport){
 var vv=window.visualViewport;
 var fit=function(){if(!cur)return;var kb=Math.max(0,window.innerHeight-vv.height-vv.offsetTop);sh.style.bottom='calc('+kb+'px + .6rem + env(safe-area-inset-bottom))'};
 vv.addEventListener('resize',fit);vv.addEventListener('scroll',fit);
}

/* ---------- تعديل الصفوف بالضغط عليها ---------- */
function num(s){return parseFloat(String(s).replace(/[٠-٩]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.indexOf(d)}).replace(',','.'))}
async function editRow(t,id){
 var r=(CACHE[t]||[]).filter(function(x){return x.id===id})[0];if(!r)return;
 var title,fs,cats=(typeof CATS!=='undefined'?CATS.slice():['أخرى']);
 if(t==='lessons'){title='تعديل الدرس';fs=[{k:'subject',l:'المادة',v:r.subject,max:60,list:'sl'},{k:'title',l:'اسم الدرس',v:r.title,max:200},{k:'due',l:'ميعاد التسليم',t:'date',v:r.due}]}
 else if(t==='expenses'){if(cats.indexOf(r.cat)<0)cats.push(r.cat);title='تعديل المصروف';fs=[{k:'amount',l:'المبلغ (ج)',t:'number',v:r.amount},{k:'cat',l:'النوع',t:'select',v:r.cat,o:cats},{k:'note',l:'ملاحظة',v:r.note,max:200},{k:'at',l:'التاريخ',t:'date',v:r.at}]}
 else if(t==='notes'){title='تعديل الملاحظة';fs=[{k:'text',l:'الملاحظة',t:'area',v:r.text,rows:6}]}
 else if(t==='places'){title='تعديل المكان';fs=[{k:'name',l:'اسم المكان',v:r.name,max:100},{k:'cat',l:'النوع',v:r.cat,max:30},{k:'phone',l:'التليفون',t:'tel',v:r.phone,max:30},{k:'note',l:'ملاحظة',v:r.note,max:300},{k:'rating',l:'التقييم',t:'select',v:r.rating,o:[1,2,3,4,5]}]}
 else return;
 var v=await editSheet(title,fs);if(!v)return;
 var body={};
 try{
  if(t==='lessons'){
   if(!v.subject.trim()||!v.title.trim())throw new Error('اكتب المادة واسم الدرس');
   body={subject:v.subject.trim(),title:v.title.trim(),due:v.due||''};
  }else if(t==='expenses'){
   var a=num(v.amount);if(!(a>0))throw new Error('اكتب مبلغ صحيح');
   body={amount:a,cat:v.cat,note:v.note.trim()};if(v.at)body.at=v.at;
  }else if(t==='notes'){
   if(!v.text.trim())throw new Error('اكتب الملاحظة الأول');
   body={text:v.text.trim()};
  }else{
   if(!v.name.trim())throw new Error('اكتب اسم المكان');
   body={name:v.name.trim(),cat:v.cat.trim()||'أخرى',phone:v.phone.trim(),note:v.note.trim(),rating:parseInt(v.rating,10)||5};
  }
  await api(t+'/'+id,'PUT',body);
  toast('✅ اتعدّل');
  await VIEWS[window.tab]();
 }catch(e){toast('⚠️ '+e.message)}
}
document.addEventListener('click',function(e){
 var g=e.target.closest&&e.target.closest('.item .grow,.card[data-k^="places"] h3');
 if(!g)return;
 var host=g.closest('[data-k]');if(!host)return;
 var m=/^(lessons|expenses|notes|places)(\d+)$/.exec(host.dataset.k||'');if(!m)return;
 editRow(m[1],+m[2]);
});

/* ---------- الشاشة تفضل صاحية وإنت بتذاكر (بومودورو) ---------- */
var wl=null;
async function wlOn(){try{if('wakeLock' in navigator&&!wl){wl=await navigator.wakeLock.request('screen');wl.addEventListener('release',function(){wl=null})}}catch(e){wl=null}}
function wlOff(){try{if(wl){wl.release();wl=null}}catch(e){wl=null}}
var pt0=pomoToggle;
pomoToggle=function(){var r=pt0.apply(this,arguments);if(pomo.run)wlOn();else wlOff();return r};
var pr0=pomoReset;
pomoReset=function(){var r=pr0.apply(this,arguments);wlOff();return r};
document.addEventListener('visibilitychange',function(){if(!document.hidden&&pomo.run)wlOn()});
setInterval(function(){if(wl&&!pomo.run)wlOff()},5000);
})();

</script>
<style id="v8css">
/* ===================== V8: أداء (الأنيميشن المستمر والظلال الكبيرة كانت بتقطّع السكرول) ===================== */
/* خلفية ثابتة بدل المتحركة */
body::before{animation:none!important;inset:0!important}
/* شيل الحركات اللي شغالة طول الوقت (الأنيميشن بتاع الدخول والتفاعل فضل زي ما هو) */
header .logo,.tag::after,.bar i::after,.alert.bad{animation:none!important}
.authbox .alogo{animation:bounceIn .9s var(--spring) both!important}
.alert{animation:alertIn .5s var(--spring) both!important}
body.mplaying #spfCover img{animation:none!important}
/* ظلال أخف: البلور الكبير على كل كارت كان تقيل */
.card::before{display:none}
.hero::before{display:block}
.card{box-shadow:inset 0 1px 0 rgba(255,255,255,.06),0 2px 10px rgba(0,0,0,.22)}
[data-theme=light] .card{box-shadow:inset 0 1px 0 #fff,0 2px 8px rgba(84,54,24,.1)}
.item,.az,.sprow,.chip,.spchip{box-shadow:none}
.btn{box-shadow:0 2px 8px rgba(42,99,176,.25),inset 0 1px 0 rgba(255,255,255,.2)}
.btn:active{box-shadow:inset 0 2px 4px rgba(0,0,0,.2)}
header .logo,.tag{box-shadow:0 2px 8px rgba(0,0,0,.2)}
/* زجاج مموّه بيتحرك مع السكرول = تقيل. نخليه صلب */
.spsearch,.spadd,.spcard,.speq{-webkit-backdrop-filter:none;backdrop-filter:none;background:var(--card2)}
#ctb{-webkit-backdrop-filter:none;backdrop-filter:none;background:var(--nav)}
/* القوايم الطويلة: ما نرسمش اللي برّه الشاشة */
.item,.az{content-visibility:auto;contain-intrinsic-size:auto 3.8rem}
/* أشرطة التقدّم: حركة transform (GPU) بدل تغيير العرض (بيعمل Layout) */
#view.enter .bar i{transition:none!important;transform-origin:100% 50%;animation:barIn .85s var(--ease) both}
@keyframes barIn{from{transform:scaleX(0)}}

</style>
<style id="v9css">
/* ===================== V9: الحاسبة والمترجم ===================== */
.calc{padding:.8rem}
.cdisp{background:var(--bg);border:1px solid var(--line);border-radius:1.2rem;padding:.6rem .9rem .8rem;margin-bottom:.7rem;box-shadow:inset 0 2px 8px rgba(0,0,0,.25)}
.cmeta{display:flex;align-items:center;gap:.4rem;min-height:1.9rem}
.cpill{padding:.15rem .7rem;border-radius:99px;background:var(--card2);color:var(--mut);border:1px solid var(--line);font:inherit;font-size:.74rem;font-weight:700;letter-spacing:.03em}
.cpill.on{background:var(--pri);color:#fff;border-color:transparent}
.cmem{margin-inline-start:auto;font-size:.74rem;color:var(--mut);direction:ltr}
.cx1{min-height:1.5rem;font-size:1.05rem;color:var(--mut);white-space:nowrap;overflow-x:auto;overflow-y:hidden;text-align:right;scrollbar-width:none}
.cx1::-webkit-scrollbar{display:none}
.cx2{font-size:2.6rem;font-weight:700;line-height:1.25;text-align:right;overflow-x:auto;white-space:nowrap;scrollbar-width:none;font-variant-numeric:lining-nums}
.cx2::-webkit-scrollbar{display:none}
.cx2.sm{font-size:1.8rem}
.cx2.prev{color:var(--mut);font-size:1.7rem;font-weight:500}
.cx2.bad{color:var(--bad)}
.csci{display:grid;grid-template-columns:repeat(5,1fr);gap:.4rem;margin-bottom:.55rem}
.cmain{display:grid;grid-template-columns:repeat(4,1fr);gap:.5rem}
.cb{border:0;border-radius:.95rem;background:var(--card2);color:var(--tx);font:inherit;font-weight:600;padding:0;
 height:3.35rem;font-size:1.3rem;box-shadow:0 1px 0 rgba(255,255,255,.06) inset;touch-action:manipulation;
 transition:transform .35s var(--spring),background-color .2s,filter .2s}
.cb:active{transform:scale(.9);transition-duration:.08s;filter:brightness(1.25)}
.cb.fn,.cb.mem{height:2.55rem;font-size:.95rem;font-weight:500;color:var(--tx)}
.cb.mem{color:var(--mut);font-size:.85rem}
.cb.num{background:var(--card)}
.cb.op{background:rgba(90,160,242,.2);color:#8ec1f8;font-size:1.5rem}
.cb.op2{background:var(--card2);color:var(--mut)}
.cb.eq{background:linear-gradient(135deg,var(--pri),var(--pri2));color:#fff;font-size:1.6rem}
.chl{display:grid;gap:.35rem;margin-top:.5rem}
.ch{display:flex;justify-content:space-between;gap:.6rem;align-items:center;width:100%;padding:.6rem .8rem;border-radius:.9rem;background:var(--card2);color:var(--tx);border:1px solid var(--line);font:inherit;font-size:.9rem}
.ch span{color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0}
.ch b{flex:none}
.cclr,.trmini{padding:.35rem .9rem;width:auto;font-size:.85rem}
/* المترجم */
.trrow{display:grid;grid-template-columns:1fr auto 1fr;gap:.5rem;align-items:center;margin-bottom:.7rem}
.trrow select{min-width:0}
.trsw{width:2.5rem;height:2.5rem;font-size:1.2rem}
#tri{width:100%;min-height:7rem;font-size:1.08rem;line-height:1.8}
.trbar{display:flex;justify-content:space-between;align-items:center;margin:.4rem 0 .6rem}
.trres{font-size:1.25rem;line-height:1.9;margin:.4rem 0 .8rem;white-space:pre-wrap;word-break:break-word}
.trhi{display:grid;gap:.15rem;text-align:start;width:100%;padding:.6rem .8rem;border-radius:.9rem;background:var(--card2);color:var(--tx);border:1px solid var(--line);font:inherit}
.trhi small{color:var(--mut)}
.trhi span{color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hm-qa{grid-template-columns:repeat(4,1fr)}
.hm-qa .qa{font-size:.78rem;padding:.7rem .2rem}
/* الحاسبة دايماً LTR (ترتيب الأرقام العالمي) */
.calc,.csci,.cmain{direction:ltr}
.cb{unicode-bidi:isolate}
.cdisp .cmeta{flex-direction:row-reverse}
/* لوحة أصغر: تيجي كلها في شاشة واحدة */
.calc{padding:.65rem}
.cdisp{padding:.4rem .8rem .55rem;margin-bottom:.55rem}
.cmeta{min-height:1.7rem}
.cx1{min-height:1.3rem;font-size:.95rem}
.cx2{font-size:2.2rem;line-height:1.2}
.cx2.sm{font-size:1.6rem}.cx2.prev{font-size:1.5rem}
.csci{gap:.35rem;margin-bottom:.45rem}
.cmain{gap:.42rem}
.cb{height:2.95rem;font-size:1.2rem;border-radius:.85rem}
.cb.fn,.cb.mem{height:2.25rem;font-size:.88rem}
.cb.eq,.cb.op{font-size:1.4rem}

</style>
<script id="v9js">
(function(){
"use strict";
function hap(n){try{if(navigator.vibrate)navigator.vibrate(n)}catch(e){}}
function ls(k,d){try{var v=localStorage.getItem(k);return v===null?d:v}catch(e){return d}}
function lset(k,v){try{localStorage.setItem(k,v)}catch(e){}}

/* =====================================================================
   الحاسبة العلمية
   ===================================================================== */
var C={e:'',deg:ls('calc_deg','1')==='1',inv:false,fresh:false,ans:0,mem:0,res:'',err:false,hist:[]};
try{C.hist=JSON.parse(ls('calc_h','[]'))||[]}catch(e){C.hist=[]}

function tokenize(s){
 var t=[],i=0,m,r;
 while(i<s.length){
  var c=s.charAt(i);
  if(/\s/.test(c)){i++;continue}
  r=s.slice(i);
  if((m=/^(\d+\.?\d*|\.\d+)(E[+\-]?\d+)?/.exec(r))){t.push({k:'n',v:parseFloat(m[0])});i+=m[0].length;continue}
  if((m=/^[A-Za-z]+/.exec(r))){t.push({k:'f',v:m[0]});i+=m[0].length;continue}
  if(c==='π'){t.push({k:'f',v:'pi'});i++;continue}
  if(c==='√'){t.push({k:'f',v:'sqrt'});i++;continue}
  if('+-−×*÷/^!%()'.indexOf(c)>=0){t.push({k:'o',v:c==='−'?'-':c==='×'?'*':c==='÷'?'/':c});i++;continue}
  throw new Error('x');
 }
 return t;
}
function fact(n){
 if(n<0||n!==Math.floor(n)||n>170)throw new Error('x');
 var r=1;for(var i=2;i<=n;i++)r*=i;return r;
}
function evalExpr(s,deg,ans){
 var t=tokenize(s),p=0;
 var rad=function(x){return deg?x*Math.PI/180:x};
 var dg=function(x){return deg?x*180/Math.PI:x};
 var FN={
  sin:function(x){return Math.sin(rad(x))},
  cos:function(x){return Math.cos(rad(x))},
  tan:function(x){var r=rad(x);if(Math.abs(Math.cos(r))<1e-12)throw new Error('x');return Math.tan(r)},
  asin:function(x){return dg(Math.asin(x))},
  acos:function(x){return dg(Math.acos(x))},
  atan:function(x){return dg(Math.atan(x))},
  ln:Math.log,log:Math.log10,sqrt:Math.sqrt,cbrt:Math.cbrt,abs:Math.abs,exp:Math.exp
 };
 function isO(v){var x=t[p];return !!x&&x.k==='o'&&x.v===v}
 function startsPrimary(){var x=t[p];return !!x&&(x.k==='n'||x.k==='f'||(x.k==='o'&&x.v==='('))}
 function expr(){
  var v=term();
  while(isO('+')||isO('-')){var o=t[p++].v;var r=term();v=o==='+'?v+r:v-r}
  return v}
 function term(){
  var v=unary();
  for(;;){
   if(isO('*')){p++;v*=unary()}
   else if(isO('/')){p++;v/=unary()}
   else if(startsPrimary()){v*=unary()}
   else break}
  return v}
 function unary(){
  if(isO('-')){p++;return -unary()}
  if(isO('+')){p++;return unary()}
  return power()}
 function power(){
  var b=postfix();
  if(isO('^')){p++;return Math.pow(b,unary())}
  return b}
 function postfix(){
  var v=primary();
  for(;;){
   if(isO('!')){p++;v=fact(v)}
   else if(isO('%')){p++;v=v/100}
   else break}
  return v}
 function primary(){
  var x=t[p++];
  if(!x)throw new Error('x');
  if(x.k==='n')return x.v;
  if(x.k==='o'&&x.v==='('){var v=expr();if(isO(')'))p++;return v}
  if(x.k==='f'){
   var n=x.v;
   if(n==='pi')return Math.PI;
   if(n==='e')return Math.E;
   if(n==='Ans')return ans;
   var f=FN[n];if(!f)throw new Error('x');
   var a;
   if(isO('(')){p++;a=expr();if(isO(')'))p++}else a=postfix();
   return f(a)}
  throw new Error('x')}
 var out=expr();
 if(p<t.length)throw new Error('x');
 return out;
}
function clean(v){
 if(typeof v!=='number'||!isFinite(v))throw new Error('x');
 if(Math.abs(v)<1e-14)return 0;
 return parseFloat(v.toPrecision(12));
}
function fmt(v){
 var a=Math.abs(v);
 if(a!==0&&(a>=1e12||a<1e-6))return v.toExponential(8).replace(/\.?0+e/,'e').replace('e+','E').replace('e','E');
 return String(v);
}
function pretty(s){
 return s.replace(/asin\(/g,'sin⁻¹(').replace(/acos\(/g,'cos⁻¹(').replace(/atan\(/g,'tan⁻¹(').replace(/cbrt\(/g,'∛(').replace(/\*/g,'×').replace(/\//g,'÷');
}
function autoClose(s){
 var o=(s.match(/\(/g)||[]).length,c=(s.match(/\)/g)||[]).length;
 while(c<o){s+=')';c++}
 return s;
}
function calcNow(src){return clean(evalExpr(autoClose(src),C.deg,C.ans))}

var INVM={'sin(':['sin⁻¹','asin('],'cos(':['cos⁻¹','acos('],'tan(':['tan⁻¹','atan('],'ln(':['eˣ','e^('],'log(':['10ˣ','10^('],'√':['∛','cbrt(']};

function ins(s){
 var isOp=/^[+−×÷^!%]/.test(s);
 if(C.fresh){C.fresh=false;C.e=isOp?'Ans':''}
 if(/^[+×÷^]$/.test(s)&&/[+−×÷^]$/.test(C.e))C.e=C.e.slice(0,-1);
 else if(s==='−'&&/[+−]$/.test(C.e))C.e=C.e.slice(0,-1);
 if(/^[×÷^!%]/.test(s)&&C.e===''){return}
 C.e+=s;
}
function del(){
 if(C.fresh){C.fresh=false;return}
 var m=/(asin\(|acos\(|atan\(|cbrt\(|sin\(|cos\(|tan\(|ln\(|log\(|Ans)$/.exec(C.e);
 C.e=m?C.e.slice(0,-m[0].length):C.e.slice(0,-1);
}
function equals(){
 if(!C.e)return;
 try{
  var src=autoClose(C.e),v=clean(evalExpr(src,C.deg,C.ans));
  C.hist.unshift({e:pretty(src),r:fmt(v)});C.hist=C.hist.slice(0,30);lset('calc_h',JSON.stringify(C.hist));
  C.ans=v;C.res=fmt(v);C.err=false;C.fresh=true;C.e=src;
 }catch(e){C.err=true;C.fresh=false;hap([20,40,20])}
}
function press(a){
 hap(6);
 if(a!=='EQ')C.err=false;
 switch(a){
  case 'C':C.e='';C.fresh=false;break;
  case 'DEL':del();break;
  case 'EQ':equals();break;
  case 'DEG':C.deg=!C.deg;lset('calc_deg',C.deg?'1':'0');break;
  case 'INV':C.inv=!C.inv;break;
  case 'NEG':
   if(C.fresh){C.fresh=false}
   if(!C.e)C.e='−';
   else if(/^−\(.*\)$/.test(C.e))C.e=C.e.slice(2,-1);
   else C.e='−('+C.e+')';
   break;
  case 'INVX':
   if(C.fresh){C.fresh=false;C.e=C.res}
   C.e=C.e?'1÷('+C.e+')':'1÷(';
   break;
  case 'MC':C.mem=0;toast('🧹 الذاكرة اتمسحت');break;
  case 'MR':ins(String(C.mem<0?'('+C.mem+')':C.mem));break;
  case 'M+':case 'M-':
   try{var v=C.e?calcNow(C.e):(C.fresh?C.ans:0);C.mem=clean(C.mem+(a==='M+'?v:-v));toast('💾 الذاكرة: '+fmt(C.mem))}catch(e){C.err=true}
   break;
  default:
   if(C.inv&&INVM[a]){ins(INVM[a][1]);C.inv=false}
   else ins(a);
 }
 renderCalc();
}
var KEYS_SCI=[
 ['sin(','sin','fn'],['cos(','cos','fn'],['tan(','tan','fn'],['π','π','fn'],['e','e','fn'],
 ['ln(','ln','fn'],['log(','log','fn'],['√','√','fn'],['^2','x²','fn'],['^','xʸ','fn'],
 ['(','(','fn'],[')',')','fn'],['!','n!','fn'],['INVX','1/x','fn'],['E','EXP','fn'],
 ['MC','MC','mem'],['MR','MR','mem'],['M+','M+','mem'],['M-','M−','mem'],['Ans','Ans','mem']
];
var KEYS_MAIN=[
 ['C','C','op2'],['DEL','⌫','op2'],['%','%','op2'],['÷','÷','op'],
 ['7','7','num'],['8','8','num'],['9','9','num'],['×','×','op'],
 ['4','4','num'],['5','5','num'],['6','6','num'],['−','−','op'],
 ['1','1','num'],['2','2','num'],['3','3','num'],['+','+','op'],
 ['NEG','±','num'],['0','0','num'],['.','.','num'],['EQ','=','eq']
];
function keyHtml(k){return '<button class="cb '+k[2]+'" data-ca="'+k[0]+'" aria-label="'+esc(k[1])+'">'+esc(k[1])+'</button>'}
function renderCalc(){
 var x1=document.getElementById('cx1');if(!x1)return;
 var x2=document.getElementById('cx2');
 var line1,line2,cls='';
 if(C.err){line1=pretty(C.e)||'';line2='خطأ';cls='bad'}
 else if(C.fresh){line1=pretty(C.e)+' =';line2=C.res}
 else{
  line1=pretty(C.e);line2='';
  if(C.e){try{var v=fmt(calcNow(C.e));if(v!==C.e&&!/^\d+\.?\d*$/.test(C.e)){line2=v;cls='prev'}}catch(e){}}
  if(!C.e)line2='0';
 }
 x1.textContent=line1||'\u00a0';
 x2.textContent=line2||'\u00a0';
 x2.className='cx2 '+cls+(line2.length>11?' sm':'');
 x1.scrollLeft=x1.scrollWidth;
 var dg=document.getElementById('cdeg');if(dg){dg.textContent=C.deg?'DEG':'RAD';}
 var iv=document.getElementById('cinv');if(iv)iv.classList.toggle('on',C.inv);
 var mm=document.getElementById('cmem');if(mm)mm.textContent=C.mem?('M = '+fmt(C.mem)):'';
 document.querySelectorAll('.cb.fn').forEach(function(b){
  var a=b.dataset.ca,m=INVM[a];
  if(m)b.textContent=C.inv?m[0]:(a==='√'?'√':a.replace('(',''));
 });
 var h=document.getElementById('chl');
 if(h){
  h.innerHTML=C.hist.length?C.hist.map(function(it,i){return '<button class="ch" data-ch="'+i+'"><span dir="ltr">'+esc(it.e)+'</span><b dir="ltr">= '+esc(it.r)+'</b></button>'}).join(''):'<div class="empty">لسه مفيش عمليات</div>';
 }
}
VIEWS.calc=function(){
 V().innerHTML='<div class="calc card">'
  +'<div class="cdisp"><div class="cmeta"><button class="cpill" id="cdeg" data-ca="DEG">DEG</button><button class="cpill" id="cinv" data-ca="INV">2nd</button><span id="cmem" class="cmem"></span></div>'
  +'<div class="cx1" id="cx1" dir="ltr"></div><div class="cx2" id="cx2" dir="ltr">0</div></div>'
  +'<div class="csci">'+KEYS_SCI.map(keyHtml).join('')+'</div>'
  +'<div class="cmain">'+KEYS_MAIN.map(keyHtml).join('')+'</div></div>'
  +'<div class="card"><div class="row"><h3>🕘 السجل</h3><button class="btn sec cclr" data-ca="HCLR">مسح</button></div><div id="chl" class="chl"></div></div>';
 renderCalc();
};
document.addEventListener('click',function(e){
 var b=e.target.closest&&e.target.closest('[data-ca]');
 if(b&&window.tab==='calc'){
  if(b.dataset.ca==='HCLR'){C.hist=[];lset('calc_h','[]');renderCalc();return}
  press(b.dataset.ca);return}
 var h=e.target.closest&&e.target.closest('[data-ch]');
 if(h&&window.tab==='calc'){
  var it=C.hist[+h.dataset.ch];if(it){C.e=it.r;C.fresh=false;C.err=false;hap(8);renderCalc();window.scrollTo({top:0,behavior:'smooth'})}
 }
});
document.addEventListener('keydown',function(e){
 if(window.tab!=='calc'||e.ctrlKey||e.metaKey||e.altKey)return;
 var t=e.target;if(t&&/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))return;
 var k=e.key,a=null;
 if(/^\d$/.test(k)||k==='.'||k==='('||k===')'||k==='!'||k==='%'||k==='^')a=k;
 else if(k==='+')a='+';else if(k==='-')a='−';else if(k==='*')a='×';else if(k==='/')a='÷';
 else if(k==='Enter'||k==='=')a='EQ';else if(k==='Backspace')a='DEL';else if(k==='Escape')a='C';
 else if(k==='p')a='π';
 if(a){e.preventDefault();press(a)}
});

/* =====================================================================
   المترجم
   ===================================================================== */
var LANGS=[['ar','العربية'],['en','English'],['fr','Français'],['de','Deutsch'],['es','Español'],['it','Italiano'],['tr','Türkçe'],['ru','Русский'],['pt','Português'],['nl','Nederlands'],['el','Ελληνικά'],['fa','فارسی'],['ur','اردو'],['he','עברית'],['hi','हिन्दी'],['zh-CN','中文'],['ja','日本語'],['ko','한국어']];
var TR={h:[]};
try{TR.h=JSON.parse(ls('tr_h','[]'))||[]}catch(e){TR.h=[]}
function lname(c){for(var i=0;i<LANGS.length;i++)if(LANGS[i][0]===c)return LANGS[i][1];return c}
function detect(t){
 if(/[\u0600-\u06FF]/.test(t))return 'ar';
 if(/[\u0400-\u04FF]/.test(t))return 'ru';
 if(/[\u4e00-\u9fff]/.test(t))return 'zh-CN';
 if(/[\u3040-\u30ff]/.test(t))return 'ja';
 if(/[\uac00-\ud7af]/.test(t))return 'ko';
 if(/[\u0590-\u05FF]/.test(t))return 'he';
 if(/[\u0900-\u097F]/.test(t))return 'hi';
 return 'en';
}
function opts(sel,withAuto){
 return (withAuto?'<option value="auto"'+(sel==='auto'?' selected':'')+'>اكتشاف تلقائي</option>':'')
  +LANGS.map(function(l){return '<option value="'+l[0]+'"'+(l[0]===sel?' selected':'')+'>'+l[1]+'</option>'}).join('');
}
function trHist(){
 var h=document.getElementById('trh');if(!h)return;
 h.innerHTML=TR.h.length?TR.h.map(function(it,i){return '<button class="trhi" data-trh="'+i+'"><small>'+esc(lname(it.f))+' ← '+esc(lname(it.t))+'</small><span dir="auto">'+esc(it.s)+'</span><b dir="auto">'+esc(it.r)+'</b></button>'}).join(''):'<div class="empty">لسه ما ترجمتش حاجة</div>';
}
VIEWS.translate=function(){
 var f=ls('tr_f','auto'),t=ls('tr_t','ar');
 V().innerHTML='<div class="card"><div class="trrow"><select id="trf" aria-label="من">'+opts(f,true)+'</select>'
  +'<button class="ic trsw" id="trsw" aria-label="عكس اللغات">⇄</button>'
  +'<select id="trt" aria-label="إلى">'+opts(t,false)+'</select></div>'
  +'<textarea id="tri" rows="4" maxlength="500" placeholder="اكتب أو الصق النص هنا..." dir="auto"></textarea>'
  +'<div class="trbar"><small id="trc">0/500</small><button class="btn sec trmini" id="trclr">مسح</button></div>'
  +'<button class="btn" id="trgo">ترجم</button></div>'
  +'<div class="card" id="tro" hidden><small id="trl" class="mut"></small><p id="trr" class="trres" dir="auto"></p>'
  +'<div class="grid g2"><button class="btn sec" id="trcp">📋 نسخ</button><button class="btn sec" id="trsp">🔊 نطق</button></div>'
  +'<button class="btn sec" id="trsv" style="margin-top:.5rem;width:100%">📝 احفظ في ملاحظاتي</button></div>'
  +'<div class="card"><div class="row"><h3>🕘 آخر ترجماتك</h3><button class="btn sec trmini" id="trhc">مسح</button></div><div id="trh" class="chl"></div></div>';
 trHist();
};
var trBusy=false,trLast=null;
async function trGo(){
 var i=document.getElementById('tri');if(!i||trBusy)return;
 var txt=i.value.trim();if(!txt)return toast('اكتب نص الأول');
 var f=document.getElementById('trf').value,t=document.getElementById('trt').value;
 if(f==='auto'){f=detect(txt);if(f===t)t=(t==='ar'?'en':'ar')}
 lset('tr_f',document.getElementById('trf').value);lset('tr_t',document.getElementById('trt').value);
 var btn=document.getElementById('trgo');trBusy=true;btn.disabled=true;btn.textContent='بترجم...';
 try{
  var r=await api('translate','POST',{text:txt,from:f,to:t});
  trLast={s:txt,r:r.text,f:r.from,t:r.to};
  var o=document.getElementById('tro');if(!o)return;
  o.hidden=false;
  document.getElementById('trl').textContent=lname(r.from)+' ← '+lname(r.to);
  document.getElementById('trr').textContent=r.text;
  document.getElementById('trr').dataset.lang=r.to;
  TR.h=[{s:txt,r:r.text,f:r.from,t:r.to}].concat(TR.h.filter(function(x){return !(x.s===txt&&x.t===r.to)})).slice(0,15);
  lset('tr_h',JSON.stringify(TR.h));trHist();
  hap(10);o.scrollIntoView({behavior:'smooth',block:'nearest'});
 }catch(e){toast('⚠️ '+e.message)}
 finally{trBusy=false;var b=document.getElementById('trgo');if(b){b.disabled=false;b.textContent='ترجم'}}
}
function copyText(s){
 if(navigator.clipboard&&navigator.clipboard.writeText)return navigator.clipboard.writeText(s);
 return new Promise(function(res,rej){var a=document.createElement('textarea');a.value=s;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();try{document.execCommand('copy')?res():rej()}catch(e){rej(e)}a.remove()});
}
document.addEventListener('click',function(e){
 if(window.tab!=='translate')return;
 var g=function(id){var el=document.getElementById(id);return el&&(e.target===el||el.contains(e.target))};
 if(g('trgo'))return trGo();
 if(g('trsw')){
  var f=document.getElementById('trf'),t=document.getElementById('trt'),i=document.getElementById('tri'),o0=document.getElementById('tro');
  var A,B;
  if(trLast&&o0&&!o0.hidden){A=trLast.t;B=trLast.f;i.value=trLast.r;document.getElementById('trc').textContent=i.value.length+'/500';o0.hidden=true;trLast=null}
  else{A=t.value;B=f.value==='auto'?detect(i.value||' '):f.value;if(A===B)B=(A==='ar'?'en':'ar')}
  f.value=A;t.value=B;
  hap(8);return}
 if(g('trclr')){var i2=document.getElementById('tri');i2.value='';document.getElementById('trc').textContent='0/500';document.getElementById('tro').hidden=true;i2.focus();return}
 if(g('trcp')){if(trLast)copyText(trLast.r).then(function(){toast('✅ اتنسخت')},function(){toast('⚠️ مقدرتش أنسخ')});return}
 if(g('trsp')){
  if(!trLast)return;
  if(!('speechSynthesis' in window))return toast('جهازك مش بيدعم النطق');
  try{speechSynthesis.cancel();var u=new SpeechSynthesisUtterance(trLast.r);u.lang=trLast.t;speechSynthesis.speak(u)}catch(x){toast('⚠️ مقدرتش أنطق')}
  return}
 if(g('trsv')){
  if(!trLast)return;
  api('notes','POST',{text:trLast.s+'  ←  '+trLast.r}).then(function(){toast('✅ اتحفظت في ملاحظاتك')},function(x){toast('⚠️ '+x.message)});
  return}
 if(g('trhc')){TR.h=[];lset('tr_h','[]');trHist();return}
 var h=e.target.closest&&e.target.closest('[data-trh]');
 if(h){
  var it=TR.h[+h.dataset.trh];if(!it)return;
  document.getElementById('tri').value=it.s;document.getElementById('trc').textContent=it.s.length+'/500';
  document.getElementById('trf').value=it.f;document.getElementById('trt').value=it.t;
  trLast=it;var o=document.getElementById('tro');o.hidden=false;
  document.getElementById('trl').textContent=lname(it.f)+' ← '+lname(it.t);
  document.getElementById('trr').textContent=it.r;
  window.scrollTo({top:0,behavior:'smooth'});
 }
});
document.addEventListener('input',function(e){
 if(e.target&&e.target.id==='tri'){document.getElementById('trc').textContent=e.target.value.length+'/500'}
});
document.addEventListener('keydown',function(e){
 if(window.tab==='translate'&&e.target&&e.target.id==='tri'&&e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();trGo()}
});
})();

</script>
<style id="treecss">
#treeCard .trow2{display:flex;align-items:flex-end;gap:.55rem;margin-top:.2rem}
#treeCard svg.tree{width:9.6rem;height:8.6rem;display:block;overflow:visible}
#treeCard .tinfo{flex:1;min-width:0}
#treeCard .tbig{font-size:1.55rem;font-weight:700;line-height:1.1}
#treeCard .growbar{height:.4rem;border-radius:99px;background:var(--line);overflow:hidden;margin-top:.45rem}
#treeCard .growbar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#7fb9f6,#cfe6ff 55%,#e9a458);transition:width .6s var(--ease)}
#treeCard .rung{display:flex;gap:.14rem;margin-top:.4rem}
#treeCard .rung i{flex:1;height:.28rem;border-radius:99px;background:var(--line)}
#treeCard .rung i.on{background:linear-gradient(90deg,#7fb9f6,#e9a458)}
#treeCard .fday{display:flex;gap:.16rem;align-items:flex-end;margin-top:.5rem}
#treeCard .fday svg{width:1.05rem;height:1.35rem;display:block}
#treeCard .fday .fd0{opacity:.3}
.tf{transform-box:fill-box;transform-origin:center}
@keyframes tfp{0%{transform:scale(0)}60%{transform:scale(1.5)}100%{transform:scale(1)}}
.tf.tfp{animation:tfp .6s ease-out both}
#treeCard .tlost{color:#e9a458}
@keyframes tpair{0%{transform:translateY(6px);opacity:.2}100%{transform:translateY(0);opacity:1}}
.tpair{animation:tpair 1.1s ease-out both}
@media (prefers-reduced-motion:reduce){.tpair{animation:none}}
.tg2{transform-origin:80px 118px;transform-box:view-box}
@keyframes tpop2{0%{transform:scale(.3);opacity:0}62%{transform:scale(1.05);opacity:1}100%{transform:scale(1);opacity:1}}
.tg2.tpop2{animation:tpop2 .75s cubic-bezier(.2,.9,.25,1) both}
@media (prefers-reduced-motion:reduce){.tg2.tpop2{animation:none}}
</style>
<script id="treejs">
(function(){
 var KEY='tree', RG=[0,10,25,50,85,130,190,270,380,520], N=10;
 var FRUIT=[[-30,6],[30,8],[-18,-6],[18,-4],[0,12],[-40,-10],[40,-8],[-8,-18],[10,-16],[-24,16],[24,18],[0,-4]];
 function grad(id){return '<linearGradient id="'+id+'" gradientUnits="userSpaceOnUse" x1="80" y1="120" x2="86" y2="14"><stop offset="0" stop-color="#7fb9f6"/><stop offset=".5" stop-color="#cfe6ff"/><stop offset="1" stop-color="#e9a458"/></linearGradient>'}
 function today(){return ymd(new Date())}
 function rung(m){var k=1;for(var i=0;i<N;i++)if(m>=RG[i])k=i+1;return k}
 function load(){var o={};try{o=JSON.parse(ST[KEY]||'{}')}catch(e){}
  o.total=+o.total||0;o.days=o.days||{};o.todayMin=+o.todayMin||0;o.fruit=+o.fruit||0;o.peak=+o.peak||0;o.lostN=+o.lostN||0;
  var t=today();
  if(o.today!==t){o.today=t;o.todayMin=0}
  if(!o.last)o.last=t;
  if(o.last<t){ /* تعفين: درجة لكل يوم فات من غير مذاكرة، وأقل حاجة الدرجة 1 */
   var d=new Date(o.last+'T12:00:00'),ch=0,lost=0;
   for(var g=0;g<40;g++){d=new Date(d.getTime()+864e5);var k=ymd(d);if(k>=t)break;
    if(!(o.days[k]>0)){var r=rung(o.total);if(r>1){if(r>o.peak)o.peak=r;o.total=RG[r-2];lost++}}}
   o.last=t;if(lost){o.lostN=lost;}save(o)}
  if(o.peak&&rung(o.total)>=o.peak){o.peak=0;o.lostN=0}
  var r2=rung(o.total);if(!o.stage||o.stage>N)o.stage=r2;return o}
 function save(o){ST[KEY]=JSON.stringify(o);setSetSoon(KEY,ST[KEY])}
 function add(sec){var o=load(),m=sec/60;if(m<=0)return;o.total+=m;o.todayMin+=m;o.days[o.today]=(o.days[o.today]||0)+m;o.lostN=0;save(o)}
 function berry(){var o=load();o.fruit++;save(o);return o}
 window.treeAdd=add;
 function leafD(len,wid){return 'M0 0 C'+(wid*0.62)+' '+(-len*0.32)+' '+(wid*0.46)+' '+(-len*0.84)+' 0 '+(-len)+' C'+(-wid*0.46)+' '+(-len*0.84)+' '+(-wid*0.62)+' '+(-len*0.32)+' 0 0 Z'}
 function leaf(cx,cy,len,wid,ang){return '<g transform="translate('+cx.toFixed(1)+' '+cy.toFixed(1)+') rotate('+ang+')"><path d="'+leafD(len,wid)+'" fill="none" stroke="url(#ga)" stroke-width="1.9" stroke-linejoin="round"/></g>'}
 function br(x0,y0,x1,y1){return '<path d="M'+x0+' '+y0.toFixed(1)+' Q'+((x0+x1)/2)+' '+((y0+y1)/2-4).toFixed(1)+' '+x1.toFixed(1)+' '+y1.toFixed(1)+'" stroke="url(#ga)" stroke-width="1.9" fill="none" stroke-linecap="round"/>'}
 function body(k,p){
  var h=18+(k-1)*9.6+p*6.5, ty=118-h, L=1+(k-1)*0.07+p*0.07, s='';
  s+='<path d="M80 118 C80 '+(ty+16)+' 79 '+(ty+8)+' 80 '+ty.toFixed(1)+'" stroke="url(#ga)" stroke-width="'+(2.1+k*0.07).toFixed(2)+'" fill="none" stroke-linecap="round"/>';
  if(k<3)s+=leaf(80,ty+2,(9+k*2)*L,(5+k)*L,k==1?18:-22);
  if(k>=2&&k<3)s+=leaf(80,ty+8,8*L,5*L,34);
  if(k>=3)s+=leaf(80,ty+2,13*L,8*L,-38)+leaf(80,ty+2,13*L,8*L,38);
  function pair(f,dx,dy,a,lm){var y=118-h*f;return br(80,y,80-dx,y-dy)+leaf(80-dx,y-dy,lm*L,lm*0.6*L,-a)+br(80,y,80+dx,y-dy)+leaf(80+dx,y-dy,lm*L,lm*0.6*L,a)}
  if(k>=4)s+=pair(.42,22,14,58,13);
  if(k>=5)s+=leaf(80,ty,15*L,9*L,0);
  if(k>=6)s+=pair(.62,17,14,46,12);
  if(k>=7){var y=118-h*.42;s+=leaf(58,y-14,11*L,6.5*L,-96)+leaf(102,y-14,11*L,6.5*L,96)}
  if(k>=8)s+=pair(.80,11,10,36,10);
  if(k>=9)s+=leaf(80,ty-2,11*L,6.5*L,-70)+leaf(80,ty-2,11*L,6.5*L,70);
  if(k>=10)s+='<circle cx="80" cy="'+(ty-10).toFixed(1)+'" r="3.4" fill="none" stroke="url(#ga)" stroke-width="1.8"/>';
  return {svg:s,ty:ty}}
 function person(x,y,girl,col,w){
  var s='<g stroke="'+col+'" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round" fill="none">';
  s+='<circle cx="'+x+'" cy="'+(y-9)+'" r="3.2"/>';
  if(girl){s+='<path d="M'+(x-2.6)+' '+(y-10.5)+' q-1.5 4 -0.6 6.5 M'+(x+2.6)+' '+(y-10.5)+' q1.5 4 0.6 6.5"/>'
   +'<path d="M'+x+' '+(y-5.6)+' L'+(x-4)+' '+(y+4)+' H'+(x+4)+' Z"/><path d="M'+(x-1.4)+' '+(y+4)+' V'+(y+7)+' M'+(x+1.4)+' '+(y+4)+' V'+(y+7)+'"/>'}
  else{s+='<path d="M'+x+' '+(y-5.6)+' V'+(y+1.5)+' M'+x+' '+(y-3.6)+' L'+(x-3.6)+' '+(y-0.4)+' M'+x+' '+(y-3.6)+' L'+(x+3.6)+' '+(y-0.4)+' M'+x+' '+(y+1.5)+' L'+(x-2.4)+' '+(y+7)+' M'+x+' '+(y+1.5)+' L'+(x+2.4)+' '+(y+7)+'"/>'}
  return s+'</g>'}
 function ladder(k,p,win){
  var top=24,bot=114,fr=k>=N?1:((k-1)+p)/(N-1),y=bot-(bot-top)*fr,s='<g opacity=".8">';
  s+='<path d="M136 '+top+' V'+(bot+6)+' M148 '+top+' V'+(bot+6)+'" stroke="var(--line)" stroke-width="2" stroke-linecap="round"/>';
  for(var i=0;i<N;i++){var yy=bot-(bot-top)*i/(N-1);s+='<path d="M136 '+yy.toFixed(1)+' H148" stroke="'+(i<k?'#7fb9f6':'var(--line)')+'" stroke-width="1.4"/>'}
  s+='</g>';
  var done=k>=N;
  s+='<g class="'+(win?'tpair':'')+'">'+person(142,done?top:y,false,'#cfe6ff',1.6)+person(157,top,true,done?'#e9a458':'#a5917f',1.6)+'</g>';
  return s}
 function treeSVG(o,k,p,win){
  var s='<svg class="tree" viewBox="0 0 168 130" aria-hidden="true"><defs>'+grad('ga')+'</defs>';
  s+='<path d="M44 121 H116" stroke="var(--line)" stroke-width="2" stroke-linecap="round" stroke-dasharray="1 6"/>';
  if(o.peak>k){var g=body(o.peak,0);s+='<g opacity=".26" stroke-dasharray="3 3">'+g.svg.replace(/stroke-width="/g,'stroke-width="')+'</g>'}
  var b=body(k,p);
  s+='<g class="tg2">'+b.svg+'</g>';
  if(k>=3||o.fruit>0){var n=Math.min(o.fruit,FRUIT.length),cy=b.ty+16;
   s+='<g>';for(var i=0;i<n;i++){var q=FRUIT[i];s+='<circle class="'+(i===n-1&&o._new?'tf tfp':'tf')+'" cx="'+(80+q[0]*(0.3+0.07*k)).toFixed(1)+'" cy="'+(cy+q[1]*(0.4+0.06*k)).toFixed(1)+'" r="3.1" fill="#e9a458" stroke="#fff5e4" stroke-width=".7"/>'}s+='</g>'}
  s+=ladder(k,p,win);
  s+='</svg>';return s}
 function miniSVG(m){var k=m<=0?0:rung(m), h=k?3+k*1.7:0;
  var s='<svg viewBox="0 0 24 24" aria-hidden="true" class="'+(m<=0?'fd0':'')+'">';
  s+='<rect x="11.3" y="'+(20-h)+'" width="1.4" height="'+h+'" rx=".7" fill="#7fb9f6" opacity=".7"/>';
  if(k)s+='<circle cx="11.9" cy="'+(19.4-h)+'" r="'+(1.6+k*0.28).toFixed(1)+'" fill="#e9a458" opacity="'+(0.55+k*0.04).toFixed(2)+'"/>';
  s+='<rect x="5" y="20.6" width="14" height="1.6" rx=".8" fill="#a5917f" opacity=".22"/></svg>';return s}
 function render(animate,isNew){
  var host=document.getElementById('treeBody'); if(!host)return;
  var o=load(), k=rung(o.total), prev=o.stage, nxt=RG[k], cur=RG[k-1];
  var p=k>=N?0:(o.total-cur)/(nxt-cur), pc=k>=N?100:Math.round(p*100);
  var days=[];for(var i=6;i>=0;i--){var d=new Date(Date.now()-i*864e5);days.push(o.days[ymd(d)]||0)}
  var dots='';for(var j=1;j<=N;j++)dots+='<i class="'+(j<=k?'on':'')+'"></i>';
  o._new=isNew;
  var win=!!(animate&&k>=N&&prev<N);
  host.innerHTML='<div class="trow2">'+treeSVG(o,k,p,win)+'<div class="tinfo">'
   +'<div class="tbig">'+(o.todayMin>=1?Math.round(o.todayMin)+' د':'0 د')+'</div>'
   +'<small class="mut">مذاكرة النهاردة</small>'
   +'<div class="growbar"><i style="width:'+pc+'%"></i></div>'
   +'<small class="mut" style="display:block;margin-top:.25rem"><b>الدرجة '+k+' من '+N+'</b>'+(o.fruit?' · ثمار '+o.fruit:'')+'</small>'
   +'<small class="mut">'+(k>=N?'وصلت الهدف':'باقي '+Math.max(1,Math.ceil(nxt-o.total))+' د للدرجة الجاية')+'</small>'
   +(o.lostN?'<small class="tlost" style="display:block">نزلت '+o.lostN+' درجة عشان مذاكرتش. ذاكر النهاردة وهترجع</small>':'')
   +'<div class="rung">'+dots+'</div>'
   +'<div class="fday">'+days.map(miniSVG).join('')+'</div>'
   +'</div></div>';
  if(animate&&k>prev){var g=host.querySelector('.tg2');if(g)g.classList.add('tpop2');toast('طلعت درجة! '+k+' من '+N)}
  if(k!==prev){o.stage=k;delete o._new;save(o)}
 }
 window.treeRender=render;
 function card(){var el=document.createElement('div');el.className='card';el.id='treeCard';
  el.innerHTML='<div class="row"><h3>شجرتك</h3><small></small></div><div id="treeBody"></div>';return el}
 if(typeof VIEWS!=='undefined'&&VIEWS.study){
  var s0=VIEWS.study;
  VIEWS.study=async function(){
   var r=await s0.apply(this,arguments);
   try{var pt=document.getElementById('pt');var pc=pt&&pt.closest?pt.closest('.card'):null;
    if(pc&&!document.getElementById('treeCard'))pc.insertAdjacentElement('afterend',card());
    render(false);}catch(e){}
   return r};
 }
 var lastLeft=pomo.left,lastMode=pomo.mode;
 setInterval(function(){
  try{
   if(pomo.mode!==lastMode){
    if(lastMode==='work'&&pomo.mode==='rest'){berry();toast('خلصت جلسة! طلعت ثمرة');render(false,true)}
    lastMode=pomo.mode;lastLeft=pomo.left;return}
   if(pomo.run&&pomo.mode==='work'){var d=lastLeft-pomo.left;if(d>0&&d<90){add(d);render(true)}}
   lastLeft=pomo.left;
  }catch(e){}
 },5000);
})();
</script>

<style id="dics">
#di{position:fixed;top:calc(env(safe-area-inset-top,0px) + .55rem);left:50%;z-index:70;
 transform:translate(-50%,-160%);display:flex;align-items:center;gap:.5rem;
 background:#05050a;color:#fff;border-radius:99px;padding:.4rem .5rem .4rem .8rem;
 box-shadow:0 8px 26px rgba(0,0,0,.55),0 0 0 1px rgba(255,255,255,.09);
 font:600 .78rem/1 var(--font,system-ui,sans-serif);white-space:nowrap;
 transition:transform .5s cubic-bezier(.2,.9,.2,1),opacity .3s;opacity:0;pointer-events:none}
#di.on{transform:translate(-50%,0);opacity:1;pointer-events:auto}
body.dion header{padding-top:calc(3.1rem + env(safe-area-inset-top))}
#di .dii{width:.52rem;height:.52rem;border-radius:50%;background:#8f70ff;flex:none;
 box-shadow:0 0 0 0 rgba(143,112,255,.55);animation:dip 2.2s ease-out infinite}
#di.rest .dii{background:#33d9a0;box-shadow:0 0 0 0 rgba(51,217,160,.55);animation-name:dip2}
@keyframes dip{0%{box-shadow:0 0 0 0 rgba(143,112,255,.5)}70%{box-shadow:0 0 0 .5rem rgba(143,112,255,0)}100%{box-shadow:0 0 0 0 rgba(143,112,255,0)}}
@keyframes dip2{0%{box-shadow:0 0 0 0 rgba(51,217,160,.5)}70%{box-shadow:0 0 0 .5rem rgba(51,217,160,0)}100%{box-shadow:0 0 0 0 rgba(51,217,160,0)}}
#di b{font-variant-numeric:tabular-nums;letter-spacing:.02em}
#di .dib{border:0;border-radius:99px;background:rgba(255,255,255,.12);color:#fff;
 font:inherit;font-size:.7rem;padding:.32rem .62rem;line-height:1}
#di .dib:active{transform:scale(.94)}
</style><script id="dijs">(function(){
var el=document.createElement('div');el.id='di';
el.innerHTML='<i class="dii"></i><span id="dit"></span><button class="dib" id="dip">إيقاف</button>';
var shown=false,lastTxt='';
function place(){if(!el.isConnected)document.body.appendChild(el)}
function fmt(sec){var m=Math.floor(sec/60),s=sec%60;return m+':'+(s<10?'0':'')+s}
function paint(){
 place();
 var on=false,txt='',rest=false;
 try{if(typeof pomo!=='undefined'&&pomo.run){on=true;rest=pomo.mode!=='work';txt=(rest?'راحة ':'مذاكرة ')+fmt(pomo.left)}}catch(e){}
 if(on!==shown){shown=on;el.classList.toggle('on',on);document.body.classList.toggle('dion',on)}
 if(rest)el.classList.add('rest');else el.classList.remove('rest');
 if(txt&&txt!==lastTxt){lastTxt=txt;el.querySelector('#dit').textContent=txt}
}
el.querySelector('#dip').addEventListener('click',function(ev){
 ev.stopPropagation();
 try{pomo.run=false;pomo.left=pomo.left;pomoShow&&pomoShow()}catch(e){}
 paint();
});
el.addEventListener('click',function(){
 try{
  if(pomo.run){pomo.left=Math.max(0,Math.round((pomo.end-Date.now())/1000));pomo.run=false}
  else{pomo.end=Date.now()+pomo.left*1000;pomo.run=true}
  pomoShow&&pomoShow();
 }catch(e){}
 paint();
});
setInterval(paint,700);paint();
})();</script>
<style id="tkcs2">
.dsc{margin:.2rem 0 .8rem;padding:.75rem .8rem;border-radius:1.1rem;border:1px solid var(--line);background:linear-gradient(135deg,rgba(60,120,255,.10),rgba(255,150,60,.07))}
.dschd{display:flex;align-items:baseline;gap:.5rem;margin-bottom:.5rem}
.dschd b{font-size:.95rem}.dschd small{color:var(--mut);font-size:.72rem}
.dscs{display:flex;gap:.4rem}
.dscs input{flex:1;min-width:0}
.dscs button{padding:.5rem .9rem;border-radius:.8rem;border:0;background:var(--pri);color:#fff;font:inherit;font-size:.82rem;font-weight:700}
#dlist{margin-top:.5rem;max-height:15rem;overflow:auto}
.drow{display:flex;align-items:center;gap:.55rem;padding:.4rem 0;border-bottom:1px solid var(--line)}
.drow.on{background:rgba(90,150,255,.10);border-radius:.7rem}
.drow img{width:2.5rem;height:2.5rem;border-radius:.55rem;object-fit:cover;flex:none;background:#222}
.drow b{font-size:.84rem;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.drow small{color:var(--mut);font-size:.72rem}
.dplay{width:2.1rem;height:2.1rem;border-radius:50%;border:0;background:var(--pri);color:#fff;font-size:.8rem;flex:none}
.dly{border:1px solid var(--line);background:transparent;color:var(--tx);border-radius:.7rem;padding:.35rem .5rem;font:inherit;font-size:.7rem;flex:none}
.dlyr{margin-top:.5rem;border-top:1px solid var(--line);padding-top:.5rem}
.dlyr pre{white-space:pre-wrap;font:inherit;font-size:.8rem;max-height:12rem;overflow:auto;margin:.4rem 0 0;color:var(--tx);line-height:1.6}
</style>
<style id="mkcs">
.tk .tkpts{display:inline-block;font-size:.72rem;font-weight:700;color:var(--pri);background:color-mix(in srgb,var(--pri) 14%,transparent);border-radius:99px;padding:.22rem .6rem;margin:-.1rem 0 .45rem}
.mhero .mbig{display:flex;align-items:baseline;gap:.3rem;margin:.15rem 0 .3rem}
.mhero .mbig span{font-size:2.5rem;font-weight:800;line-height:1}
.mhero .mbig i{font-style:normal;color:var(--mut);font-size:.9rem}
.mhero .mrow{display:flex;gap:.9rem;flex-wrap:wrap;color:var(--mut);font-size:.78rem;margin-bottom:.6rem}
.mhero .mrow b{color:var(--tx)}
.mhero .mbudget{display:flex;gap:.45rem;margin-top:.6rem}
.mhero .mbudget input{flex:1}
.mamt{position:relative;display:flex;align-items:center}
.mamt input{font-size:1.9rem;font-weight:800;text-align:center;padding-block:.5rem}
.mamt span{position:absolute;inset-inline-start:.9rem;color:var(--mut);font-weight:700}
.mquick{display:flex;gap:.4rem;margin:.5rem 0}
.mquick button{flex:1;padding:.45rem 0;border-radius:.8rem;border:1px dashed var(--line);background:transparent;color:var(--mut);font:inherit;font-size:.8rem}
.mquick button:active{transform:scale(.96)}
.mchips{display:flex;gap:.35rem;overflow-x:auto;padding:.15rem 0 .5rem;scrollbar-width:none}
.mchips::-webkit-scrollbar{display:none}
.mchip{flex:none;padding:.4rem .8rem;border-radius:99px;border:1px solid var(--line);background:transparent;color:var(--mut);font:inherit;font-size:.78rem}
.mchip.on{background:var(--pri);border-color:var(--pri);color:#fff}
.hm-chart .hc.now span{color:var(--tx);font-weight:700}
</style>
<style id="tkcs">
.tk .tkbar{height:.4rem;border-radius:99px;background:var(--line);overflow:hidden;margin:.1rem 0 .7rem}
.tk .tkbar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--pri),var(--pri2,var(--pri)));transition:width .5s var(--ease)}
.tk .tklist{display:grid;gap:.4rem}
.tk .tki{display:flex;align-items:center;gap:.6rem;padding:.55rem .65rem;border-radius:.9rem;background:var(--card2,var(--card));border:1px solid var(--line);transition:.25s}
.tk .tki.ok{opacity:.55}
.tk .tki.ok .grow{text-decoration:line-through}
.tk .tkb{width:1.5rem;height:1.5rem;flex:none;border-radius:50%;border:2px solid var(--line);background:transparent;color:#fff;font-size:.8rem;line-height:1;display:grid;place-items:center}
.tk .tki.ok .tkb{background:var(--pri);border-color:var(--pri)}
/* ===== anime done mark ===== */
@keyframes fxSpin{to{transform:rotate(360deg)}}
@keyframes fxTwinkle{0%,100%{opacity:.15;transform:scale(.6) rotate(0)}50%{opacity:1;transform:scale(1.15) rotate(25deg)}}
.item input[type=checkbox]{position:relative;width:1.85rem;height:1.85rem;min-height:0;aspect-ratio:1}
.item input[type=checkbox]::before{content:'';position:absolute;inset:-.32rem;border-radius:50%;opacity:0;transition:opacity .45s;pointer-events:none;background:conic-gradient(from 0deg,#ffd54a,#ff5fa2,#8b5cf6,#38e8ff,#ffd54a);-webkit-mask:radial-gradient(farthest-side,transparent calc(100% - 2.6px),#000 calc(100% - 2.4px));mask:radial-gradient(farthest-side,transparent calc(100% - 2.6px),#000 calc(100% - 2.4px))}
.item input[type=checkbox]:checked{background:radial-gradient(circle at 32% 26%,rgba(255,255,255,.6),transparent 55%),linear-gradient(135deg,#ffd54a,#ff5fa2 55%,#8b5cf6);border-color:transparent;transform:scale(1.16);box-shadow:0 0 .7rem rgba(255,95,162,.55),0 0 1.5rem rgba(139,92,246,.3)}
.item input[type=checkbox]:checked::before{opacity:1;animation:fxSpin 2.8s linear infinite}
.item input[type=checkbox]:checked::after{color:#fff;font-size:1rem;text-shadow:0 0 .3rem rgba(255,255,255,.95),0 0 .7rem rgba(255,95,162,.9)}
.tk .tki.ok .tkb{position:relative;width:1.6rem;height:1.6rem;min-height:0;padding:0;aspect-ratio:1;background:radial-gradient(circle at 32% 26%,rgba(255,255,255,.6),transparent 55%),linear-gradient(135deg,#ffd54a,#ff5fa2 55%,#8b5cf6);border-color:transparent;box-shadow:0 0 .6rem rgba(255,95,162,.5),0 0 1.2rem rgba(139,92,246,.28);text-shadow:0 0 .3rem #fff}
.tk .tki.ok .tkb::before{content:'✦';position:absolute;top:-.5rem;right:-.4rem;font-size:.62rem;color:#ffd54a;text-shadow:0 0 .35rem #ffd54a;animation:fxTwinkle 1.8s ease-in-out infinite;pointer-events:none}
.tk .tki.ok{opacity:.72}
.btn.ok{background:linear-gradient(135deg,#34d27b,#38e8ff 78%,#8b5cf6);border-color:transparent;box-shadow:0 0 .45rem rgba(52,210,123,.3)}
.az.done{box-shadow:0 0 .55rem rgba(139,92,246,.22)}
.tk .tkadd{display:flex;gap:.45rem;margin-top:.7rem}
.tk .tkadd input{flex:1}
.tk .tkadd .btn{width:auto;padding-inline:1.1rem}
.tk .tkstreak{font-size:.78rem;color:var(--mut);margin-top:.5rem;min-height:1em}
</style>
<style id="ux1">
/* UX1 (v2.3.2): خطوط ومسافات أوضح + أداء أحسن على الموبايلات الضعيفة — نفس الألوان والهوية */
html{-webkit-text-size-adjust:100%;text-size-adjust:100%;scroll-padding-top:4rem}
body{background-attachment:scroll;line-height:1.7;text-rendering:auto;font-feature-settings:normal}
body::before{filter:none;animation:none}
@media (hover:hover) and (pointer:fine){html:not(.lite) body::before{animation:aurora 26s ease-in-out infinite alternate}}
h1,h2,h3{line-height:1.45}
small,.mut{line-height:1.6}
main{padding:.6rem .95rem}
.card{padding:1rem;margin:.85rem 0}
.item{padding:.75rem;gap:.75rem;margin-top:.55rem}
.btn,.opt,input,select,textarea{min-height:2.8rem}
textarea{min-height:5rem}
.x{min-width:2.6rem;min-height:2.6rem}
nav button{min-height:3.5rem}
a,button,input,select,textarea,.chip,.item,.sprow,nav button{touch-action:manipulation}
input[type=number],input[type=tel],input[type=email],input[type=password],input[type=search]{direction:ltr;text-align:right}
input::placeholder,textarea::placeholder{color:var(--mut);opacity:.85}
:focus-visible{outline:2px solid var(--pri);outline-offset:2px}
input:focus-visible,select:focus-visible,textarea:focus-visible{outline:none}
#nlist .item b,#nlist .item small,.sprow .spt,.sprow .sps,.item .grow b{unicode-bidi:plaintext}
.empty{padding:1.4rem 1rem;line-height:1.8}
@supports (content-visibility:auto) and (contain-intrinsic-size:auto 1px){
 .az{content-visibility:auto;contain-intrinsic-size:auto 11rem}
 #nlist .item,#qlist .item{content-visibility:auto;contain-intrinsic-size:auto 4.5rem}
}
/* skeleton */
.skl{position:relative;overflow:hidden;background:var(--card2);border-radius:.7rem}
.skl::after{content:"";position:absolute;inset:0;transform:translateX(-100%);background:linear-gradient(90deg,transparent,rgba(255,255,255,.09),transparent);animation:sklm 1.25s linear infinite}
@keyframes sklm{to{transform:translateX(100%)}}
.skln{height:1.15rem}.skls{height:.8rem;margin-top:.7rem}
#skel{position:fixed;inset:0;z-index:5;overflow:hidden;background:transparent}
.skwrap{max-width:45rem;margin:auto;padding:1.2rem .95rem}
.skhd{display:flex;align-items:center;gap:.7rem;margin-bottom:.5rem}
.skc{width:2.9rem;height:2.9rem;border-radius:1rem;flex:none}
.skgrow{flex:1}.skgrow b{display:block;height:.9rem;margin:.3rem 0;width:50%}.skgrow b+b{width:30%}
#app:not([hidden])~#skel,#auth:not([hidden])~#skel{display:none}
#vskel{max-width:45rem;margin:auto;padding:.6rem .95rem}
#view.pend{display:none}
/* وضع خفيف: من غير بلور/ظلال/حركة تقيلة */
.lite #splash,.lite .rip{display:none!important}
.lite .alert.bad,.lite #tbar.on,.lite #di .dii,.lite .pop,.lite header,.lite .authbox{animation:none!important}
.lite *{text-shadow:none!important}
.lite .card,.lite .btn,.lite .item{box-shadow:none!important}
.lite .skl::after{display:none}
@media (prefers-reduced-motion:reduce){.skl::after{animation:none}}
</style>
<script id="ux1js">
/* UX1: شاشة تحميل (skeleton) للتبويبات اللي بتتأخر + إعادة محاولة لو فشلت */
(function(){
 var vs=document.getElementById('vskel');
 if(!vs||typeof go!=='function'||typeof V!=='function')return;
 var pend=0,tm=0,tm2=0,cur='';
 var SK='<div class="card"><div class="skl skln" style="width:42%"></div><div class="skl skls" style="width:70%"></div><div class="skl skls" style="width:55%"></div></div>'
  +'<div class="card"><div class="skl skln" style="width:36%"></div><div class="skl skls" style="width:78%"></div><div class="skl skls" style="width:60%"></div></div>'
  +'<div class="card"><div class="skl skln" style="width:48%"></div><div class="skl skls" style="width:66%"></div></div>';
 function clear(){pend=0;clearTimeout(tm);clearTimeout(tm2);vs.hidden=true;var v=V();if(v)v.classList.remove('pend')}
 try{new MutationObserver(function(){if(pend)clear()}).observe(V(),{childList:true})}catch(e){}
 var g3=go;
 go=function(t){
  clear();pend=1;cur=t;
  tm=setTimeout(function(){if(!pend)return;vs.innerHTML=SK;vs.hidden=false;V().classList.add('pend')},150);
  tm2=setTimeout(function(){if(!pend)return;pend=0;vs.hidden=false;V().classList.add('pend');
   vs.innerHTML='<div class="card empty">⚠️ التحميل اتأخر قوي. اتأكد من النت وجرّب تاني.<br><br><button class="btn" id="vretry">↻ حاول تاني</button></div>';
   var b=document.getElementById('vretry');if(b)b.onclick=function(){go(cur)}},12000);
  return g3.apply(this,arguments)};
})();
</script>
<style id="anime">
[data-theme=tanjiro]{--bg:#070d09;--bg2:#0c1510;--card:#111c15;--card2:#1b2b21;--pri:#3fbf72;--pri2:#ff7a3d;--ok:#4fd187;--bad:#ff5a4d;--warn:#ffa53d;--tx:#eef7f0;--mut:#8fa898;--line:rgba(190,255,215,.11);--inp:#09120c;--nav:#0b130e;--glow1:#14502e;--glow2:rgba(255,106,40,.24);--sh:rgba(0,0,0,.5);--onpri:#06140b;--priGlow:rgba(63,191,114,.34)}
[data-theme=jjk]{--bg:#05050c;--bg2:#0a0a16;--card:#101022;--card2:#1b1b36;--pri:#8577ff;--pri2:#ff3b57;--ok:#43d9a3;--bad:#ff4d6a;--warn:#ffb347;--tx:#ecebff;--mut:#9795b9;--line:rgba(160,150,255,.13);--inp:#080814;--nav:#090914;--glow1:#2a1f7a;--glow2:rgba(255,40,80,.22);--sh:rgba(0,0,0,.55);--onpri:#0a0820;--priGlow:rgba(133,119,255,.38)}
[data-theme=tanjiro] body{background-image:conic-gradient(rgba(46,160,90,.11) 25%,transparent 0 50%,rgba(46,160,90,.11) 0 75%,transparent 0);background-size:72px 72px;background-attachment:scroll}
[data-theme=jjk] body{background-image:repeating-linear-gradient(115deg,rgba(133,119,255,.07) 0 1px,transparent 1px 18px),radial-gradient(60% 40% at 88% 0,rgba(255,59,87,.13),transparent 70%);background-attachment:scroll}
[data-theme=tanjiro] .card{border-color:rgba(63,191,114,.20)}
[data-theme=jjk] .card{border-color:rgba(133,119,255,.22)}
html:not(.lite)[data-theme=jjk] .btn{box-shadow:0 0 0 1px rgba(133,119,255,.45),0 .35rem 1.1rem var(--priGlow)}
html:not(.lite)[data-theme=tanjiro] .btn{box-shadow:0 .35rem 1.1rem var(--priGlow)}
</style>
<script id="bgjs">
function applyBg(){var b=document.body,u=null;try{u=localStorage.getItem('bgimg')}catch(e){}
 if(!u){b.style.backgroundImage='';b.style.backgroundSize='';b.style.backgroundPosition='';return}
 var lt=document.documentElement.dataset.theme=='light',o=lt?'rgba(255,255,255,.78),rgba(255,255,255,.88)':'rgba(0,0,0,.5),rgba(0,0,0,.72)';
 b.style.backgroundImage='linear-gradient('+o+'),url("'+u+'")';b.style.backgroundSize='cover';b.style.backgroundPosition='center';b.style.backgroundAttachment='scroll'}
function bgPick(inp){var f=inp.files&&inp.files[0];inp.value='';if(!f)return;
 var fr=new FileReader();
 fr.onerror=function(){toast('مش قادر أقرا الصورة')};
 fr.onload=function(){var im=new Image();
  im.onload=function(){try{var m=900,k=Math.min(1,m/Math.max(im.width,im.height)),c=document.createElement('canvas');
   c.width=Math.round(im.width*k);c.height=Math.round(im.height*k);c.getContext('2d').drawImage(im,0,0,c.width,c.height);
   localStorage.setItem('bgimg',c.toDataURL('image/jpeg',.72));applyBg();toast('اتحطت الخلفية');VIEWS.settings()}
   catch(e){toast('مقدرتش أحفظ الصورة (جرّب صورة أصغر)')}};
  im.onerror=function(){toast('الملف ده مش صورة')};im.src=String(fr.result)};
 fr.readAsDataURL(f)}
function bgClear(){try{localStorage.removeItem('bgimg')}catch(e){}applyBg();toast('اتشالت الخلفية');VIEWS.settings()}
(function(){var ap=applyPrefs;applyPrefs=function(){ap.apply(this,arguments);applyBg()};applyBg()})();
</script>
<style id="v36css">
/* ===================== v3.6.0: توزيع المذاكرة + سلسلة الأيام + مراجعة قبل الامتحان ===================== */
.v36lbig{display:flex;align-items:baseline;gap:.4rem;margin:.3rem 0 .4rem;flex-wrap:wrap}
.v36lbig b{font-size:1.95rem;font-weight:800;line-height:1;font-variant-numeric:tabular-nums}
.v36lbig i{font-style:normal;color:var(--mut);font-size:.9rem}
.v36subs{display:flex;flex-wrap:wrap;gap:.4rem;margin-top:.6rem;min-height:1.2rem}
.v36chip{padding:.3rem .6rem;border-radius:99px;background:var(--card2);color:var(--tx);font-size:.78rem;white-space:nowrap}
.v36chip b{font-weight:700}
.v36g3{display:grid;grid-template-columns:repeat(3,1fr);gap:.5rem;margin-top:.6rem}
.v36g3 .btn{padding:.8rem .2rem;font-size:.92rem;min-height:2.9rem}
.v36hrow{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin-top:.75rem}
.v36hrow .btn{min-height:2.9rem;font-size:.88rem;padding:.6rem .35rem}
.v36dr{width:100%;min-height:2.75rem;font-size:.86rem;margin:.5rem 0 0;background:var(--card2);color:var(--tx)}
#v36log select{margin-top:.1rem}
.lite .v36chip{box-shadow:none}
</style>
<script id="v36js">
/* ===================== v3.6.0 ===================== */
var PSUB='عام';
try{PSUB=localStorage.getItem('fox_psub')||'عام'}catch(e){}
function v36Goal(){var g=0;try{g=+localStorage.getItem('fox_sgoal')||0}catch(e){}return g>0?g:90}
function v36Fmt(m){m=Math.max(0,Math.round(+m||0));if(m<60)return m+' د';var h=Math.floor(m/60),r=m%60;return h+' س'+(r?' '+r+' د':'')}
function v36SetSub(v){PSUB=String(v||'عام')||'عام';try{localStorage.setItem('fox_psub',PSUB)}catch(e){}}
function v36Tree(){var o={};try{o=JSON.parse((typeof ST!=='undefined'&&ST.tree)||'{}')}catch(e){o={}}
 if(!o||typeof o!=='object')o={}
 o.days=(o.days&&typeof o.days==='object')?o.days:{}
 o.dsubs=(o.dsubs&&typeof o.dsubs==='object')?o.dsubs:{}
 return o}
function v36TreeSave(o){
 try{var j=JSON.stringify(o);if(j.length>15000){var ks=Object.keys(o.dsubs||{}).sort();while(ks.length>20&&JSON.stringify(o).length>15000)delete o.dsubs[ks.shift()];j=JSON.stringify(o)}
  ST.tree=j;setSetSoon('tree',j)}catch(e){}}
/* توزيع الدقايق على المواد (جوه نفس ملف الشجرة) */
function v36AddSub(mins,subj){
 try{
  var o=v36Tree(),t=ymd(new Date());
  o.dsubs[t]=o.dsubs[t]||{};
  var k=String(subj||'عام')||'عام';
  o.dsubs[t][k]=Math.round((+o.dsubs[t][k]||0)+mins);
  var ks=Object.keys(o.dsubs).sort();
  while(ks.length>45)delete o.dsubs[ks.shift()];
  v36TreeSave(o);
 }catch(e){}}
function v36Stat(){
 var o=v36Tree(),t=ymd(new Date()),d=o.days,ds=o.dsubs;
 var today=(o.today===t)?Math.max(0,Math.round(+o.todayMin||0)):0;
 var week=0,i,dd;
 for(i=0;i<7;i++){dd=ymd(new Date(Date.now()-i*864e5));week+=Math.max(0,+d[dd]||0)}
 var streak=0,p=new Date();
 if(!((+d[ymd(p)]||0)>0))p=new Date(Date.now()-864e5);
 while(streak<400&&((+d[ymd(p)]||0)>0)){streak++;p=new Date(p.getTime()-864e5)}
 var subs={},k;
 for(i=0;i<7;i++){dd=ymd(new Date(Date.now()-i*864e5));var day=ds[dd];if(!day)continue;
  for(k in day){if(!Object.prototype.hasOwnProperty.call(day,k))continue;subs[k]=(subs[k]||0)+(+day[k]||0)}}
 var arr=Object.keys(subs).map(function(x){return {subject:x,minutes:subs[x]}}).filter(function(x){return x.minutes>0}).sort(function(a,b){return b.minutes-a.minutes});
 return {today:today,week:Math.round(week),streak:streak,subs:arr}}
function v36Paint(){
 var s=v36Stat(),g=v36Goal();
 var min=document.getElementById('v36min');
 if(min){
  min.textContent=s.today;
  var bar=document.getElementById('v36bar');if(bar)bar.style.width=Math.min(100,Math.round(s.today/g*100))+'%';
  var gl=document.getElementById('v36goal');if(gl)gl.textContent='من هدف '+g+' دقيقة'+(s.today>=g?' — خلصته ✅':'');
  var st=document.getElementById('v36streak');if(st)st.textContent=(s.streak?('🔥 سلسلة '+s.streak+' يوم'):'ابدأ سلسلتك');
  var wk=document.getElementById('v36week');if(wk)wk.textContent='الأسبوع '+v36Fmt(s.week);
  var sb=document.getElementById('v36subs');
  if(sb){
   var top=s.subs.slice(0,5);
   sb.innerHTML=top.length?top.map(function(x){return '<span class="v36chip">'+esc(x.subject)+' · <b>'+v36Fmt(x.minutes)+'</b></span>'}).join(''):'<span class="mut" style="font-size:.78rem">لسه مفيش توزيع — اختار المادة واضغط +</span>';
  }
 }
 var h=document.getElementById('v36home');
 if(h&&h.dataset.mk!==undefined)h.innerHTML=v36HomeHTML(s,+h.dataset.mk||0);
}
function v36Log(mins,quiet){
 mins=Math.max(1,Math.round(+mins||0));
 try{if(typeof window.treeAdd==='function')window.treeAdd(mins*60)}catch(e){}
 v36AddSub(mins,PSUB);
 try{if(navigator.vibrate)navigator.vibrate(12)}catch(e){}
 if(!quiet)toast('✅ '+mins+' دقيقة'+(PSUB&&PSUB!=='عام'?' — '+PSUB:''));
 v36Paint();
 try{if(typeof window.treeRender==='function')window.treeRender(false)}catch(e){}
}
function v36Start(){
 go('study');
 setTimeout(function(){try{if(typeof pomo!=='undefined'&&!pomo.run)pomoToggle()}catch(e){}},350);
}
function v36HomeHTML(s,mk){
 var g=v36Goal(),p=Math.min(100,Math.round(s.today/g*100));
 return '<div class="row"><h3>🔥 مذاكرة النهاردة</h3><small>'+(s.streak?('سلسلة '+s.streak+' يوم'):'')+'</small></div>'
  +'<div class="v36lbig"><b>'+s.today+'</b><i>دقيقة</i><small class="mut" style="margin-inline-start:auto">هدف '+g+' · الأسبوع '+v36Fmt(s.week)+'</small></div>'
  +'<div class="bar"><i style="width:'+p+'%"></i></div>'
  +'<div class="v36hrow"><button class="btn sec" onclick="v36Start()">⏱ ابدأ مذاكرة</button>'
  +'<button class="btn sec" onclick="VIEWS.mistakes()">🧠 '+(mk?('راجع '+mk+' غلطة'):'دفتر أخطائي')+'</button></div>';
}
function v36StudyCard(){
 var pm=document.getElementById('pm');if(!pm)return;
 var card=pm.closest('.card');if(!card||document.getElementById('v36log'))return;
 var opts=['عام'];
 try{[].forEach.call(document.querySelectorAll('#sl option'),function(o){var v=o.value;if(v&&opts.indexOf(v)<0)opts.push(v)})}catch(e){}
 if(opts.indexOf(PSUB)<0)opts.push(PSUB);
 var d=document.createElement('div');d.className='card';d.id='v36log';
 d.innerHTML='<div class="row"><h3>⏱ سجل المذاكرة</h3><small id="v36streak">—</small></div>'
  +'<div class="v36lbig"><b id="v36min">0</b><i>دقيقة النهاردة</i><small id="v36week" class="mut" style="margin-inline-start:auto"></small></div>'
  +'<div class="bar"><i id="v36bar" style="width:0%"></i></div>'
  +'<small id="v36goal" class="mut">من هدف 90 دقيقة</small>'
  +'<div class="v36subs" id="v36subs"></div>'
  +'<small class="mut" style="display:block;margin:.8rem 0 .3rem">بتذاكر إيه؟</small>'
  +'<select id="psub" onchange="v36SetSub(this.value)">'+opts.map(function(x){return '<option'+(x===PSUB?' selected':'')+'>'+esc(x)+'</option>'}).join('')+'</select>'
  +'<div class="v36g3"><button class="btn sec" onclick="v36Log(15)">+15 د</button><button class="btn sec" onclick="v36Log(30)">+30 د</button><button class="btn sec" onclick="v36Log(45)">+45 د</button></div>'
  +'<small class="mut" style="display:block;margin-top:.55rem;font-size:.72rem">لو ذاكرت من غير المؤقت، اضغط الزرار. المؤقت بيسجل لوحده على المادة اللي مختارة.</small>';
 card.parentNode.insertBefore(d,card.nextSibling);
 v36Paint();
}
function v36HomeCard(){
 if(document.getElementById('v36home'))return;
 var hero=document.querySelector('#view .card');if(!hero)return;
 var d=document.createElement('div');d.className='card';d.id='v36home';d.dataset.mk='0';
 d.innerHTML=v36HomeHTML(v36Stat(),0);
 hero.parentNode.insertBefore(d,hero.nextSibling);
 Promise.resolve().then(function(){
  return api('mistakes').then(function(M){
   var n=(M||[]).filter(function(x){return x.due_today}).length;
   var el=document.getElementById('v36home');if(!el)return;
   el.dataset.mk=String(n);el.innerHTML=v36HomeHTML(v36Stat(),n);
  },function(){});
 });
}
/* ---------- المؤقت: أول ما جلسة تخلص، تتسجل على المادة ---------- */
(function(){
 var st={run:false,mode:'work',start:2700};
 setInterval(function(){
  try{
   var run=!!pomo.run,mode=pomo.mode,left=pomo.left;
   if(run&&!st.run&&mode==='work')st.start=left;
   if(st.run&&!run&&st.mode==='work'){
    var rest=(mode==='rest')?0:left;
    var el=st.start-rest;
    if(el>=60)v36Log(el/60,mode==='rest');
   }
   if(document.getElementById('v36min')&&run)v36Paint();
   st.run=run;st.mode=mode;
  }catch(e){}
 },2000);
})();
/* ---------- مراجعة قبل الامتحان ---------- */
var DR={list:[],i:0,score:0,subject:''};
async function v36Drill(subject){
 var key=String(subject||'').trim(),base=key.split(' - ')[0].trim()||key,mk=[],all=[];
 try{var r=await Promise.all([api('mistakes'),api('quiz_q')]);mk=r[0]||[];all=r[1]||[]}catch(e){toast('⚠️ '+e.message);return}
 function same(s){s=String(s||'').trim();return s===key||s===base||s.indexOf(base)===0}
 var qids={},pool=[];
 mk.filter(function(x){return same(x.subject)}).sort(function(a,b){return (+a.box)-(+b.box)}).slice(0,8).forEach(function(x){
  if(x.qid)qids[x.qid]=1;
  pool.push({id:x.id,mk:1,subject:x.subject||key,q:x.q,a:x.a,b:x.b,c:x.c,d:x.d,correct:+x.correct||0});
 });
 shuffle(all.filter(function(q){return same(q.subject)&&!qids[q.id]})).slice(0,Math.max(4,15-pool.length)).forEach(function(q){
  pool.push({id:q.id,mk:0,subject:q.subject||key,q:q.q,a:q.a,b:q.b,c:q.c,d:q.d,correct:+q.correct||0});
 });
 if(!pool.length)return toast('مفيش أسئلة في المادة دي لسه');
 DR={list:shuffle(pool).slice(0,15),i:0,score:0,subject:key};
 v36DrillAsk();
}
function v36DrillAsk(){
 var q=DR.list[DR.i];if(!q)return v36DrillEnd();
 var opts=[q.a,q.b,q.c,q.d];
 V().innerHTML='<div class="card"><div class="row"><span class="chip">'+esc(q.subject||'')+'</span><span class="mut">'+(DR.i+1)+' / '+DR.list.length+'</span></div>'
  +'<div class="bar" style="margin-top:.5rem"><i style="width:'+Math.round(DR.i/Math.max(1,DR.list.length)*100)+'%"></i></div>'
  +'<h3 style="margin:.8rem 0;line-height:1.8">'+esc(q.q)+'</h3>'
  +'<div id="dro">'+opts.map(function(t,i){return '<button class="btn sec" style="margin-top:.5rem;text-align:right;min-height:3rem;line-height:1.5" onclick="v36DrillPick('+i+')">'+'أبجد'[i]+') '+esc(t)+'</button>'}).join('')+'</div><div id="drf"></div></div>';
 try{scrollTo(0,0)}catch(e){}
}
async function v36DrillPick(i){
 var q=DR.list[DR.i],box=document.getElementById('dro');
 if(!q||!box||box.dataset.lk)return;
 box.dataset.lk='1';
 var ok=i===q.correct;
 [].forEach.call(box.children,function(b,n){b.disabled=true;if(n===q.correct)b.classList.add('ok');if(n===i&&!ok)b.classList.add('bad')});
 if(ok)DR.score++;
 try{if(navigator.vibrate)navigator.vibrate(ok?25:[60,40,60])}catch(e){}
 try{
  if(q.mk)await api('mistakes/answer','POST',{id:q.id,ok:ok?1:0});
  else if(!ok)await api('mistakes/add','POST',{qid:q.id||0,subject:q.subject,q:q.q,a:q.a,b:q.b,c:q.c,d:q.d,correct:q.correct});
 }catch(e){}
 var f=document.getElementById('drf');if(!f)return;
 f.innerHTML='<div class="card" style="margin-top:.7rem"><b>'+(ok?'✅ صح':'❌ الصح: '+'أبجد'[q.correct]+') '+esc([q.a,q.b,q.c,q.d][q.correct]))+'</b>'
  +(ok?'':'<div class="mut" style="margin-top:.3rem">اتحفظ في دفتر أخطائك</div>')
  +'<button class="btn" style="margin-top:.7rem" onclick="v36DrillNext()">'+(DR.i+1<DR.list.length?'السؤال اللي بعده':'خلصت')+'</button></div>';
}
function v36DrillNext(){DR.i++;v36DrillAsk()}
function v36DrillEnd(){
 var p=DR.list.length?DR.score/DR.list.length:0;
 V().innerHTML='<div class="card" style="text-align:center"><div style="font-size:2.8rem">'+(p>=.7?'🎯':p>=.4?'👏':'💪')+'</div><h3>'+DR.score+' من '+DR.list.length+'</h3><p class="mut">'+esc(DR.subject)+'</p><button class="btn" onclick="VIEWS.study()">رجوع للمذاكرة</button></div>';
}
/* ---------- كل غلطة في الكويز تدخل دفتر الأخطاء ---------- */
(function(){
 var p0=(typeof pick==='function')?pick:null;
 if(!p0)return;
 pick=function(k){
  var q=(typeof Q!=='undefined')?Q.cur:null,wasDone=!!(typeof Q!=='undefined'&&Q.done);
  var r=p0.apply(this,arguments);
  try{
   if(!wasDone&&q&&k!=q.correct)
    api('mistakes/add','POST',{qid:q.id||0,subject:q.subject||'',q:q.q,a:q.a,b:q.b,c:q.c,d:q.d,correct:+q.correct||0}).catch(function(){});
  }catch(e){}
  return r;
 };
})();
/* ---------- ربط شاشتي المذاكرة والرئيسية ---------- */
(function(){
 var s0=VIEWS.study;
 VIEWS.study=async function(){var r=await s0.apply(this,arguments);try{v36StudyCard()}catch(e){}return r};
 var h0=VIEWS.home;
 VIEWS.home=async function(){var r=await h0.apply(this,arguments);try{v36HomeCard()}catch(e){}return r};
})();
</script>
<style id="v37css">
/* ===================== v3.7.0 ===================== */
#v37bar{position:fixed;top:0;left:0;right:0;z-index:60;display:flex;align-items:center;gap:.5rem;
 padding:calc(env(safe-area-inset-top) + .55rem) .8rem .55rem;background:linear-gradient(135deg,rgba(18,195,165,.96),rgba(10,154,168,.96));
 color:#04211c;font-weight:700;font-size:.86rem;box-shadow:0 6px 20px rgba(0,0,0,.35);transform:translateY(-130%);transition:transform .45s var(--ease)}
#v37bar.on{transform:none}
#v37bar .grow{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#v37bar button{background:rgba(0,0,0,.16);color:#04211c;border-radius:.7rem;padding:.45rem .6rem;font-size:.8rem;min-height:2.2rem}
body.v37b{padding-top:3.1rem}
.v37day{margin-top:.7rem}
.v37day .dh{display:flex;align-items:center;justify-content:space-between;font-weight:700;font-size:.92rem;margin-bottom:.35rem}
.v37day .dh small{font-weight:400;color:var(--mut)}
.v37day.today .dh b{color:var(--pri)}
.v37row{display:flex;align-items:center;gap:.55rem;padding:.55rem .6rem;border-radius:.8rem;background:rgba(128,128,128,.09);margin-top:.4rem}
.v37row b{font-variant-numeric:tabular-nums}
.v37row .tm{min-width:3.4rem;font-weight:700;font-size:.85rem;color:var(--pri)}
.v37row .grow{font-size:.9rem}
.v37row .x{padding:.3rem .5rem;min-height:2.2rem;min-width:2.2rem}
.v37empty{color:var(--mut);font-size:.85rem;padding:.3rem 0}
.v37form{display:grid;grid-template-columns:1fr 1fr;gap:.5rem;margin-top:.6rem}
.v37form .full{grid-column:1/-1}
.v37plan .pl{display:flex;align-items:center;gap:.6rem;margin-top:.6rem}
.v37plan .pl .grow{min-width:0}
.v37plan .pl b{font-size:.9rem}
.v37plan .pl small{display:block;color:var(--mut);font-size:.74rem}
.v37plan .pl .bar{flex:1;margin:0}
.v37g{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;margin-top:.6rem}
.v37k{background:rgba(128,128,128,.09);border-radius:.9rem;padding:.7rem}
.v37k b{display:block;font-size:1.35rem;font-variant-numeric:tabular-nums}
.v37k small{color:var(--mut);font-size:.75rem}
.v37sr{display:block;width:100%;text-align:right;padding:.65rem .7rem;border-radius:.8rem;background:rgba(128,128,128,.09);margin-top:.45rem;color:var(--tx);font:inherit}
.v37sr b{display:block;font-size:.9rem}
.v37sr small{color:var(--mut);font-size:.75rem}
.v37tag{display:inline-block;padding:.15rem .5rem;border-radius:99px;background:var(--card2);font-size:.7rem;color:var(--mut);margin-inline-start:.35rem}
.v37grow{display:flex;align-items:center;gap:.5rem;margin-top:.5rem}
.v37grow input{flex:1}
.v37grow input.sm{max-width:5.2rem}
.v37sw{display:flex;align-items:center;justify-content:space-between;gap:.6rem;margin-top:.6rem;font-size:.88rem}
#v37print{display:none}
@media print{
 @page{size:A4;margin:14mm 12mm}
 html,body{background:#fff!important;color:#000!important;padding:0!important}
 body>*{display:none!important}
 #v37print{display:block!important;color:#000;font-family:system-ui,"Segoe UI",Tahoma,Arial,sans-serif}
 #v37print h1{font-size:18pt;margin:0 0 2mm}
 #v37print .meta{font-size:9pt;color:#555;margin-bottom:6mm}
 #v37print .n{page-break-inside:avoid;border:1px solid #ddd;border-radius:3mm;padding:3mm 4mm;margin-bottom:3mm}
 #v37print .n .d{font-size:8.5pt;color:#666;margin-bottom:1mm}
 #v37print .n p{margin:0;font-size:11pt;line-height:1.7;white-space:pre-wrap}
 #v37print .ft{margin-top:6mm;font-size:8.5pt;color:#666;text-align:center}
}
</style>
<script id="v37js">
/* ===================== v3.7.0: جدول الدروس + خطة الأسبوع + الملخص + البحث + المجموع + الطباعة ===================== */
var V37={};
/* ---------- أدوات ---------- */
function v37Get(k,def){try{var v=ST[k];if(v===undefined||v==='')return def;var o=JSON.parse(v);return o===null?def:o}catch(e){return def}}
function v37Set(k,v){try{var j=JSON.stringify(v);ST[k]=j;setSetSoon(k,j)}catch(e){}}
function v37Today(){return ymd(new Date())}
function v37Min(t){var m=String(t||'').match(/^(\d{1,2}):(\d{2})$/);return m?(+m[1])*60+(+m[2]):-1}
function v37Clock(){var d=new Date();return d.getHours()*60+d.getMinutes()}
var V37D=['الأحد','الاتنين','الثلاثاء','الأربعاء','الخميس','الجمعة','السبت'];
/* ---------- 1) جدول الدروس ---------- */
var V37SEED={6:[['11:00',''],['13:00','']],0:[['11:30','عربي'],['13:00','إنجليزي']],1:[['11:00','تاريخ'],['14:00','برمجة']],
 2:[['11:00','تاريخ'],['13:00','تاريخ']],3:[['11:30','عربي'],['13:00','إنجليزي']],4:[['10:00','برمجة'],['14:00','برمجة']],5:[]};
function v37Sched(){var s=v37Get('sched',null);if(!s||typeof s!=='object'){s={};for(var k in V37SEED){if(Object.prototype.hasOwnProperty.call(V37SEED,k))s[k]=V37SEED[k].slice()}v37Set('sched',s)}return s}
function v37Day(d){var s=v37Sched(),a=s[String(d)]||[];return a.slice().sort(function(x,y){return v37Min(x[0])-v37Min(x[1])})}
function v37AddLesson(){
 var d=val('v37d'),t=val('v37t'),s=val('v37s');
 if(v37Min(t)<0)return toast('اكتب الوقت زي 11:30');
 var sc=v37Sched();sc[String(d)]=sc[String(d)]||[];sc[String(d)].push([t,s]);v37Set('sched',sc);
 toast('✅ اتضاف');VIEWS.sched();
}
function v37DelLesson(d,i){var sc=v37Sched(),a=sc[String(d)]||[];a.splice(i,1);sc[String(d)]=a;v37Set('sched',sc);VIEWS.sched()}
function v37Notif(){
 var on=ST.v37notif==='1';
 if(!on){
  if(!('Notification' in window))return toast('المتصفح ده مش بيدعم التنبيهات');
  Notification.requestPermission().then(function(p){
   if(p==='granted'){setSet('v37notif','1');toast('✅ التنبيه شغال والتطبيق مفتوح');VIEWS.sched()}
   else toast('الإذن مرفوض من المتصفح');
  });
 }else{setSet('v37notif','0');VIEWS.sched()}
}
VIEWS.sched=function(){
 var sc=v37Sched(),td=new Date().getDay(),h='';
 for(var d=0;d<7;d++){
  var a=v37Day(d),isT=d===td;
  h+='<div class="v37day'+(isT?' today':'')+'"><div class="dh"><b>'+V37D[d]+(isT?' (النهاردة)':'')+'</b><small>'+(a.length?a.length+' درس':'راحة')+'</small></div>';
  if(!a.length)h+='<div class="v37empty">مفيش دروس</div>';
  a.forEach(function(x,i){
   h+='<div class="v37row"><span class="tm">'+esc(x[0])+'</span><span class="grow">'+esc(x[1]||'درس')+'</span>'
    +'<button class="x" onclick="v37DelLesson('+d+','+i+')" aria-label="مسح">✕</button></div>';
  });
  h+='</div>';
 }
 var perm=('Notification' in window)?Notification.permission:'unsupported';
 V().innerHTML='<div class="card"><h3>🗓 جدول الدروس</h3>'
  +'<p class="mut" style="margin:.2rem 0 .6rem">ضيف دروسك هنا، والتطبيق ينبهك قبل الدرس بنص ساعة وهو مفتوح.</p>'
  +'<div class="v37sw"><span>تنبيه المتصفح (والتطبيق مفتوح)</span><button class="btn sec" style="width:auto;min-height:2.5rem" onclick="v37Notif()">'+(ST.v37notif==='1'?'مشغّل':'مقفول')+'</button></div>'
  +'<small class="mut" style="display:block;margin-top:.4rem;font-size:.72rem">'+(perm==='granted'?'المتصفح سامح بالتنبيهات ✅':perm==='denied'?'المتصفح رافض التنبيهات — غيّرها من إعدادات الموقع':'لسه محتاج إذن المتصفح')+'</small>'
  +'<div class="v37form"><select id="v37d">'+V37D.map(function(n,i){return '<option value="'+i+'"'+(i===td?' selected':'')+'>'+n+'</option>'}).join('')+'</select>'
  +'<input id="v37t" type="time" value="11:00" dir="ltr">'
  +'<input id="v37s" class="full" placeholder="المادة (اختياري)" maxlength="40">'
  +'<button class="btn full" onclick="v37AddLesson()">ضيف درس</button></div></div>'
  +'<div class="card">'+h+'</div>';
};
/* ---------- تنبيه الدرس (جوه التطبيق) ---------- */
function v37Check(){
 try{
  if(!ME)return;
  var now=v37Clock(),a=v37Day(new Date().getDay()),best=null;
  for(var i=0;i<a.length;i++){var m=v37Min(a[i][0]);if(m>=now&&m-now<=30&&(!best||m<best.m))best={m:m,t:a[i][0],s:a[i][1]}}
  var bar=document.getElementById('v37bar');
  if(!bar){bar=document.createElement('div');bar.id='v37bar';bar.innerHTML='<span style="font-size:1.1rem">🔔</span><span class="grow" id="v37bt"></span><button id="v37bx">تمام</button>';document.body.appendChild(bar);
   bar.querySelector('#v37bx').onclick=function(){try{localStorage.setItem('fox_bn',bar.dataset.k||'')}catch(e){}bar.classList.remove('on');document.body.classList.remove('v37b')}}
  if(!best){bar.classList.remove('on');document.body.classList.remove('v37b');return}
  var key=v37Today()+' '+best.t;
  var done='';try{done=localStorage.getItem('fox_bn')||''}catch(e){}
  if(done===key){bar.classList.remove('on');document.body.classList.remove('v37b');return}
  bar.dataset.k=key;
  var left=best.m-now;
  document.getElementById('v37bt').textContent='درس '+(best.s||'')+' الساعة '+best.t+(left<=0?' — دلوقتي':(left<60?' — باقي '+left+' دقيقة':' — باقي ساعة'));
  bar.classList.add('on');document.body.classList.add('v37b');
  if(ST.v37notif==='1'&&('Notification' in window)&&Notification.permission==='granted'&&V37.notified!==key){
   V37.notified=key;
   try{new Notification('درس '+(best.s||'')+' — '+best.t,{body:'باقي '+Math.max(0,left)+' دقيقة',tag:key})}catch(e){}
   try{localStorage.setItem('fox_bn',key)}catch(e){}
  }
 }catch(e){}
}
setInterval(v37Check,60000);
/* ---------- 3) خطة الأسبوع ---------- */
function v37PlanCard(){
 var pm=document.getElementById('v36log');if(!pm)return;
 if(document.getElementById('v37plan'))return;
 var s=v36Stat(),today=new Date().getDay(),a=v37Day(today);
 var o=v36Tree(),ds=o.dsubs||{},t=v37Today();
 var todaySubs=ds[t]||{};
 function doneOf(name){
  var n=0;
  for(var k in todaySubs){if(!Object.prototype.hasOwnProperty.call(todaySubs,k))continue;
   if(k===name||k.indexOf(name)===0||name.indexOf(k)===0)n+=+todaySubs[k]||0}
  return n;
 }
 /* تعويض: أيام فاتت من أول الأسبوع */
 var ws=new Date();ws.setDate(ws.getDate()-((ws.getDay()+1)%7));
 var miss=0,days=[];
 var firstDay='';try{var _ks=Object.keys(o.days||{}).sort();firstDay=_ks.length?_ks[0]:''}catch(e){}
 for(var d=0;d<7&&firstDay;d++){
  var dd=new Date(ws.getTime()+d*864e5);if(dd>new Date())break;
  var kk=ymd(dd),less=v37Day(dd.getDay()),target=less.length*45;
  var got=0,sub=ds[kk]||{};
  for(var s2 in sub){if(Object.prototype.hasOwnProperty.call(sub,s2))got+=+sub[s2]||0}
  if(kk!==t&&kk>=firstDay&&target>got)miss+=target-got;
 }
 if(miss>120)miss=120;
 var items=a.length?a.map(function(x){return {n:x[1]||'مذاكرة',m:45}}):[{n:'مراجعة حرة',m:45}];
 var h='<div class="card v37plan" id="v37plan"><div class="row"><h3>📋 خطة النهاردة</h3><small>'+V37D[today]+'</small></div>';
 if(!a.length)h+='<p class="mut" style="margin:.3rem 0 .6rem">مفيش دروس النهاردة — يوم راحة، أو ذاكر اللي أنت عايزه.</p>';
 h+=items.map(function(x){
  var got=doneOf(x.n),p=Math.min(100,Math.round(got/x.m*100));
  return '<div class="pl"><div class="grow"><b>'+esc(x.n)+'</b><small>'+Math.round(got)+' من '+x.m+' دقيقة</small></div>'
   +'<div class="bar"><i style="width:'+p+'%"></i></div>'
   +'<button class="btn sec" style="width:auto;min-height:2.5rem;padding:.4rem .7rem;font-size:.8rem" onclick="v37PlanStart(\''+esc(x.n)+'\')">▶</button></div>';
 }).join('');
 h+='<div class="row" style="margin-top:.8rem"><small class="mut">'+(miss>0?('عليك تعويض '+miss+' دقيقة من أيام فاتت'):'مفيش تعويض — ماشي زي الخطة')+'</small>'
  +'<small class="mut">'+(s.today)+' / '+((a.length||1)*45)+' د</small></div></div>';
 var _d=document.createElement('div');_d.innerHTML=h;pm.insertAdjacentElement('afterend',_d.firstElementChild);
}
function v37PlanStart(sub){
 PSUB=sub;try{localStorage.setItem('fox_psub',PSUB)}catch(e){}
 var sel=document.getElementById('psub');if(sel)sel.value=PSUB;
 if(typeof pomo!=='undefined'&&!pomo.run)pomoToggle();
 toast('يلا نذاكر '+sub+' 💪');
 try{window.scrollTo({top:0,behavior:'smooth'})}catch(e){}
}
/* ---------- 4) ملخص الأسبوع ---------- */
function v37WeekData(){
 var now=new Date(),ws=new Date(now);ws.setDate(now.getDate()-((now.getDay()+1)%7));
 var o=v36Tree(),ds=o.dsubs||{},days=o.days||{};
 var mins=0,subs={},i,kk;
 for(i=0;i<7;i++){kk=ymd(new Date(ws.getTime()+i*864e5));if(new Date(ws.getTime()+i*864e5)>now)break;
  mins+=Math.max(0,+days[kk]||0);var sd=ds[kk]||{};
  for(var k in sd){if(Object.prototype.hasOwnProperty.call(sd,k))subs[k]=(subs[k]||0)+(+sd[k]||0)}}
 var arr=Object.keys(subs).map(function(x){return {n:x,m:subs[x]}}).sort(function(a,b){return b.m-a.m});
 return {start:ymd(ws),mins:Math.round(mins),subs:arr};
}
async function v37WeekView(){
 var w=v37WeekData(),h='';
 var L=[],MKX=[],E=[],SC=[],TK=[];
 try{var r=await Promise.all([api('lessons'),api('mistakes'),api('expenses?days=60'),api('scores'),api('tasks')]);L=r[0]||[];MKX=r[1]||[];E=r[2]||[];SC=r[3]||[];TK=r[4]||[]}catch(e){}
 var done=L.filter(function(x){return x.done}).length;
 var mast=MKX.filter(function(x){return +x.box>=2}).length;
 var exp=E.filter(function(x){return x.at>=w.start}).reduce(function(a,x){return a+x.amount},0);
 var sc=SC.filter(function(x){return (x.at||'')>=w.start});
 var best=sc.length?Math.max.apply(null,sc.map(function(x){return x.score})):0;
 h+='<div class="card"><div class="row"><h3>📊 ملخص الأسبوع</h3><small>من '+fd(w.start)+'</small></div>'
  +'<div class="v37g"><div class="v37k"><b>'+v36Fmt(w.mins)+'</b><small>مذاكرة الأسبوع</small></div>'
  +'<div class="v37k"><b>'+Math.round(exp)+' ج</b><small>مصاريف الأسبوع</small></div>'
  +'<div class="v37k"><b>'+done+' / '+L.length+'</b><small>دروس خلصتها</small></div>'
  +'<div class="v37k"><b>'+mast+'</b><small>سؤال اتقنته</small></div></div>'
  +(sc.length?('<div class="row" style="margin-top:.7rem"><small class="mut">أحسن نتيجة كويز الأسبوع</small><b>'+best+' نقطة</b></div>'):'')
  +'</div>';
 if(w.subs.length){
  h+='<div class="card"><h3>وقتك لكل مادة</h3>'+w.subs.slice(0,6).map(function(x){
   var p=Math.min(100,Math.round(x.m/Math.max(1,w.subs[0].m)*100));
   return '<div class="pl"><div class="grow"><b>'+esc(x.n)+'</b><small>'+v36Fmt(x.m)+'</small></div><div class="bar"><i style="width:'+p+'%"></i></div></div>';
  }).join('')+'</div>';
 }
 var weak=MKX.filter(function(x){return +x.box<2});
 var bySub={};weak.forEach(function(x){var s=x.subject||'غير محدد';bySub[s]=(bySub[s]||0)+1});
 var wa=Object.keys(bySub).map(function(k){return [k,bySub[k]]}).sort(function(a,b){return b[1]-a[1]});
 if(wa.length)h+='<div class="card"><h3>محتاج مراجعة</h3>'+wa.slice(0,4).map(function(x){return '<div class="row" style="margin-top:.5rem"><span>'+esc(x[0])+'</span><span class="mut">'+x[1]+' سؤال</span></div>'}).join('')+'</div>';
 V().innerHTML=h;
}
VIEWS.week=async function(){await v37WeekView()};
function v37FridayCard(){
 var el0=document.getElementById('v37friday');if(el0)return;
 if(new Date().getDay()!==5)return;
 var hero=document.querySelector('#view .card');if(!hero)return;
 var w=v37WeekData();
 var d=document.createElement('div');d.className='card';d.id='v37friday';
 d.innerHTML='<div class="row"><h3>📊 ملخص أسبوعك</h3><small>النهاردة الجمعة</small></div>'
  +'<div class="v37lbig" style="display:flex;align-items:baseline;gap:.4rem;margin:.3rem 0 .5rem"><b style="font-size:1.9rem;font-weight:800">'+v36Fmt(w.mins)+'</b><i style="font-style:normal;color:var(--mut);font-size:.9rem">مذاكرة</i></div>'
  +'<button class="btn sec" style="min-height:2.9rem" onclick="go(\'week\')">شوف الملخص كامل</button>';
 hero.parentNode.insertBefore(d,hero.nextSibling);
}
/* ---------- 5) بحث شامل ---------- */
var V37Q='';
VIEWS.search=function(){
 V().innerHTML='<div class="card"><h3>🔎 بحث شامل</h3><input id="v37q" placeholder="اكتب كلمة… (دروس، ملاحظات، غلطات، مهام)" value="'+esc(V37Q)+'" oninput="v37Search(this.value)"><small class="mut" style="display:block;margin-top:.5rem;font-size:.72rem">بيدوّر في دروسك وملاحظاتك ودفتر أخطائك ومهامك وأماكنك ومصاريفك.</small></div><div id="v37res"></div>';
 if(V37Q)v37Search(V37Q);
};
function v37Hl(txt,q){var s=esc(txt);if(!q)return s;try{var r=new RegExp('('+q.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+')','gi');return s.replace(r,'<b style="color:var(--pri)">$1</b>')}catch(e){return s}}
function v37Search(q){
 V37Q=q;clearTimeout(V37.t);V37.t=setTimeout(function(){v37Run(q)},260);
}
async function v37Run(q){
 var box=document.getElementById('v37res');if(!box)return;
 q=String(q||'').trim();if(q.length<2){box.innerHTML='<div class="card empty">اكتب حرفين على الأقل</div>';return}
 var L=[],N=[],M=[],T=[],P=[],E=[],QZ=null;
 try{
  var r=await Promise.all([api('lessons'),api('notes'),api('mistakes'),api('tasks'),api('places'),api('expenses?days=60')]);
  L=r[0]||[];N=r[1]||[];M=r[2]||[];T=r[3]||[];P=r[4]||[];E=r[5]||[];
 }catch(e){}
 try{var z=swGet('quiz_q');if(z)QZ=z}catch(e){}
 var ql=q.toLowerCase(),has=function(s){return String(s||'').toLowerCase().indexOf(ql)>=0};
 var out=[],n=0;
 function add(tag,title,sub,act){if(n>=25)return;n++;out.push('<button class="v37sr" onclick="'+act+'"><b>'+title+'<span class="v37tag">'+tag+'</span></b><small>'+sub+'</small></button>')}
 L.filter(function(x){return has(x.title)||has(x.subject)}).slice(0,6).forEach(function(x){add('درس',v37Hl(x.title,q),esc(x.subject)+(x.done?' · خلصته':''),"go('study')")});
 N.filter(function(x){return has(x.text)}).slice(0,6).forEach(function(x){add('ملاحظة',v37Hl(String(x.text).slice(0,90),q),fdt(x.created),"go('notes')")});
 M.filter(function(x){return has(x.q)||has(x.subject)}).slice(0,6).forEach(function(x){add('غلطة',v37Hl(String(x.q).slice(0,90),q),esc(x.subject||''),"go('mistakes')")});
 T.filter(function(x){return has(x.title)}).slice(0,4).forEach(function(x){add('مهمة',v37Hl(x.title,q),(x.done?'خلصتها':'مفتوحة'),"go('home')")});
 P.filter(function(x){return has(x.name)||has(x.note)}).slice(0,4).forEach(function(x){add('مكان',v37Hl(x.name,q),esc(x.cat||''),"go('places')")});
 E.filter(function(x){return has(x.note)}).slice(0,4).forEach(function(x){add('مصروف',v37Hl(x.note,q),esc(x.amount)+' ج · '+fd(x.at),"go('money')")});
 if(QZ)QZ.filter(function(x){return has(x.q)}).slice(0,4).forEach(function(x){add('سؤال',v37Hl(String(x.q).slice(0,90),q),esc(x.subject||''),"go('quiz')")});
 box.innerHTML=out.length?('<div class="card"><div class="row"><h3>نتايج «'+esc(q)+'»</h3><small>'+n+'</small></div></div>'+out.join('')):'<div class="card empty">مفيش حاجة فيها «'+esc(q)+'»</div>';
}
/* ---------- 6) مجموع البكالوريا ---------- */
function v37Grades(){
 var g=v37Get('grades',null);
 if(!g||!g.length){g=[{n:'عربي',s:0,m:100},{n:'إنجليزي',s:0,m:100},{n:'تاريخ',s:0,m:100},{n:'برمجة',s:0,m:100}];v37Set('grades',g)}
 return g;
}
VIEWS.grade=function(){
 var g=v37Grades(),tot=0,mx=0;
 g.forEach(function(x){tot+=+x.s||0;mx+=+x.m||0});
 var pct=mx?tot/mx*100:0;
 var target=+(ST.gtarget||85);
 var remMx=mx-g.filter(function(x){return (+x.m||0)>0&&(+x.s||0)>0}).reduce(function(a,x){return a+(+x.m||0)},0);
 var remS=mx-remMx,needMx=mx*target/100-remS;
 var need=remMx>0?(needMx/remMx*100):0;
 V().innerHTML='<div class="card"><h3>🎯 مجموع البكالوريا</h3>'
  +'<div class="v37g"><div class="v37k"><b>'+Math.round(tot)+'</b><small>مجموعك من '+Math.round(mx)+'</small></div>'
  +'<div class="v37k"><b>'+pct.toFixed(1)+'%</b><small>النسبة</small></div></div>'
  +'<div class="bar" style="margin-top:.7rem"><i style="width:'+Math.min(100,pct)+'%"></i></div></div>'
  +'<div class="card"><h3>المواد</h3>'+g.map(function(x,i){
   return '<div class="v37grow"><input value="'+esc(x.n)+'" maxlength="30" onchange="v37GSet('+i+',\'n\',this.value)" placeholder="المادة">'
    +'<input class="sm" type="number" inputmode="decimal" value="'+(+x.s||0)+'" onchange="v37GSet('+i+',\'s\',this.value)" placeholder="درجتك">'
    +'<span class="mut">/</span><input class="sm" type="number" inputmode="decimal" value="'+(+x.m||100)+'" onchange="v37GSet('+i+',\'m\',this.value)">'
    +'<button class="x" onclick="v37GDel('+i+')" aria-label="مسح">✕</button></div>';
  }).join('')
  +'<div class="v37grow" style="margin-top:.8rem"><input id="v37gn" placeholder="مادة جديدة" maxlength="30"><input id="v37gm" class="sm" type="number" value="100" inputmode="decimal"><button class="btn" style="width:auto;min-height:2.7rem" onclick="v37GAdd()">ضيف</button></div></div>'
  +'<div class="card"><h3>عايز توصل لكام؟</h3><div class="v37grow"><input id="v37gt" type="number" inputmode="decimal" value="'+target+'" onchange="v37GTarget(this.value)"><span class="mut">%</span></div>'
  +'<p class="mut" style="margin:.7rem 0 0;font-size:.88rem">'+(remMx>0?('محتاج '+Math.max(0,need).toFixed(0)+'% في اللي فاضل ('+Math.round(remMx)+' درجة) عشان توصل '+target+'%'):'كمّل درجاتك وأنا أحسبلك ناقصك كام')+'</p></div>';
};
function v37GSet(i,k,v){var g=v37Grades();if(!g[i])return;g[i][k]=(k==='n')?String(v||''):(+v||0);v37Set('grades',g);VIEWS.grade()}
function v37GDel(i){var g=v37Grades();g.splice(i,1);v37Set('grades',g);VIEWS.grade()}
function v37GAdd(){var n=val('v37gn');if(!n)return toast('اكتب اسم المادة');var g=v37Grades();g.push({n:n,s:0,m:+val('v37gm')||100});v37Set('grades',g);VIEWS.grade()}
function v37GTarget(v){setSet('gtarget',Math.max(1,Math.min(100,+v||85)));VIEWS.grade()}
/* ---------- 2) علامة القرآن ---------- */
function v37QMark(){return v37Get('qmark',null)}
function v37QSave(n,a){
 var old=v37QMark();
 if(old&&old.n===n&&old.a===a)return;
 v37Set('qmark',{n:n,a:a||1,t:Date.now()});
}
function v37QTrack(){
 if(!QOPEN||!QD)return;
 var now=Date.now();if(V37.qt&&now-V37.qt<2500)return;V37.qt=now;
 var rows=document.querySelectorAll('#view .az small');
 for(var i=0;i<rows.length;i++){
  var r=rows[i].getBoundingClientRect();
  if(r.bottom>90){var m=String(rows[i].textContent||'').match(/^(\d+):(\d+)$/);
   if(m)v37QSave(+m[1],+m[2]);return}
 }
}
window.addEventListener('scroll',function(){try{v37QTrack()}catch(e){}},{passive:true});
function v37QGo(){
 var k=v37QMark();if(!k)return;
 if(typeof QN==='undefined'||!QN)return;
 azTab='q';QSEARCH='';
 openSurah(+k.n||1);
 try{v37QSave(+k.n||1,+k.a||1)}catch(e){}
 setTimeout(function(){
  try{
   var rows=document.querySelectorAll('#view .az small');
   for(var i=0;i<rows.length;i++){
    var m=String(rows[i].textContent||'').match(/^(\d+):(\d+)$/);
    if(m&&+m[2]>=(+k.a||1)){var p=rows[i].closest('.az');if(p){p.scrollIntoView({block:'center'});p.style.transition='background .6s';p.style.background='rgba(18,195,165,.14)';setTimeout(function(){p.style.background=''},2200)}break}
   }
  }catch(e){}
 },260);
}
function v37QCard(){
 if(typeof azTab==='undefined'||azTab!=='q')return;
 if(typeof QOPEN==='undefined'||QOPEN)return;
 if(document.getElementById('v37qmark'))return;
 var k=v37QMark();if(!k)return;
 var v=document.getElementById('view');if(!v)return;
 var c=document.createElement('div');c.className='card';c.id='v37qmark';
 var ago='';try{var d=Math.round((Date.now()-(+k.t||0))/864e5);ago=d<=0?'النهاردة':d===1?'امبارح':'من '+d+' يوم'}catch(e){}
 c.innerHTML='<div class="row"><h3>📖 واصل من هنا</h3><small>'+ago+'</small></div>'
  +'<p class="mut" style="margin:.35rem 0 .7rem">آخر وقفة: سورة '+(QN&&QN[k.n-1]?esc(QN[k.n-1].name):('#'+k.n))+' — آية '+k.a+'</p>'
  +'<button class="btn" style="min-height:2.9rem" onclick="v37QGo()">افتح من نفس المكان</button>';
 v.insertBefore(c,v.firstChild);
}
/* ---------- 7) طباعة الملاحظات ---------- */
function v37PrintNotes(){
 var L=[];try{L=JSON.parse(JSON.stringify(V37.notes||[]))}catch(e){}
 if(!L.length){toast('مفيش ملاحظات تطبعها');return}
 var box=document.getElementById('v37print');
 if(!box){box=document.createElement('div');box.id='v37print';document.body.appendChild(box)}
 var d=new Date();
 var ds='';try{ds=new Intl.DateTimeFormat('ar-EG-u-nu-latn',{weekday:'long',day:'numeric',month:'long',year:'numeric'}).format(d)}catch(e){ds=v37Today()}
 box.innerHTML='<h1>ملاحظاتي — '+(ME&&ME.display_name?esc(ME.display_name):'')+'</h1>'
  +'<div class="meta">'+esc(ds)+' · '+L.length+' ملاحظة</div>'
  +L.map(function(n){return '<div class="n"><div class="d">'+esc(fdt(n.created))+'</div><p>'+esc(n.text)+'</p></div>'}).join('')
  +'<div class="ft">Føx &amp; Ğokɛr</div>';
 try{window.print()}catch(e){toast('المتصفح مش بيدعم الطباعة')}
}
/* ---------- ربط ---------- */
(function(){
 var s0=VIEWS.study;
 VIEWS.study=async function(){var r=await s0.apply(this,arguments);try{v37PlanCard()}catch(e){}return r};
 var h0=VIEWS.home;
 VIEWS.home=async function(){var r=await h0.apply(this,arguments);try{v37FridayCard();v37Check()}catch(e){}return r};
 var a0=VIEWS.azkar;
 if(a0)VIEWS.azkar=function(){var r=a0.apply(this,arguments);try{setTimeout(v37QCard,60)}catch(e){}return r};
 var n0=VIEWS.notes;
 VIEWS.notes=async function(){
  var r=await n0.apply(this,arguments);
  try{
   V37.notes=await api(noteUrl());
   var v=V(),first=v&&v.querySelector('.card');
   if(first&&!document.getElementById('v37pb')){
    var b=document.createElement('div');b.className='card';b.id='v37pb';
    b.innerHTML='<div class="row"><h3>🖨 طباعة / PDF</h3><small>'+((V37.notes||[]).length)+' ملاحظة</small></div>'
     +'<p class="mut" style="margin:.3rem 0 .7rem;font-size:.85rem">يفتح شاشة الطباعة بتاعة المتصفح — اختار «حفظ كـPDF» ويطلع ملف عربي مرتب.</p>'
     +'<button class="btn" style="min-height:2.9rem" onclick="v37PrintNotes()">اطبع أو احفظ PDF</button>';
    first.parentNode.insertBefore(b,first.nextSibling);
   }
  }catch(e){}
  return r};
 var g0=go;
 go=function(t){var r=g0.apply(this,arguments);try{setTimeout(v37Check,80)}catch(e){}return r};
 var o0=openSurah;
 openSurah=function(n){var r=o0.apply(this,arguments);try{v37QSave(n,1)}catch(e){}return r};
 var d0=drawAz;
 drawAz=function(){var r=d0.apply(this,arguments);try{setTimeout(v37QCard,50)}catch(e){}return r};
})();
</script>

<style id="v38css">
/* ===================== v3.8.0: تسهيل الاستخدام ===================== */
body[data-tab]:not([data-tab="home"]) header .tag{display:none}
.v38hi{display:flex;align-items:center;gap:.7rem;padding:.1rem .2rem .3rem}
.v38hi img,.v38hi .av{width:2.6rem;height:2.6rem;border-radius:50%;object-fit:cover;flex:none;display:grid;place-items:center;background:var(--card2);border:1px solid var(--line);font-weight:800;font-size:1.05rem;color:var(--tx)}
.v38hi b{display:block;font-size:1.02rem;line-height:1.3}
.v38hi small{display:block;color:var(--mut);font-size:.76rem;margin-top:.1rem}
.v38min{display:flex;align-items:center;gap:.6rem;margin:.15rem 0 .75rem}
.v38min b{font-size:1.9rem;font-weight:800;font-variant-numeric:tabular-nums;line-height:1}
.v38min i{font-style:normal;color:var(--mut);font-size:.8rem}
.v38grid{display:grid;grid-template-columns:1fr 1fr;gap:.55rem}
.v38b{display:flex;flex-direction:column;align-items:flex-start;gap:.1rem;text-align:start;background:var(--card2);border:1px solid var(--line);border-radius:1rem;padding:.7rem .75rem;color:var(--tx);font:inherit;min-height:4.5rem;transition:transform .3s var(--spring);cursor:pointer}
.v38b:active{transform:scale(.97)}
.v38b span{font-size:1.3rem;line-height:1.15}
.v38b .v38i{display:block;width:1.5rem;height:1.5rem;color:var(--pri);margin-bottom:.2rem}
.v38b .v38i svg{width:100%;height:100%;display:block}
.v38b b{font-size:.92rem;font-weight:700}
.v38b small{font-size:.72rem;color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:100%}
.v38q{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.5rem}
.v38q span{font-size:.72rem;color:var(--mut);background:rgba(128,128,128,.12);border-radius:99px;padding:.2rem .55rem}
.v38sec{margin:1.15rem .2rem .1rem;font-size:.8rem;font-weight:700;color:var(--mut)}
.v38row{display:flex;align-items:center;gap:.7rem;width:100%;text-align:start;background:var(--card);border:1px solid var(--line);border-radius:1rem;padding:.7rem .85rem;margin-top:.5rem;color:var(--tx);font:inherit;min-height:3.4rem;cursor:pointer}
.v38row .mi{font-size:1.25rem;width:1.9rem;text-align:center;flex:none}
.v38row .grow{min-width:0}
.v38row b{display:block;font-size:.95rem}
.v38row small{display:block;color:var(--mut);font-size:.74rem;margin-top:.1rem}
.v38row .ar{color:var(--mut);font-size:1.05rem;flex:none;opacity:.65}
details.v38fold{margin:.75rem 0;background:linear-gradient(160deg,var(--card),var(--bg2));border:1px solid var(--line);border-radius:1.1rem;box-shadow:0 .5rem 1.4rem var(--sh)}
details.v38fold>summary{list-style:none;cursor:pointer;padding:.85rem 1rem;font-weight:700;font-size:.95rem;display:flex;align-items:center;justify-content:space-between;min-height:3.1rem}
details.v38fold>summary::-webkit-details-marker{display:none}
details.v38fold>summary::after{content:"\25BE";color:var(--mut);transition:transform .25s;font-size:.95rem}
details.v38fold[open]>summary::after{transform:rotate(180deg)}
details.v38fold>div{padding:0 .5rem .5rem}
details.v38fold .card{margin:.4rem 0;box-shadow:none}
details.v38fold.dg>summary{color:var(--bad)}
/* أهداف اللمس المريحة */
#view .x{min-width:2.75rem;min-height:2.75rem;display:inline-grid;place-items:center}
#v37bx{min-height:2.6rem;padding:.45rem .9rem}
.dib{min-height:2.5rem;padding:.45rem .85rem}
.cb.fn,.cb.mem{height:2.8rem}
.cpill{min-height:2.75rem;padding:.4rem .85rem}
.mquick button{min-height:2.75rem}
.mchip{min-height:2.75rem}
.trsw{width:2.75rem;height:2.75rem}
.btn{min-height:2.85rem}
</style>
<script id="v38js">
/* ===================== v3.8.0: تسهيل الاستخدام ===================== */
(function(){
var VER='3.8.0';
function titleOf(c){try{var h=c.querySelector&&c.querySelector('h3');return h?(h.textContent||'').trim():''}catch(e){return ''}}
function fold(card,label,danger){
 if(!card||card.getAttribute('data-f38')||!card.parentNode)return;
 var d=document.createElement('details');d.className='v38fold'+(danger?' dg':'');
 var s=document.createElement('summary');s.textContent=label;
 var w=document.createElement('div');
 card.parentNode.insertBefore(d,card);
 var h=card.querySelector('h3');if(h)h.remove();
 w.appendChild(card);d.appendChild(s);d.appendChild(w);
 card.setAttribute('data-f38','1');
}
window.v38Fold=fold;
var IC={
 timer:'<span class="v38i"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="13.5" r="7.5"/><path d="M12 10v3.7l2.4 1.6M9.4 2.8h5.2M12 2.8v2.4"/></svg></span>',
 book:'<span class="v38i"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 4.5h6a2.5 2.5 0 0 1 2 2v13a2 2 0 0 0-2-1.5H4z"/><path d="M20 4.5h-6a2.5 2.5 0 0 0-2 2v13a2 2 0 0 1 2-1.5h6z"/></svg></span>',
 cal:'<span class="v38i"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><rect x="3.5" y="5" width="17" height="15.5" rx="2.4"/><path d="M3.5 9.6h17M8 3v3.4M16 3v3.4"/><path d="M8 13.4h2.2M13.8 13.4H16M8 17h2.2M13.8 17H16"/></svg></span>',
 back:'<span class="v38i"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 12a8 8 0 0 1 13.7-5.7L20 8.6"/><path d="M20 4v4.6h-4.6"/><path d="M20 12a8 8 0 0 1-13.7 5.7L4 15.4"/><path d="M4 20v-4.6h4.6"/></svg></span>'
};
function v38Greet(h){
 if(h<5)return 'لسه سهران؟';
 if(h<12)return 'صباح الخير';
 if(h<17)return 'نهارك سعيد';
 if(h<20)return 'مساء الخير';
 return 'مساء النور';
}
function v38Streak(){try{var s=JSON.parse(ST.tkstreak||'{}'),t=ymd(new Date());
 if(s.d===t&&s.n)return 'خلصت '+(s.n===1?'مهمة واحدة':s.n+' مهام')+' النهاردة — كمّل كده';
 var y=ymd(new Date(Date.now()-864e5));if(s.d===y&&s.n>=3)return 'امبارح خلصت '+s.n+' — النهاردة كمل السلسلة';}catch(e){}return ''}

/* ---------- واصل قرآنك في دوسة واحدة ---------- */
async function qGo(){
 try{
  azTab='q';QSEARCH='';
  if(typeof QD==='undefined'||!QD){try{await loadQuranFiles()}catch(e){}}
  await go('azkar');
  var k=v37QMark();
  if(k)setTimeout(function(){try{v37QGo()}catch(e){}},200);
  else toast('افتح سورة وهحفظلك مكانك تلقائي');
 }catch(e){}
}
window.v38QGo=qGo;
function schedGo(){
 go('sched');
 setTimeout(function(){try{var t=document.querySelector('#view .v37day.today');if(t&&t.scrollIntoView)t.scrollIntoView({block:'center'})}catch(e){}},280);
}
window.v38Sched=schedGo;

/* ---------- الرئيسية: شاشة النهاردة ---------- */
VIEWS.home=async function(){
 var L=[],E=[],MKX=[],TKA=[];
 try{var r0=await Promise.all([api('lessons'),api('expenses?days=60')]);L=r0[0]||[];E=r0[1]||[]}catch(e){}
 try{var r1=await Promise.all([api('mistakes'),api('tasks')]);MKX=r1[0]||[];TKA=r1[1]||[]}catch(e){}
 var now=new Date(),today=ymd(now),soon=ymd(new Date(Date.now()+2*864e5));
 var s=v36Stat(),goal=v36Goal();
 var mkDue=MKX.filter(function(x){return x.due_today}).length;
 var les=[];try{les=v37Day(now.getDay())||[]}catch(e){}
 var dt='';try{dt=new Intl.DateTimeFormat('ar-EG-u-nu-latn',{weekday:'long',day:'numeric',month:'long'}).format(now)}catch(e){dt=today}
 var avUrl=(ME&&ME.avatar_ver)?('/api/avatar?v='+ME.avatar_ver):'';
 var av=avUrl?'<img src="'+avUrl+'" alt="">':'<span class="av">'+esc(((ME&&ME.display_name)||'?').trim().charAt(0))+'</span>';
 var h='<div class="v38hi">'+av+'<div class="grow"><b>'+v38Greet(now.getHours())+'، '+esc((ME&&ME.display_name)||'')+'</b><small>'+esc(dt)+'</small></div></div>';
 var p=Math.min(100,Math.round(s.today/goal*100));
 var qk=v37QMark(),qsub='افتح القرآن';
 if(qk){try{qsub='سورة '+(QN&&QN[qk.n-1]?QN[qk.n-1].name:('#'+qk.n))+' · آية '+qk.a}catch(e){}}
 var lsub='مفيش دروس النهاردة';
if(les.length){
 var first=les[0][1]&&les[0][1]!=='درس'?les[0][1]+' ':'';
 lsub=first+les[0][0]+(les.length>1?' · '+les[1][0]:'');
}
 h+='<div class="card v38now"><div class="row"><h3>النهاردة</h3><small>'+(s.streak?('🔥 '+s.streak+' يوم'):'')+'</small></div>'
  +'<div class="v38min"><b>'+s.today+'</b><i>من '+goal+' دقيقة</i></div>'
  +'<div class="bar" style="margin:0 0 .85rem"><i style="width:'+p+'%"></i></div>'
  +'<div class="v38grid">'
  +'<button class="v38b" onclick="v36Start()">'+IC.timer+'<b>'+(s.today>0?'كمّل مذاكرة':'ابدأ مذاكرة')+'</b><small>هدف '+goal+' دقيقة</small></button>'
  +'<button class="v38b" onclick="v38QGo()">'+IC.book+'<b>واصل قرآنك</b><small>'+esc(qsub)+'</small></button>'
  +'<button class="v38b" onclick="v38Sched()">'+IC.cal+'<b>دروس النهاردة</b><small>'+esc(lsub)+'</small></button>'
  +'<button class="v38b" onclick="VIEWS.mistakes()">'+IC.back+'<b>دفتر أخطائي</b><small>'+(mkDue?mkDue+' مستحق النهاردة':'راجع غلطاتك')+'</small></button>'
  +'</div></div>';
 /* مهام النهاردة */
 var TK=TKA.filter(function(x){return (x.at||today)===today});
 var td=TK.filter(function(x){return x.done}).length,tpc=TK.length?Math.round(td/TK.length*100):0;
 h+='<div class="card tk"><div class="row"><h3>✅ مهام النهاردة</h3><small>'+(TK.length?td+' من '+TK.length:'')+'</small></div>'
  +'<div class="tkbar"><i style="width:'+tpc+'%"></i></div>'
  +'<div class="tklist">'+(TK.length?TK.map(function(x){
     return '<div class="tki '+(x.done?'ok':'')+'" data-tk="'+x.id+'"><button class="tkb" onclick="tDone('+x.id+','+(x.done?0:1)+')">'+(x.done?'✓':'')+'</button><span class="grow">'+esc(x.title)+'</span><button class="x" onclick="tDel('+x.id+')">✕</button></div>';
    }).join(''):'<div class="empty">لسه مفيش مهام. زوّد أول حاجة.</div>')+'</div>'
  +'<div class="tkadd"><input id="tkt" placeholder="اكتب مهمة للنهاردة…" maxlength="200" onkeydown="if(event.key===&#39;Enter&#39;)tAdd()"><button class="btn" onclick="tAdd()">زوّد</button></div>'
  +'<div class="tkstreak">'+(v38Streak())+'</div></div>';
 /* قدّامك */
 var over=L.filter(function(x){return !x.done&&x.due&&x.due<today});
 var near=L.filter(function(x){return !x.done&&x.due&&x.due>=today&&x.due<=soon});
 var next=over.concat(near).slice(0,3);
 if(next.length){
  h+='<div class="card"><div class="row"><h3>🔔 عليك دروس قريبة</h3><small>'+next.length+'</small></div>'
   +next.map(function(x){var late=x.due<today;
    return '<div class="item hm-due '+(late?'late':'')+'" onclick="go(&#39;study&#39;)"><div class="grow"><b>'+esc(x.title)+'</b><small>'+esc(x.subject)+'</small></div><span class="hm-chip '+(late?'bad':'')+'">'+(late?'متأخر':x.due===today?'النهاردة':fd(x.due))+'</span></div>'}).join('')
   +'</div>';
 }
 /* مصروفك */
 var ws=new Date(now);ws.setDate(now.getDate()-((now.getDay()+1)%7));var wsS=ymd(ws);
 var week=E.filter(function(e){return e.at>=wsS}).reduce(function(a,e){return a+(+e.amount||0)},0);
 var day=E.filter(function(e){return e.at===today}).reduce(function(a,e){return a+(+e.amount||0)},0);
 h+='<div class="card"><div class="row"><div class="grow"><b style="display:block;font-size:.98rem">💸 مصروفك</b><small style="display:block;margin-top:.15rem">النهاردة '+Math.round(day)+' ج · الأسبوع '+Math.round(week)+' ج</small></div>'
  +'<button class="btn" style="width:auto;padding:.5rem .95rem" onclick="go(&#39;money&#39;)">سجّل مصروف</button></div></div>';
 /* المستوى والكويست في كارت واحد */
 var tasksDone=TKA.filter(function(x){return x.done}).length;
 var dn=L.filter(function(x){return x.done}).length;
 var mastered=MKX.filter(function(x){return +x.box>=2}).length;
 var xp=tasksDone*10+dn*25+mastered*15;
 var lvl=Math.floor(Math.sqrt(xp/60))+1;
 var base=60*Math.pow(lvl-1,2),nxt=60*Math.pow(lvl,2);
 var prog=Math.max(0,Math.min(100,Math.round((xp-base)/Math.max(1,nxt-base)*100)));
 var TIER=['مبتدئ','متعلّم','محارب','بطل','أسطورة'];
 var ti=lvl<=2?0:lvl<=4?1:lvl<=6?2:lvl<=8?3:4;
 var qTasks=TKA.filter(function(x){return x.done&&(x.at||'')>=wsS}).length;
 h+='<div class="card"><div class="row"><b style="font-size:.95rem">'+TIER[ti]+' · مستوى '+lvl+'</b><small>'+xp+' XP · باقي '+(nxt-xp)+'</small></div>'
  +'<div class="hm-xp"><i style="width:'+prog+'%"></i></div>'
  +'<div class="v38q"><span>مهام '+Math.min(qTasks,10)+'/10</span><span>اتقنت '+Math.min(mastered,10)+'/10</span><span>دروس '+Math.min(dn,5)+'/5</span></div></div>';
 V().innerHTML=h;
 try{v37FridayCard()}catch(e){}
 try{v37Check()}catch(e){}
};

/* ---------- المذاكرة: المؤقت فوق، ومفيش عناوين مكررة ---------- */
function studyFix(){
 var v=V();if(!v)return;
 var kids=[].slice.call(v.children);
 kids.forEach(function(c){
  try{
   var t=titleOf(c);
   if(t==='خطة النهاردة'&&c.id!=='v37plan'){
    if(/مفيش حاجة مستحقة/.test(c.textContent||'')){c.remove();return}
    var h=c.querySelector('h3');if(h)h.textContent='المطلوب منك';c.setAttribute('data-k38','2');
   }
   if(t.indexOf('تقدمك الكلي')>=0)c.remove();
  }catch(e){}
 });
 function rank(c){
  try{
   if(!c.isConnected)return 99;
   if(c.classList.contains('alert'))return 0;
   if(c.querySelector('#pt'))return 1;
   if(c.id==='v36log')return 2;
   if(c.id==='v37plan')return 3;
   if(c.getAttribute('data-k38')==='2')return 4;
   var t=titleOf(c);
   if(t.indexOf('مراجعة مستحقة')===0)return 5;
   if(c.querySelector('.item[data-k^="lessons"]'))return 6;
   if(c.id==='treeCard')return 7;
   if(t.indexOf('الامتحانات')===0)return 8;
   if(c.querySelector('#lt'))return 10;
   if(c.classList.contains('empty'))return 11;
  }catch(e){}
  return 9;
 }
 var arr=[].slice.call(v.children).filter(function(c){return c.isConnected});
 arr.sort(function(a,b){return rank(a)-rank(b)});
 arr.forEach(function(c){try{v.appendChild(c)}catch(e){}});
}
var s38=VIEWS.study;
VIEWS.study=async function(){var r=await s38.apply(this,arguments);try{studyFix()}catch(e){}return r};

/* ---------- المزيد: مقسّم مش كومة ---------- */
VIEWS.more=function(){
 var av=(ME&&ME.avatar_ver>0)?'<img alt="" src="/api/avatar?v='+ME.avatar_ver+'">':'<span class="avl">'+esc(((ME&&ME.display_name)||'?').trim().charAt(0))+'</span>';
 var daily=[['azkar','📖','قرآن وأذكار','واصل من هنا والسبحة'],['mistakes','🧠','دفتر أخطائي','اللي بتغلط فيه بيرجعلك'],['quiz','🏆','كويز','اختبر نفسك'],['notes','📝','ملاحظاتي','اكتب بسرعة']];
 var more=[['sched','🗓','جدول الدروس','دروسك وتنبيه قبلها'],['week','📊','ملخص الأسبوع','مذاكرتك ومصاريفك'],['search','🔎','دوّر في كل حاجة','دروس وملاحظات وأخطاء'],['grade','🎯','مجموع البكالوريا','درجاتك ونسبتك'],['places','📍','أماكني','الأماكن المحفوظة']];
 var tools=[['calc','🧮','الحاسبة','علمية بكل الدوال'],['translate','🌐','المترجم','18 لغة']];
 function row(i){return '<button class="v38row" onclick="go(&#39;'+i[0]+'&#39;)"><span class="mi">'+i[1]+'</span><span class="grow"><b>'+i[2]+'</b><small>'+i[3]+'</small></span><span class="ar">‹</span></button>'}
 var h='<button class="card mprof" onclick="go(&#39;settings&#39;)"><span class="mpav">'+av+'</span><span class="grow"><b>'+esc((ME&&ME.display_name)||'')+'</b><small dir="ltr">@'+esc((ME&&ME.username)||'')+'</small></span><span class="mch">‹</span></button>';
 h+='<div class="v38sec">بتستخدمهم كل يوم</div><div class="moreg">'+daily.map(function(i){return '<button class="card mtile" onclick="go(&#39;'+i[0]+'&#39;)"><span class="mi">'+i[1]+'</span><b>'+i[2]+'</b><small>'+i[3]+'</small></button>'}).join('')+'</div>';
 h+='<div class="v38sec">مرة على مرة</div>'+more.map(row).join('');
 h+='<div class="v38sec">أدوات</div>'+tools.map(row).join('');
 V().innerHTML=h;
 try{
  api('mistakes').then(function(M){
   var n=(M||[]).filter(function(x){return x.due_today}).length;
   var el=document.querySelector('#view .moreg .mtile:nth-child(2) small');
   if(el&&n)el.textContent=n+' مستحق النهاردة';
  },function(){});
 }catch(e){}
};

/* ---------- الكويز: الفورم المخفي ---------- */
function quizFix(){
 var v=V();if(!v)return;
 [].slice.call(v.querySelectorAll('.card')).forEach(function(c){
  var t=titleOf(c);
  if(t.indexOf('ضيف سؤال')>=0)fold(c,'➕ ضيف سؤال بنفسك');
  else if(t.indexOf('لوحة الصدارة')>=0)fold(c,'🏅 لوحة الصدارة');
 });
}
var q38=VIEWS.quiz;
VIEWS.quiz=async function(){var r=await q38.apply(this,arguments);try{quizFix()}catch(e){}return r};

/* ---------- الإعدادات: مقسّمة على مجموعات ---------- */
function settingsFix(){
 var v=V();if(!v)return;
 var kids=[].slice.call(v.children);
 var adv=[],danger=[],logout=null;
 var ADV=['تغيير الباسورد','المؤثرات','تخصيص الشكل','البيانات','نسخة احتياطية','كود رفع','التطبيق'];
 kids.forEach(function(c){
  try{
   if(!c.classList||!c.classList.contains('card'))return;
   if(c.querySelector('[onclick="logout()"]')){logout=c;return}
   var t=titleOf(c);
   if(t.indexOf('منطقة الخطر')>=0||c.classList.contains('danger')){danger.push(c);return}
   if(c.id==='pfcard')return;
   for(var i=0;i<ADV.length;i++){if(t.indexOf(ADV[i])>=0){adv.push(c);return}}
  }catch(e){}
 });
 var d=document.createElement('details');d.className='v38fold';
 var sm=document.createElement('summary');sm.textContent='⚙️ إعدادات أكتر (المظهر المتقدم، النسخ الاحتياطي، التثبيت)';
 var w=document.createElement('div');
 adv.forEach(function(c){var h=c.querySelector('h3');if(h)h.remove();w.appendChild(c)});
 d.appendChild(sm);d.appendChild(w);
 if(adv.length)v.appendChild(d);
 if(logout)v.appendChild(logout);
 if(danger.length){
  var d2=document.createElement('details');d2.className='v38fold dg';
  var s2=document.createElement('summary');s2.textContent='⚠️ منطقة الخطر';
  var w2=document.createElement('div');
  danger.forEach(function(c){var h=c.querySelector('h3');if(h)h.remove();w2.appendChild(c)});
  d2.appendChild(s2);d2.appendChild(w2);v.appendChild(d2);
 }
 var vn=document.getElementById('vnow');if(vn)vn.textContent='v'+VER;
}
var st38=VIEWS.settings;
VIEWS.settings=function(){var r=st38.apply(this,arguments);try{settingsFix()}catch(e){}return r};

/* ---------- سهم رجوع + اسم الشاشة لكل صفحة جوه المزيد ---------- */
var V38T={sched:'جدول الدروس',week:'ملخص الأسبوع',search:'بحث',grade:'مجموع البكالوريا'};
var V38SUB=['places','azkar','quiz','mistakes','notes','calc','translate','settings','sched','week','search','grade'];
var g38=go;
go=function(t){
 var r=g38.apply(this,arguments);
 try{
  document.body.setAttribute('data-tab',t);
  var tt=document.getElementById('ctt'),bk=document.getElementById('ctbk');
  if(tt&&V38T[t])tt.textContent=V38T[t];
  if(bk)bk.hidden=!(V38SUB.indexOf(t)>=0&&t!=='more');
 }catch(e){}
 return r};
try{document.body.setAttribute('data-tab',window.tab||'home')}catch(e){}

/* ---------- نظرة سريعة: نسخة الشريط ---------- */
try{
 var chip=document.getElementById('vchip');if(chip)chip.textContent='v'+VER;
 var vn0=document.getElementById('vnow');if(vn0)vn0.textContent='v'+VER;
}catch(e){}
})();
</script>
</body></html>
'''


def cleanup_music():
    try:
        con = db()
        try:
            keep = {r[0] for r in con.execute("SELECT fname FROM music")}
        finally:
            con.close()
        now = time.time()
        for d in {MUSIC_DIR, LEGACY_MUSIC_DIR}:
            if not os.path.isdir(d):
                continue
            for f in os.listdir(d):
                fp = os.path.join(d, f)
                if not os.path.isfile(fp):
                    continue
                if (f.endswith(".part") or f.endswith(".tmp")) and now - os.path.getmtime(fp) > 3600:
                    os.remove(fp)
                elif f.endswith(".cover") and f[:-6] not in keep:
                    os.remove(fp)
    except Exception:
        pass


def main():
    port = int(os.environ.get("PORT", sys.argv[1] if len(sys.argv) > 1 else 8080))
    host = os.environ.get("HOST") or ("0.0.0.0" if os.environ.get("PORT") else "127.0.0.1")
    init_db()

    def _bg():
        # كل الشغل التقيل بعد ما السيرفر يفتح (مهم لأن الخدمة بتنام وبتصحى كتير)
        try:
            _assets()
            deferred_integrity_check()
            backup_db()
            cleanup_music()
        except Exception:
            pass
        while True:
            time.sleep(6 * 3600)
            backup_db()
    threading.Thread(target=_bg, daemon=True).start()
    srv = QuietServer((host, port), Handler)
    print(f"\n✅ التطبيق شغال (v{APP_VERSION})!  افتح المتصفح على:  http://127.0.0.1:{port}")
    print(f"💾 قاعدة البيانات: {DB}")
    print("للإيقاف: Ctrl + C\n")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nباي 👋")


if __name__ == "__main__":
    main()
