create table if not exists staging.santa_clara_fields (
  field_id text primary key,
  year integer not null,
  permit_num text not null,
  site_id text not null,
  boundary_acres numeric not null,
  linked_applications integer not null,
  label text not null default 'Permitted site boundary, not treated acres',
  loaded_on date default current_date,
  unique (permit_num, site_id, year)
);
create table if not exists staging.santa_clara_field_links (
  app_id text primary key,
  field_id text not null references staging.santa_clara_fields(field_id),
  year integer not null,
  section_distance_m integer not null,
  match_basis text not null default 'exact_permit_site_year',
  loaded_on date default current_date
);
create index if not exists santa_clara_field_links_field_idx on staging.santa_clara_field_links(field_id);
comment on table staging.santa_clara_fields is 'Santa Clara permitted site boundaries matched to PUR applications, not treated acres. Geometry is in data/field_boundaries/santa_clara_fields.geojson.';
comment on table staging.santa_clara_field_links is 'Side links from existing PUR applications to permitted site boundaries. Application coordinates and totals are unchanged.';
alter table staging.santa_clara_fields enable row level security;
alter table staging.santa_clara_field_links enable row level security;
revoke all on staging.santa_clara_fields, staging.santa_clara_field_links from public, anon, authenticated;
