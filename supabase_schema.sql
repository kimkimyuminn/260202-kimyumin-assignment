-- 분수 탐구실 0차 데이터베이스 구조
-- Streamlit 서버의 service_role 키만 사용합니다. 공개 API 정책은 추가하지 마세요.

create extension if not exists pgcrypto;

create table if not exists public.classes (
  class_code text primary key check (class_code ~ '^[A-Z0-9]{6}$'),
  created_at timestamptz not null default now(),
  open_rooms jsonb not null default '[]'::jsonb check (jsonb_typeof(open_rooms) = 'array'),
  student_count integer not null check (student_count between 1 and 40)
);

create table if not exists public.students (
  id uuid primary key default gen_random_uuid(),
  class_code text not null references public.classes(class_code) on delete cascade,
  number integer not null check (number between 1 and 40),
  pin_hash text not null,
  pin_salt text not null,
  nickname text not null check (char_length(nickname) between 1 and 12),
  avatar text not null,
  created_at timestamptz not null default now(),
  unique (class_code, number)
);

create table if not exists public.activity_logs (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.students(id) on delete cascade,
  room_id text not null,
  mode text not null check (mode in ('explore', 'create', 'solve')),
  problem_id text,
  submitted_answer jsonb not null default '{}'::jsonb,
  is_correct boolean not null,
  attempt_no integer not null default 1 check (attempt_no > 0),
  hints_used integer not null default 0 check (hints_used between 0 and 3),
  duration_sec integer not null default 0 check (duration_sec >= 0),
  misconception_tags text[] not null default '{}',
  created_at timestamptz not null default now()
);

create table if not exists public.creations (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references public.students(id) on delete cascade,
  class_code text not null references public.classes(class_code) on delete cascade,
  room_id text not null,
  payload jsonb not null,
  title text not null check (char_length(title) between 1 and 80),
  is_hidden boolean not null default false,
  created_at timestamptz not null default now()
);

create index if not exists activity_logs_student_created_idx
  on public.activity_logs(student_id, created_at desc);
create index if not exists activity_logs_room_idx
  on public.activity_logs(room_id);
create index if not exists creations_class_room_created_idx
  on public.creations(class_code, room_id, created_at desc);

alter table public.classes enable row level security;
alter table public.students enable row level security;
alter table public.activity_logs enable row level security;
alter table public.creations enable row level security;
