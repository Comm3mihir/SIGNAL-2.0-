-- Review-only bootstrap for a clean SIGNAL 2 analysis schema. Never run on the pilot schema.
begin;
create extension if not exists vector with schema extensions;
create role s2_migrator nologin;
create role s2_runtime nologin;
create schema signal2_analysis authorization s2_migrator;
revoke all on schema signal2_analysis from public, anon, authenticated;
grant usage on schema signal2_analysis to s2_runtime;
create table signal2_analysis.identity_guard(project text primary key);
insert into signal2_analysis.identity_guard values ('qfuqpusymlgjicpsmjcz');
revoke all on signal2_analysis.identity_guard from public,anon,authenticated;
grant select on signal2_analysis.identity_guard to s2_migrator,s2_runtime;
commit;
