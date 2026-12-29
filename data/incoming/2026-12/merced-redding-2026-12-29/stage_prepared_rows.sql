-- Private prepared California application rows for City of Redding PRR-2026-802.
-- Not loaded into public.applications. Safe to rerun.

create table if not exists staging.prepared_ca_applications (
  app_id text primary key,
  source text not null,
  region text,
  date text,
  year integer,
  lat double precision,
  lon double precision,
  county text,
  land_type text,
  owner text,
  product text,
  active_ingredient text,
  amount double precision,
  unit text,
  method text,
  activity text,
  project text,
  status text,
  acres double precision,
  loc_quality text,
  reported_applications integer,
  product_qty double precision,
  product_unit text,
  reg_no text,
  request_id text not null,
  disposition text not null,
  loaded_on date default current_date
);

alter table staging.prepared_ca_applications enable row level security;
revoke all on staging.prepared_ca_applications from public, anon, authenticated;

insert into staging.prepared_ca_applications (
  app_id, source, region, date, year, lat, lon, county, land_type, owner, product, active_ingredient, amount, unit, method, activity, project, status, acres, loc_quality, reported_applications, product_qty, product_unit, reg_no, request_id, disposition
) values
('cpra-city-of-redding-pca:2026-01:WEB264261090:1', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'EMPERO', 'HALOSULFURON-METHYL', 0.070312, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 1.5, 'OZ', '91234-31-ZB', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:2', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'ELEMENT 4', 'TRICLOPYR, BUTOXYETHYL ESTER', 4.330351, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 100, 'OZ', '62719-40-ZC', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:3', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'SEMERA SC', 'FLUMIOXAZIN', 1.228766, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 7, 40, 'OZ', '91234-204-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:4', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'ALOFT LC G INSECTICIDE', 'CLOTHIANIDIN; BIFENTHRIN', null, null, null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 25, 'LB', '59639-215-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:5', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'BRANDT NO FOAM A', null, null, null, null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 2, 175, 'OZ', '48813-50024-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:6', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'PENDULUM AQUACAP HERBICIDE', 'PENDIMETHALIN', 38.914507, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 9, 1315, 'OZ', '241-416-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:7', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'FUSILADE II TURF & ORNAMENTAL HERBICIDE', 'FLUAZIFOP-P-BUTYL', 0.047079, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 3, 'OZ', '100-1084-ZA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:8', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'RANGER PRO HERBICIDE', 'GLYPHOSATE, ISOPROPYLAMINE SALT', 80.323604, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 30, 2578.5, 'OZ', '524-517-ZC', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:9', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'PREMIUM MSO METHYLATED SPRAY OIL', null, null, null, null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 13, 373, 'OZ', '5905-50109-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:10', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'ORNAMEC 170 GRASS HERBICIDE', 'FLUAZIFOP-P-BUTYL', 0.001969, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 2, 'OZ', '2217-751-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:11', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'RESOLUTE 4FL', 'PRODIAMINE', 9.065793, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 22, 294, 'OZ', '100-1139-ZC', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:12', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'ROUNDUP CUSTOM FOR AQUATIC & TERRESTRIAL USE', 'GLYPHOSATE, ISOPROPYLAMINE SALT', 10.313671, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 7, 236, 'OZ', '524-343-ZI', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-01:WEB264261090:13', 'cpra-city-of-redding-pca', 'shasta-cascade', '01/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'Q4 PLUS TURF HERBICIDE FOR GRASSY & BROADLEAF WEEDS', '2,4-D, DIMETHYLAMINE SALT', 0.908329, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264261090 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 3, 108, 'OZ', '2217-930-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-02:WEB264276457:1', 'cpra-city-of-redding-pca', 'shasta-cascade', '02/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'SEMERA SC', 'FLUMIOXAZIN', 0.030719, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264276457 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 1, 'OZ', '91234-204-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-02:WEB264276457:2', 'cpra-city-of-redding-pca', 'shasta-cascade', '02/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'BRANDT NO FOAM A', null, null, null, null, '30 LANDSCAPE MAIN', 'MSPUR WEB264276457 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 65, 'OZ', '48813-50024-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-02:WEB264276457:3', 'cpra-city-of-redding-pca', 'shasta-cascade', '02/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'PENDULUM AQUACAP HERBICIDE', 'PENDIMETHALIN', 12.606525, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264276457 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 4, 426, 'OZ', '241-416-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-02:WEB264276457:4', 'cpra-city-of-redding-pca', 'shasta-cascade', '02/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'RANGER PRO HERBICIDE', 'GLYPHOSATE, ISOPROPYLAMINE SALT', 14.641107, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264276457 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 6, 470, 'OZ', '524-517-ZC', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-02:WEB264276457:5', 'cpra-city-of-redding-pca', 'shasta-cascade', '02/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'PREMIUM MSO METHYLATED SPRAY OIL', null, null, null, null, '30 LANDSCAPE MAIN', 'MSPUR WEB264276457 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 2, 'OZ', '5905-50109-AA', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load'),
('cpra-city-of-redding-pca:2026-02:WEB264276457:6', 'cpra-city-of-redding-pca', 'shasta-cascade', '02/01/2026', 2026, null, null, 'Shasta', 'other', '45264500005', 'RESOLUTE 4FL', 'PRODIAMINE', 0.246688, 'lbs', null, '30 LANDSCAPE MAIN', 'MSPUR WEB264276457 30 LANDSCAPE MAIN', 'completed', null, 'unmapped-countywide', 1, 8, 'OZ', '100-1139-ZC', 'city-of-redding-pca', 'new_not_in_pur_or_earlier_load')
on conflict (app_id) do nothing;
