-- Run this in the Supabase SQL editor to make shared notes.
-- Before running: replace ADMIN_EMAIL_HERE below with the admin's email.
create table if not exists notes (
  id bigint generated always as identity primary key,
  lat double precision not null,
  lon double precision not null,
  text text not null check (char_length(text) <= 300),
  author text check (char_length(author) <= 60),
  created_at timestamptz default now()
);
alter table notes enable row level security;
create policy "anyone can read"  on notes for select using (true);
create policy "anyone can add"   on notes for insert with check (true);
-- Only the admin account can delete. No update policy, so nobody can edit notes.
create policy "admin can delete" on notes for delete to authenticated
  using ((auth.jwt() ->> 'email') = 'ADMIN_EMAIL_HERE');
-- Then in Supabase: Authentication > Users > Add user (email + password) for the admin,
-- and Authentication > Sign In / Providers > turn OFF "Allow new users to sign up".
