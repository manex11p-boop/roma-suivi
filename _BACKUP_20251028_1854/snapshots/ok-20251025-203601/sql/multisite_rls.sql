-- 1) Colonne site_code sur la table envois
alter table if exists public.envois
  add column if not exists site_code text;

create index if not exists idx_envois_site_code on public.envois(site_code);

-- 2) Table des utilisateurs applicatifs (métadonnées liées à auth.users)
create table if not exists public.utilisateurs (
  user_id uuid primary key references auth.users(id) on delete cascade,
  role text not null default 'user',            -- 'user' | 'admin'
  site_code text not null,                      -- ex: 'SITEA', 'SITEB'
  created_at timestamptz not null default now(),
  updated_at timestamptz
);

-- trigger updated_at
create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin new.updated_at := now(); return new; end $$;

drop trigger if exists trg_utilisateurs_updated_at on public.utilisateurs;
create trigger trg_utilisateurs_updated_at
before update on public.utilisateurs
for each row execute function public.set_updated_at();

create index if not exists idx_utilisateurs_site on public.utilisateurs(site_code);
create index if not exists idx_utilisateurs_role on public.utilisateurs(role);

-- 3) Petites fonctions helpers pour RLS
create or replace function public.current_role()
returns text language sql stable as $$
  select coalesce((select u.role from public.utilisateurs u where u.user_id = auth.uid()), 'anon')
$$;

create or replace function public.current_site()
returns text language sql stable as $$
  select (select u.site_code from public.utilisateurs u where u.user_id = auth.uid())
$$;

-- 4) RLS Policies
alter table public.envois enable row level security;

-- a) Lecture : user voit son site; admin voit tout
drop policy if exists "read_envois" on public.envois;
create policy "read_envois" on public.envois
  for select
  using (
    public.current_role() = 'admin'
    or (public.current_role() = 'user' and site_code = public.current_site())
  );

-- b) Insertion : user ne peut insérer que pour son site; admin peut tout
drop policy if exists "insert_envois" on public.envois;
create policy "insert_envois" on public.envois
  for insert
  with check (
    public.current_role() = 'admin'
    or (public.current_role() = 'user' and site_code = public.current_site())
  );

-- c) Mise à jour : mêmes règles
drop policy if exists "update_envois" on public.envois;
create policy "update_envois" on public.envois
  for update
  using (
    public.current_role() = 'admin'
    or (public.current_role() = 'user' and site_code = public.current_site())
  )
  with check (
    public.current_role() = 'admin'
    or (public.current_role() = 'user' and site_code = public.current_site())
  );

-- (Optionnel) suppression : idem
-- drop policy if exists "delete_envois" on public.envois;
-- create policy "delete_envois" on public.envois
--   for delete using (public.current_role() = 'admin');

-- 5) Seed minimal (à adapter) : crée un utilisateur applicatif si besoin
-- insert into public.utilisateurs (user_id, role, site_code)
-- values ('<UUID_auth_user>', 'admin', 'HQ') on conflict (user_id) do update set role='admin', site_code='HQ';
