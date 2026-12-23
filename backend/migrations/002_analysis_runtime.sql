-- Run after backend.intelmap.migrate, as the migration role.
begin;
do $$
declare t text;
begin
 for t in select tablename from pg_tables where schemaname='signal2_analysis' and tableowner='s2_migrator'
 loop
 execute format('alter table signal2_analysis.%I enable row level security',t);
 execute format('grant select,insert,update,delete on signal2_analysis.%I to s2_runtime',t);
 if not exists(select from pg_policies where schemaname='signal2_analysis' and tablename=t and policyname='internal_access') then
 execute format('create policy internal_access on signal2_analysis.%I to s2_runtime using (true) with check (true)',t);
 end if;
 end loop;
end $$;
grant usage,select on all sequences in schema signal2_analysis to s2_runtime;
commit;
