create policy "company admins can delete audit reports" on public.audit_reports
for delete to authenticated using (
  exists (select 1 from public.memberships m where m.company_id = audit_reports.company_id and m.user_id = (select auth.uid()) and m.role = 'company_admin')
);
grant delete on public.audit_reports to authenticated;
