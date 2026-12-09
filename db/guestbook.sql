-- 방명록 테이블과 함수. Supabase 대시보드 → SQL Editor 에 통째로 붙여 넣고 Run 하세요.
-- 비밀번호는 평문으로 저장하지 않고, 서버(Postgres)에서 bcrypt 로 해시해서 저장합니다.
-- 테이블에 직접 접근하는 권한은 모두 막아 두고, 아래 함수로만 읽고 씁니다.

create extension if not exists pgcrypto with schema extensions;

create table if not exists public.guestbook (
  id          bigint generated always as identity primary key,
  nickname    text        not null check (char_length(btrim(nickname)) between 1 and 20),
  body        text        not null check (char_length(btrim(body)) between 2 and 1000),
  pw_hash     text        not null,
  created_at  timestamptz not null default now(),
  updated_at  timestamptz,
  hidden      boolean     not null default false
);

create index if not exists guestbook_created_idx on public.guestbook (created_at desc);

-- 관리자 비밀번호(아빠용). 아무 글이나 지울 수 있습니다.
create table if not exists public.guestbook_admin (
  id      int primary key default 1 check (id = 1),
  pw_hash text not null
);

-- 테이블 직접 접근은 전부 차단. 아래 함수(security definer)로만 다룹니다.
alter table public.guestbook       enable row level security;
alter table public.guestbook_admin enable row level security;
revoke all on public.guestbook       from anon, authenticated;
revoke all on public.guestbook_admin from anon, authenticated;

-- 관리자 비밀번호 설정 (아래 '바꿀비밀번호' 를 원하는 값으로 고쳐서 실행)
insert into public.guestbook_admin (id, pw_hash)
values (1, crypt('바꿀비밀번호', gen_salt('bf')))
on conflict (id) do update set pw_hash = excluded.pw_hash;

-- ── 목록 읽기 ────────────────────────────────────────────────
create or replace function public.gb_list(p_limit int default 50, p_offset int default 0)
returns table (id bigint, nickname text, body text, created_at timestamptz, updated_at timestamptz)
language sql
security definer
set search_path = public, extensions
as $$
  select g.id, g.nickname, g.body, g.created_at, g.updated_at
  from public.guestbook g
  where g.hidden = false
  order by g.created_at desc
  limit least(greatest(p_limit, 1), 100)
  offset greatest(p_offset, 0);
$$;

-- ── 글 쓰기 ──────────────────────────────────────────────────
create or replace function public.gb_post(p_nickname text, p_password text, p_body text)
returns bigint
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_id bigint;
  v_recent int;
begin
  if char_length(btrim(coalesce(p_nickname, ''))) = 0 then
    raise exception '닉네임을 입력해 주세요.';
  end if;
  if char_length(coalesce(p_password, '')) < 4 then
    raise exception '비밀번호는 4자 이상으로 정해 주세요.';
  end if;
  if char_length(btrim(coalesce(p_body, ''))) < 2 then
    raise exception '내용을 입력해 주세요.';
  end if;

  -- 아주 단순한 도배 방지: 최근 1분 안에 글이 5개 넘게 올라왔으면 거절
  select count(*) into v_recent
  from public.guestbook
  where created_at > now() - interval '1 minute';
  if v_recent >= 5 then
    raise exception '잠시 후 다시 시도해 주세요.';
  end if;

  insert into public.guestbook (nickname, body, pw_hash)
  values (btrim(p_nickname), btrim(p_body), crypt(p_password, gen_salt('bf')))
  returning id into v_id;

  return v_id;
end;
$$;

-- ── 수정 ─────────────────────────────────────────────────────
create or replace function public.gb_edit(p_id bigint, p_password text, p_body text)
returns boolean
language plpgsql
security definer
set search_path = public, extensions
as $$
declare v_ok boolean;
begin
  if char_length(btrim(coalesce(p_body, ''))) < 2 then
    raise exception '내용을 입력해 주세요.';
  end if;

  update public.guestbook
  set body = btrim(p_body), updated_at = now()
  where id = p_id
    and hidden = false
    and pw_hash = crypt(coalesce(p_password, ''), pw_hash)
  returning true into v_ok;

  if v_ok is null then
    raise exception '비밀번호가 맞지 않습니다.';
  end if;
  return true;
end;
$$;

-- ── 삭제 (본인 비밀번호 또는 관리자 비밀번호) ─────────────────
create or replace function public.gb_delete(p_id bigint, p_password text)
returns boolean
language plpgsql
security definer
set search_path = public, extensions
as $$
declare
  v_ok    boolean;
  v_admin text;
begin
  select pw_hash into v_admin from public.guestbook_admin where id = 1;

  update public.guestbook
  set hidden = true
  where id = p_id
    and hidden = false
    and (
      pw_hash = crypt(coalesce(p_password, ''), pw_hash)
      or (v_admin is not null and v_admin = crypt(coalesce(p_password, ''), v_admin))
    )
  returning true into v_ok;

  if v_ok is null then
    raise exception '비밀번호가 맞지 않습니다.';
  end if;
  return true;
end;
$$;

-- 브라우저(anon)에게는 이 네 함수만 허용합니다.
revoke all on function public.gb_list(int, int)             from public;
revoke all on function public.gb_post(text, text, text)     from public;
revoke all on function public.gb_edit(bigint, text, text)   from public;
revoke all on function public.gb_delete(bigint, text)       from public;
grant execute on function public.gb_list(int, int)           to anon, authenticated;
grant execute on function public.gb_post(text, text, text)   to anon, authenticated;
grant execute on function public.gb_edit(bigint, text, text) to anon, authenticated;
grant execute on function public.gb_delete(bigint, text)     to anon, authenticated;
