"""Collect public informational pages only from a documented candidate manifest.
No login, bypass, JS, cross-host redirects, automatic labels or automatic corpus merge.
"""
import argparse, hashlib, re, time, unicodedata, json
from pathlib import Path
from collections import deque, Counter
from datetime import datetime, timezone
from urllib.parse import urlsplit, urljoin, urlunsplit
from urllib.robotparser import RobotFileParser
import requests, pandas as pd
from bs4 import BeautifulSoup
UA='ResearchContentAudit/1.0'; MAX=650000

def canonical(u):
    p=urlsplit(str(u));
    if p.scheme not in ('http','https') or not p.hostname or p.username or p.password:return ''
    if p.port not in (None,80,443):return ''
    return urlunsplit((p.scheme,p.netloc.lower(),p.path or '/',p.query,''))

def parse(raw):
    soup=BeautifulSoup(raw,'html.parser'); title=soup.title.get_text(' ',strip=True) if soup.title else ''
    h=soup.find('h1');h1=h.get_text(' ',strip=True) if h else ''
    m=soup.find('meta',attrs={'name':'description'});desc=(m.get('content','') if m else '')
    for node in soup.select('script,style,nav,footer,header,aside,noscript,form'):node.decompose()
    article=soup.select_one('article') or soup.select_one('main') or soup.body
    body=article.get_text(' ',strip=True)[:30000] if article else ''
    links=[(a.get('href',''),a.get_text(' ',strip=True)) for a in (article.select('a[href]') if article else [])]
    return title,h1,desc,body,links

def collect(manifest,out,max_pages=80,depth=1,per_host=5):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    seeds=pd.read_csv(manifest,keep_default_na=False);assert 'url' in seeds
    allowed={urlsplit(canonical(u)).hostname for u in seeds.url if canonical(u)}
    q=deque((canonical(u),0,'') for u in seeds.url if canonical(u));seen=set();final_seen=set();counts=Counter();log=[];rows=[];policies={};last={}
    sess=requests.Session();sess.headers['User-Agent']=UA
    def wait(host,delay=1.5):
        time.sleep(max(0,delay-(time.monotonic()-last.get(host,0))));last[host]=time.monotonic()
    def get(u):
        host=urlsplit(u).hostname;wait(host)
        with sess.get(u,timeout=(8,18),allow_redirects=False,stream=True) as r:
            if 300<=r.status_code<400:raise ValueError('redirect_not_followed')
            if r.status_code!=200:raise ValueError('http_'+str(r.status_code))
            data=bytearray()
            for chunk in r.iter_content(16384):
                data.extend(chunk)
                if len(data)>MAX:raise ValueError('response_too_large')
            return bytes(data),r.headers.get('Content-Type','')
    def permitted(u):
        p=urlsplit(u);origin=f'{p.scheme}://{p.netloc}'
        if origin not in policies:
            robot=RobotFileParser();robot.set_url(origin+'/robots.txt')
            try:
                raw,_=get(origin+'/robots.txt');robot.parse(raw.decode('utf-8',errors='replace').splitlines());policies[origin]=robot
            except ValueError as exc:
                policies[origin]=True if str(exc)=='http_404' else False
            except requests.RequestException:policies[origin]=False
        rule=policies[origin];return rule if isinstance(rule,bool) else rule.can_fetch(UA,u)
    while q and len(log)<max_pages:
        u,level,source=q.popleft();host=urlsplit(u).hostname
        if u in seen or host not in allowed or counts[host]>=per_host:continue
        seen.add(u);counts[host]+=1; stamp=datetime.now(timezone.utc).isoformat();status='ok'
        try:
            if not permitted(u):raise ValueError('robots_or_policy_denied')
            raw,ctype=get(u)
            if 'html' not in ctype.lower():raise ValueError('not_html')
            title,h1,desc,body,links=parse(raw);text=unicodedata.normalize('NFKC',' '.join(dict.fromkeys([title,h1,desc,body]))).casefold();text=' '.join(text.split())
            if not title or len(re.findall(r'\w+',body))<15:raise ValueError('insufficient_text')
            if u in final_seen:raise ValueError('duplicate_url')
            final_seen.add(u);rows.append(dict(id=hashlib.sha256(u.encode()).hexdigest()[:20],versi=hashlib.sha256(raw).hexdigest(),url_akhir=u,host=host,diperiksa=stamp,judul=title,deskripsi=desc,teks_deteksi=text,hash_teks=hashlib.sha256(text.encode()).hexdigest(),depth=level,asal_url=source,label_final='',status_acuan='perlu_validasi'))
            if level<depth:
                for href,anchor in links:
                    if re.search(r'judi|perjudian|gambling|judol',anchor,re.I):
                        v=canonical(urljoin(u,href))
                        if v and urlsplit(v).hostname==host and v not in seen:q.append((v,level+1,u))
        except (ValueError,requests.RequestException) as exc:status=str(exc)[:160]
        log.append(dict(url=u,host=host,depth=level,waktu=stamp,status=status));print(status,host,flush=True)
    pd.DataFrame(rows,columns=['id','versi','url_akhir','host','diperiksa','judul','deskripsi','teks_deteksi','hash_teks','depth','asal_url','label_final','status_acuan']).to_csv(out/'kandidat_snapshot_PRIVATE.csv',index=False)
    pd.DataFrame(log,columns=['url','host','depth','waktu','status']).to_csv(out/'log_PRIVATE.csv',index=False)
    summary={'attempts':len(log),'valid_snapshots':len(rows),'status':dict(Counter(r['status'] for r in log)),'warning':'Not automatically added to existing corpus. Verify label and canonical ID/version; keep private.'};(out/'ringkasan.json').write_text(json.dumps(summary,indent=2));return summary
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--manifest',required=True);p.add_argument('--out',default='crawl_terarah');p.add_argument('--max-pages',type=int,default=80);a=p.parse_args();print(collect(a.manifest,a.out,a.max_pages))
