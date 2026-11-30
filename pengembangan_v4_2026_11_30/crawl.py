"""CPU collector. One wave <=120 page attempts, <=5 attempts/host across restarts."""
import argparse,fcntl,gzip,hashlib,ipaddress,json,re,socket,sqlite3,time,unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
from queue import Queue
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urljoin,urlsplit,urlunsplit,parse_qsl,urlencode
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.robotparser import RobotFileParser
import pandas as pd
from lxml import html
UA='ResearchContentAudit/1.0'
MAX=650000
def norm(v):return ' '.join(unicodedata.normalize('NFKC',str(v)).casefold().split())
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(u):
 try:
  p=urlsplit(u);h=p.hostname or ''
  if p.scheme not in ['http','https'] or p.username or p.password or p.port not in [None,80,443] or not re.fullmatch(r'[\w.-]+\.[a-z]{2,}',h):return ''
  return urlunsplit(('https',h,p.path or '/',urlencode([(k,v) for k,v in parse_qsl(p.query) if not k.startswith('utm_')]),''))
 except ValueError:return ''
class StopRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args):return None
def fetch(u):
 with build_opener(StopRedirect()).open(Request(u,headers={'User-Agent':UA,'Accept-Encoding':'identity'}),timeout=9) as r:
  body=r.read(MAX+1)
  if len(body)>MAX:raise ValueError('response_too_large')
  return body,r.headers.get_content_type(),r.headers.get_content_charset()
def parse(raw,charset):
 try:t=html.fromstring(raw,parser=html.HTMLParser(encoding=charset or 'utf-8'))
 except LookupError:t=html.fromstring(raw)
 def clean(s):return ' '.join(s.split())
 def meta(name):return clean(' '.join(t.xpath('//meta[@name=$n or @property=$n]/@content',n=name)))
 def node_text(n):return clean(' '.join(n.itertext()))
 title=meta('citation_title') or meta('og:title') or clean(' '.join(t.xpath('//title/text()')))
 for el in t.xpath('//script|//style|//nav|//aside|//footer|//header|//noscript|//form|//*[@hidden]'):el.drop_tree()
 abstract=t.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," abstract ")]')
 nodes=abstract or t.xpath('//article') or t.xpath('//main') or t.xpath('//body')
 body=max((node_text(n) for n in nodes),key=len,default='')[:30000]
 if re.search(r'404 not found|access denied|checking your browser|just a moment|server error|account suspended',title,re.I):raise ValueError('error_page')
 if len(body.split())<15 or not title:raise ValueError('insufficient_text')
 links=[(s.get('href',''),node_text(s)) for s in nodes[0].xpath('.//a[@href]')][:500]
 return title,body,links
def collect(manifest,baseline,folder,limit=120):
 folder=Path(folder);folder.mkdir(parents=True,exist_ok=True);db=sqlite3.connect(folder/'checkpoint.sqlite')
 db.execute('create table if not exists queue(url text primary key,host text,context text,depth integer,status text default "pending",utc text,version text,title text,body text,texthash text,raw blob)')
 old={canon(u) for u in pd.read_csv(baseline,usecols=['url_akhir']).url_akhir}
 def add(u,c,depth):
  u=canon(u)
  if u and u not in old:db.execute('insert or ignore into queue(url,host,context,depth) values(?,?,?,?)',(u,urlsplit(u).hostname,c,depth))
 for r in pd.read_csv(manifest,keep_default_na=False).itertuples():add(r.url,r.konteks,0)
 db.commit()
 # Round robin hosts, count failed requests towards the cap.
 spent=dict(db.execute('select host,count(*) from queue where status!="pending" group by host'))
 pending=defaultdict(list)
 for u,h,c,l in db.execute("select url,host,context,depth from queue where status='pending' order by depth,rowid"):
  if len(pending[h])+spent.get(h,0)<5:pending[h].append((u,h,c,l))
 jobs=[r for k in range(5) for h in pending for r in pending[h][k:k+1]][:min(120,limit)]
 byhost=defaultdict(list)
 for r in jobs:byhost[r[1]].append(r)
 events=Queue()
 def worker(rows):
  host=rows[0][1];origin='https://'+host;policy=None;delay=1.5;err=''
  try:
   ips=socket.getaddrinfo(host,None,type=socket.SOCK_STREAM)
   if not ips or any(not ipaddress.ip_address(i[4][0]).is_global for i in ips):raise ValueError('nonpublic_address')
   try:
    robot,_,_=fetch(origin+'/robots.txt');policy=RobotFileParser();policy.parse(robot.decode('utf8','replace').splitlines());delay=max(delay,policy.crawl_delay(UA) or 0);rate=policy.request_rate(UA)
    if rate:delay=max(delay,rate.seconds/rate.requests)
   except HTTPError as exc:
    if exc.code!=404:raise
   if delay>60:raise ValueError('defer_long_delay')
  except Exception as e:err='robots_'+str(getattr(e,'code',None) or type(e).__name__)
  for u,h,c,l in rows:
   stamp=datetime.now(timezone.utc).isoformat();v=title=body=tx='';buf=None;children=[]
   try:
    if err:raise ValueError(err)
    if policy and not policy.can_fetch(UA,u):raise ValueError('robots_denied')
    time.sleep(delay);raw,ct,charset=fetch(u)
    if ct not in ['text/html','application/xhtml+xml']:raise ValueError('not_html')
    title,body,links=parse(raw,charset);v=sha(raw);tx=sha(norm(title+' '+body).encode());buf=gzip.compress(raw);status='ok'
    if c!='jurnal' and l==0:
     for ref,anchor in links:
      child=canon(urljoin(u,ref))
      if child and urlsplit(child).hostname==h and re.search(r'judi|perjudian|cashback|undian|judol',anchor,re.I) and re.search(r'(edukasi|bahaya|waspada|cegah|tangkap|bongkar|dampak|kecanduan|penanganan|literasi|penipuan|berantas|cashback|undian)',anchor,re.I) and not re.search(r'(?i)slot gacor|link alternatif|maxwin|situs togel',anchor):children.append(child)
   except Exception as e:status=str(getattr(e,'code',None) or e)[:150]
   events.put(((status,stamp,v,title,body,tx,buf,u),children,c))
 # Reserve the wave durably. Interrupted attempts consume their slot rather than
 # repeating a request whose response may already have reached the server.
 with db:
  db.executemany("update queue set status='reserved_interrupted' where url=?",[(r[0],) for r in jobs])
 with ThreadPoolExecutor(max_workers=40) as pool:
  futures=[pool.submit(worker,rs) for rs in byhost.values()]
  for _ in jobs:
   row,children,c=events.get()
   with db:
    db.execute('update queue set status=?,utc=?,version=?,title=?,body=?,texthash=?,raw=? where url=?',row)
    for child in children:add(child,c,1)
  for future in futures:future.result()
 db.close();return len(jobs)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('manifest');p.add_argument('baseline');p.add_argument('folder');p.add_argument('--waves',type=int,default=1);a=p.parse_args()
 Path(a.folder).mkdir(parents=True,exist_ok=True)
 lock=(Path(a.folder)/"wave.lock").open("a");fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 for i in range(a.waves):
  n=collect(a.manifest,a.baseline,a.folder);print('wave',i+1,n,flush=True)
  if not n:break
