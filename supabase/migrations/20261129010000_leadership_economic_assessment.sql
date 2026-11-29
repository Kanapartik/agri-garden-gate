-- Private workbook snapshots and client-scoped leadership follow-up decisions.
begin;
create table public.fieldwork_economic_snapshots(id text primary key,client_id uuid not null references public.studio_clients(id),source_hash text not null check(source_hash ~ '^[a-f0-9]{64}$'),payload jsonb not null,imported_at timestamptz not null default now());
create table public.fieldwork_economic_actions(id uuid primary key default gen_random_uuid(),snapshot_id text not null references public.fieldwork_economic_snapshots(id),opportunity_id text not null,lga text not null,title text not null check(length(trim(title)) between 2 and 200),owner_id uuid not null references public.fieldwork_accounts(id),due_date date not null,status text not null check(status in ('Open','Under review','In progress','Completed','Deferred')),note text not null default '' check(length(note)<=5000),revision integer not null default 1,updated_by uuid not null references public.fieldwork_accounts(id),updated_at timestamptz not null default now());
create table public.fieldwork_economic_action_audit(id bigint generated always as identity primary key,action_id uuid not null references public.fieldwork_economic_actions(id),actor_id uuid not null references public.fieldwork_accounts(id),previous_status text,next_status text,note text,occurred_at timestamptz not null default now());
alter table public.fieldwork_economic_snapshots enable row level security;
alter table public.fieldwork_economic_actions enable row level security;
alter table public.fieldwork_economic_action_audit enable row level security;
revoke all on public.fieldwork_economic_snapshots,public.fieldwork_economic_actions,public.fieldwork_economic_action_audit from anon,authenticated;
create function public.fieldwork_economic_dispatch(p_token_hash text,p_action text default 'economic',p_payload jsonb default '{}') returns jsonb language plpgsql security definer set search_path=public,pg_temp as $$
declare actor fieldwork_accounts;snap fieldwork_economic_snapshots;item fieldwork_economic_actions;old_status text;op text:=coalesce(p_payload->>'op','read');
begin
 select a.* into actor from fieldwork_accounts a join fieldwork_sessions s on s.account_id=a.id where s.token_hash=p_token_hash and s.revoked_at is null and s.expires_at>now() and a.active;
 if not found then return jsonb_build_object('error','unauthorized');end if;
 if actor.must_change_password then return jsonb_build_object('error','password_change_required');end if;
 select * into snap from fieldwork_economic_snapshots where id='jaip-2026-11-26';
 if not found then return jsonb_build_object('error','assessment_unavailable');end if;
 if not public.studio_client_manager(actor.id,snap.client_id) then return jsonb_build_object('error','forbidden');end if;
 if op='save_action' then
  if length(trim(coalesce(p_payload->>'note','')))=0 then return jsonb_build_object('error','review_note_required');end if;
  if not exists(select 1 from jsonb_array_elements(snap.payload->'opportunities'->'rows') with ordinality r(value,n) where 'O'||n::text=p_payload->>'opportunityId') then return jsonb_build_object('error','invalid_request','message','Select a valid assessment opportunity.');end if;
  if p_payload->>'lga'<>'Statewide' and not exists(select 1 from jsonb_array_elements(snap.payload->'coverage') r where r->>0=p_payload->>'lga') then return jsonb_build_object('error','invalid_request');end if;
  if not exists(select 1 from studio_members m join fieldwork_accounts a on a.id=m.account_id where m.client_id=snap.client_id and m.account_id=(p_payload->>'ownerId')::uuid and m.role in ('admin','leadership') and m.active and a.active) then return jsonb_build_object('error','forbidden');end if;
  if nullif(p_payload->>'id','') is not null then
   select * into item from fieldwork_economic_actions where id=(p_payload->>'id')::uuid and snapshot_id=snap.id for update;
   if not found then return jsonb_build_object('error','forbidden');end if;
   if item.revision<>coalesce((p_payload->>'revision')::integer,0) then return jsonb_build_object('error','conflict');end if;old_status:=item.status;
   update fieldwork_economic_actions set title=trim(p_payload->>'title'),owner_id=(p_payload->>'ownerId')::uuid,due_date=(p_payload->>'dueDate')::date,status=p_payload->>'status',note=coalesce(p_payload->>'note',''),revision=revision+1,updated_by=actor.id,updated_at=now() where id=item.id returning * into item;
  else
   insert into fieldwork_economic_actions(snapshot_id,opportunity_id,lga,title,owner_id,due_date,status,note,updated_by) values(snap.id,p_payload->>'opportunityId',p_payload->>'lga',trim(p_payload->>'title'),(p_payload->>'ownerId')::uuid,(p_payload->>'dueDate')::date,p_payload->>'status',coalesce(p_payload->>'note',''),actor.id) returning * into item;
  end if;
  insert into fieldwork_economic_action_audit(action_id,actor_id,previous_status,next_status,note) values(item.id,actor.id,old_status,item.status,item.note);
  return jsonb_build_object('action',to_jsonb(item));
 elsif op='read' then
  return jsonb_build_object('snapshot',snap.payload,'account',jsonb_build_object('id',actor.id,'name',actor.full_name),'actions',(select coalesce(jsonb_agg(to_jsonb(x) order by x.due_date),'[]') from fieldwork_economic_actions x where x.snapshot_id=snap.id),'people',(select coalesce(jsonb_agg(jsonb_build_object('id',a.id,'name',a.full_name) order by a.full_name),'[]') from studio_members m join fieldwork_accounts a on a.id=m.account_id where m.client_id=snap.client_id and m.active and a.active and m.role in ('admin','leadership')));
 elsif op='history' then
  if not exists(select 1 from fieldwork_economic_actions where id=(p_payload->>'id')::uuid and snapshot_id=snap.id) then return jsonb_build_object('error','forbidden');end if;
  return jsonb_build_object('events',(select coalesce(jsonb_agg(jsonb_build_object('actor',a.full_name,'at',x.occurred_at,'from',x.previous_status,'to',x.next_status,'note',x.note) order by x.occurred_at desc),'[]') from fieldwork_economic_action_audit x join fieldwork_accounts a on a.id=x.actor_id where x.action_id=(p_payload->>'id')::uuid));
 end if;
 return jsonb_build_object('error','invalid_action');
exception when invalid_text_representation or invalid_datetime_format or datetime_field_overflow or check_violation or not_null_violation or foreign_key_violation then return jsonb_build_object('error','invalid_request');
end $$;
revoke all on function public.fieldwork_economic_dispatch(text,text,jsonb) from public,anon,authenticated;
grant execute on function public.fieldwork_economic_dispatch(text,text,jsonb) to anon,authenticated;
commit;
