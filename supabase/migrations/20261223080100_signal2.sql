create schema signal2;
revoke all on schema signal2 from public, anon, authenticated;
create table signal2.settings (singleton boolean primary key check(singleton), token_hash bytea not null);
create table signal2.runs (
 id bigint generated always as identity primary key,
 source text not null check(source in ('gdelt','fed')), cursor_id text not null,
 received timestamptz default now(), error text, added integer default 0,
 unique(source,cursor_id)
);
create table signal2.documents (
 id text primary key, source text not null, url text not null,
 published timestamptz, first_run bigint references signal2.runs
);
create table signal2.events (
 id text primary key, document_id text references signal2.documents,
 run_id bigint references signal2.runs, category text not null,
 headline text not null, location text, occurred_on date,
 actors jsonb, indexed_at timestamptz, latitude numeric, longitude numeric,
 raw_code text, status text not null
);
create index events_recent on signal2.events(run_id desc,id);
create index documents_source on signal2.documents(source,first_run);
alter table signal2.settings enable row level security;
alter table signal2.runs enable row level security;
alter table signal2.documents enable row level security;
alter table signal2.events enable row level security;

create function public.s2_batch(credential text, feed text, checkpoint text, records jsonb, failure text)
returns int language plpgsql security definer set search_path='' as $$
declare rid bigint; item jsonb; n int; total int:=0;
begin
 if not exists(select from signal2.settings where token_hash=sha256(convert_to(credential,'UTF8'))) then
 raise insufficient_privilege; end if;
 if jsonb_array_length(records)>60 or (failure is not null and records <> '[]') then raise exception 'invalid batch'; end if;
 insert into signal2.runs(source,cursor_id,error) values(feed,checkpoint,failure)
 on conflict do nothing returning id into rid;
 if rid is null then return 0; end if;
 for item in select value from jsonb_array_elements(records) loop
 insert into signal2.documents values(item->>'doc',feed,item->>'url',(item->>'published')::timestamptz,rid)
 on conflict do nothing;
 insert into signal2.events values(item->>'id',item->>'doc',rid,item->>'category',item->>'headline',
 item->>'location',(item->>'date')::date,item->'actors',(item->>'indexed')::timestamptz,
 (item->>'lat')::numeric,(item->>'lon')::numeric,item->>'code',
 case feed when 'fed' then 'Official release' else 'Unverified coding' end)
 on conflict do nothing;
 get diagnostics n=row_count;
 total:=total+n;
 end loop;
 update signal2.runs set added=total where id=rid;
 return total;
end $$;
create function public.s2_overview() returns jsonb language sql stable security definer set search_path='' as $$
select jsonb_build_object(
 'runs',(select jsonb_agg(r) from (select distinct on(source) source,received,added,error,
 (select max(b.received) from signal2.runs b where b.source=a.source and b.error is null) last_success
 from signal2.runs a order by source,id desc) r),
 'items',(select jsonb_agg(t) from (select e.*,d.source,d.url,d.published,r.received
 from signal2.events e join signal2.documents d on d.id=e.document_id join signal2.runs r on r.id=e.run_id
 order by e.run_id desc,e.id limit 240) t))
$$;
revoke all on function public.s2_batch(text,text,text,jsonb,text),public.s2_overview() from public,authenticated;
grant execute on function public.s2_batch(text,text,text,jsonb,text),public.s2_overview() to anon;
