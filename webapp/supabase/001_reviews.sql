begin;
create table public.model_versions (version text primary key);
insert into public.model_versions values ('baseline_publik@9c60bc161f07');
create table public.scans (
 id uuid primary key default gen_random_uuid(), owner_id uuid not null default auth.uid(),
 sample text not null check(length(sample) between 1 and 3200), predicted text not null check(predicted in ('promosi','nonpromosi')),
 score double precision not null check(score between 0 and 1), version text not null references public.model_versions
);
create table public.review_queue (
 id uuid primary key default gen_random_uuid(), scan_id uuid unique not null references public.scans,
 created_at timestamptz not null default now()
);
create table public.manual_verifications (
 id uuid primary key default gen_random_uuid(), review_id uuid not null references public.review_queue,
 created_at timestamptz not null default now(), status text not null check(status in ('Belum diperiksa','Menunggu verifikasi','Terkonfirmasi promosi','Tidak terbukti sebagai promosi','Perlu pemeriksaan ulang')),
 manual text generated always as (case status when 'Terkonfirmasi promosi' then 'P' when 'Tidak terbukti sebagai promosi' then 'N' when 'Perlu pemeriksaan ulang' then 'R' end) stored,
 note text not null check(length(note)<=1000), evidence text not null check(length(evidence)<=1000), action text not null check(length(action)<=1000)
);
create table public.audit_logs (verification_id uuid primary key references public.manual_verifications, recorded_at timestamptz not null default now());
alter table public.model_versions enable row level security;
alter table public.scans enable row level security;
alter table public.review_queue enable row level security;
alter table public.manual_verifications enable row level security;
alter table public.audit_logs enable row level security;
create policy versions_read on public.model_versions for select to authenticated using(true);
create policy scans_read on public.scans for select to authenticated using(owner_id=auth.uid());
create policy scans_add on public.scans for insert to authenticated with check(owner_id=auth.uid());
create policy queue_read on public.review_queue for select to authenticated using(exists(select from public.scans where scans.id=scan_id));
create policy queue_add on public.review_queue for insert to authenticated with check(exists(select from public.scans where scans.id=scan_id));
create policy verif_read on public.manual_verifications for select to authenticated using(exists(select from public.review_queue where review_queue.id=review_id));
create policy verif_add on public.manual_verifications for insert to authenticated with check(exists(select from public.review_queue where review_queue.id=review_id));
create policy audit_read on public.audit_logs for select to authenticated using(exists(select from public.manual_verifications where manual_verifications.id=verification_id));
create function public.log_verification() returns trigger language plpgsql security definer set search_path='' as $$
begin insert into public.audit_logs(verification_id) values(new.id);return new;end $$;
create trigger verification_audit after insert on public.manual_verifications for each row execute function public.log_verification();
create function public.enqueue_scan(sample text,predicted text,score double precision,version text) returns uuid language plpgsql security invoker set search_path='' as $$
declare sid uuid; rid uuid;
begin insert into public.scans(sample,predicted,score,version) values($1,$2,$3,$4) returning id into sid;
insert into public.review_queue(scan_id) values(sid) returning id into rid;return rid;end $$;
revoke all on function public.enqueue_scan(text,text,double precision,text) from public,anon;
grant execute on function public.enqueue_scan(text,text,double precision,text) to authenticated;
grant select on public.model_versions, public.audit_logs to authenticated;
grant select,insert on public.scans,public.review_queue,public.manual_verifications to authenticated;
commit;
