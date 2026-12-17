CREATE TABLE IF NOT EXISTS inputs(file text primary key, sha text not null, content bytea not null);
CREATE TABLE IF NOT EXISTS forecasts(cut integer, version text, created timestamptz default now(), payload jsonb not null, primary key(cut,version));
CREATE TABLE IF NOT EXISTS jobs(name text primary key, attempted timestamptz default now(), succeeded timestamptz, state text);
CREATE TABLE IF NOT EXISTS feeds(source text, ref text, captured timestamptz default now(), payload jsonb not null, primary key(source,ref));
CREATE TABLE IF NOT EXISTS odds(book text, observed timestamptz, cut integer, board jsonb not null, primary key(book,observed));
