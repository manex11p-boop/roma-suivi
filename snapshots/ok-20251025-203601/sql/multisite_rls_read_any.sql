-- RLS v2: authenticated users can read all envois; write restricted by site_code; admins full RW
-- Prereqs: public.envois has site_code text; public.utilisateurs(user_id, role, site_code)

-- Helpers (idempotent)
create or replace function public.current_role()
returns text language sql stable as $$
  select coalesce((select u.role from public.utilisateurs u where u.user_id = auth.uid()), 'anon')
$$;

create or replace function public.current_site()
returns text language sql stable as $$
  select (select u.site_code from public.utilisateurs u where u.user_id = auth.uid())
$$;

alter table public.envois enable row level security;

-- 1) READ: any authenticated user can read all; admins too (implicit)
drop policy if exists "read_envois_any" on public.envois;
create policy "read_envois_any" on public.envois
  for select
  using (
    auth.role() = 'authenticated' or public.current_role() = 'admin'
  );

-- 2) INSERT: only own site or admin
drop policy if exists "insert_envois_by_site" on public.envois;
create policy "insert_envois_by_site" on public.envois
  for insert
  with check (
    public.current_role() = 'admin'
    or (auth.role() = 'authenticated' and site_code = public.current_site())
  );

-- 3) UPDATE: only own site or admin
drop policy if exists "update_envois_by_site" on public.envois;
create policy "update_envois_by_site" on public.envois
  for update
  using (
    public.current_role() = 'admin'
    or (auth.role() = 'authenticated' and site_code = public.current_site())
  )
  with check (
    public.current_role() = 'admin'
    or (auth.role() = 'authenticated' and site_code = public.current_site())
  );

-- 4) DELETE: admin only (optional but explicit)
drop policy if exists "delete_envois_admin_only" on public.envois;
create policy "delete_envois_admin_only" on public.envois
  for delete
  using (public.current_role() = 'admin');
