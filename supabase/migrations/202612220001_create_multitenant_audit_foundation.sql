-- InclusiHire AI tenant-scoped foundation.
create extension if not exists pgcrypto;

create table if not exists public.companies (
  id uuid primary key default gen_random_uuid(),
  name text not null check (length(trim(name)) between 2 and 160),
  owner_user_id uuid not null references auth.users(id) on delete restrict,
  created_at timestamptz not null default now()
);
create table if not exists public.memberships (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  user_id uuid not null references auth.users(id) on delete cascade,
  role text not null default 'company_admin' check (role in ('company_admin','recruiter','reviewer','viewer')),
  created_at timestamptz not null default now(),
  unique(company_id,user_id)
);
create table if not exists public.audit_reports (
  id uuid primary key default gen_random_uuid(),
  company_id uuid not null references public.companies(id) on delete cascade,
  created_by uuid not null references auth.users(id) on delete restrict,
  role_title text not null,
  seniority text not null,
  source_text text not null,
  result jsonb not null,
  inclusivity_score integer not null check (inclusivity_score between 0 and 100),
  clarity_score integer not null check (clarity_score between 0 and 100),
  created_at timestamptz not null default now()
);
create index if not exists companies_owner_user_id_idx on public.companies(owner_user_id);
create index if not exists memberships_user_idx on public.memberships(user_id);
create index if not exists audit_reports_company_created_idx on public.audit_reports(company_id,created_at desc);
create index if not exists audit_reports_created_by_idx on public.audit_reports(created_by);

alter table public.companies enable row level security;
alter table public.memberships enable row level security;
alter table public.audit_reports enable row level security;

create policy "members can view their companies" on public.companies for select to authenticated
using (owner_user_id = (select auth.uid()) or exists (select 1 from public.memberships m where m.company_id = companies.id and m.user_id = (select auth.uid())));
create policy "signed in users can create their own company" on public.companies for insert to authenticated
with check (owner_user_id = (select auth.uid()));
create policy "owners can update their companies" on public.companies for update to authenticated
using (owner_user_id = (select auth.uid())) with check (owner_user_id = (select auth.uid()));

create policy "users can view their memberships" on public.memberships for select to authenticated
using (user_id = (select auth.uid()));
create policy "company owners can add themselves" on public.memberships for insert to authenticated
with check (user_id = (select auth.uid()) and role = 'company_admin' and exists (select 1 from public.companies c where c.id = memberships.company_id and c.owner_user_id = (select auth.uid())));

create policy "members can view company audit reports" on public.audit_reports for select to authenticated
using (exists (select 1 from public.memberships m where m.company_id = audit_reports.company_id and m.user_id = (select auth.uid())));
create policy "members can create company audit reports" on public.audit_reports for insert to authenticated
with check (created_by = (select auth.uid()) and exists (select 1 from public.memberships m where m.company_id = audit_reports.company_id and m.user_id = (select auth.uid())));
create policy "company admins can update audit reports" on public.audit_reports for update to authenticated
using (exists (select 1 from public.memberships m where m.company_id = audit_reports.company_id and m.user_id = (select auth.uid()) and m.role = 'company_admin'))
with check (exists (select 1 from public.memberships m where m.company_id = audit_reports.company_id and m.user_id = (select auth.uid()) and m.role = 'company_admin'));
create policy "company admins can delete audit reports" on public.audit_reports for delete to authenticated
using (exists (select 1 from public.memberships m where m.company_id = audit_reports.company_id and m.user_id = (select auth.uid()) and m.role = 'company_admin'));

grant select, insert, update on public.companies to authenticated;
grant select, insert on public.memberships to authenticated;
grant select, insert, update, delete on public.audit_reports to authenticated;
