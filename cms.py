# cms.py — Last Word Hoops editorial content store.
# Articles are Markdown files with a YAML-ish frontmatter block under
# content/articles/<slug>.md, ingested into Postgres by the worker (startup
# + every 30 minutes). Files are the source of truth (git review workflow);
# the DB is the serving index. Drafts are never served to the public API.
import os,re,hashlib
from datetime import datetime,timezone
from db import connect

ROOT=os.path.dirname(os.path.abspath(__file__))
ART_DIR=os.path.join(ROOT,'content','articles')
FM=re.compile(r'\A---\n(.*?)\n---\n',re.S)

def parse(path):
    raw=open(path,encoding='utf-8').read()
    m=FM.match(raw)
    if not m:return None
    meta={};body=raw[m.end():]
    for line in m.group(1).split('\n'):
        if ':' not in line:continue
        k,v=line.split(':',1);k=k.strip();v=v.strip()
        if v.startswith('[') and v.endswith(']'):
            meta[k]=[x.strip().strip('"\'') for x in v[1:-1].split(',') if x.strip()]
        else:meta[k]=v.strip('"\'')
    return meta,body

def ingest():
    if not os.path.isdir(ART_DIR):return 0
    changed=0;seen=set()
    now=datetime.now(timezone.utc)
    with connect() as db:
        db.execute("""create table if not exists articles(
            slug text primary key,title text not null,dek text default '',
            body text not null,state text not null default 'draft',
            type text not null default 'article',
            category text default '',tags text[] default '{}',
            author text default 'Last Word Hoops Analytics Desk',
            featured_image text default '',meta_description text default '',
            publish_at timestamptz,published_at timestamptz,
            updated_at timestamptz default now(),sha text)""")
        db.execute("""create table if not exists article_revisions(
            slug text,rev int,body text,sha text,
            saved_at timestamptz default now(),primary key(slug,rev))""")
        for fn in sorted(os.listdir(ART_DIR)):
            if not fn.endswith('.md'):continue
            slug=fn[:-3];seen.add(slug)
            got=parse(os.path.join(ART_DIR,fn))
            if not got:continue
            meta,body=got
            sha=hashlib.sha256(body.encode()).hexdigest()
            row=db.execute('select sha,body,published_at from articles where slug=%s',(slug,)).fetchone()
            if row and row[0]==sha:continue
            changed+=1
            if row:
                rev=db.execute('select coalesce(max(rev),0)+1 from article_revisions where slug=%s',(slug,)).fetchone()[0]
                db.execute('insert into article_revisions(slug,rev,body,sha) values(%s,%s,%s,%s)',(slug,rev,row[1],row[0]))
            state=meta.get('state','draft')
            pub=None
            if meta.get('publish_at'):
                try:pub=datetime.fromisoformat(meta['publish_at'].replace('Z','+00:00'))
                except ValueError:pass
            published_at=row[2] if row and row[2] else (now if state=='published' else None)
            if state=='scheduled' and pub and pub<=now:
                state='published';published_at=published_at or pub
            tags=meta.get('tags',[])
            db.execute("""insert into articles(slug,title,dek,body,state,type,category,tags,author,
                featured_image,meta_description,publish_at,published_at,updated_at,sha)
                values(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,now(),%s)
                on conflict(slug) do update set title=excluded.title,dek=excluded.dek,
                body=excluded.body,state=excluded.state,type=excluded.type,category=excluded.category,
                tags=excluded.tags,author=excluded.author,featured_image=excluded.featured_image,
                meta_description=excluded.meta_description,publish_at=excluded.publish_at,
                published_at=excluded.published_at,updated_at=now(),sha=excluded.sha""",
                (slug,meta.get('title',slug),meta.get('dek',''),body,state,
                 meta.get('type','article'),
                 meta.get('category',''),tags,
                 meta.get('author','Last Word Hoops Analytics Desk'),
                 meta.get('featured_image',''),meta.get('meta_description',''),
                 pub,published_at,sha))
        for (gone,) in db.execute('select slug from articles').fetchall():
            if gone not in seen:db.execute('delete from articles where slug=%s',(gone,))
    return changed
