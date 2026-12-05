-- Placer and Nevada 2022 rows loaded earlier had no date, product, active ingredient, and often
-- no owner or method (the earlier path did not read these archives' MM/DD/YYYY dates or the
-- product.txt / chemical.txt lookups). Fill only fields that are NULL, from the same CDPR
-- records staged in public._ld_stage; amounts and coordinates are not touched.
with src as (
  select s.app_id, s.date, nullif(p.val,'') product, nullif(a.val,'') ai, s.owner, nullif(m.val,'') method
  from public._ld_stage s
  left join public._ld_dict p on p.kind='p' and p.id=s.prod
  left join public._ld_dict a on a.kind='a' and a.id=s.ai
  left join public._ld_dict m on m.kind='m' and m.id=s.meth
  where s.cr in (__NEVADA__, __PLACER__)
)
update public.applications t set
  date=coalesce(t.date,src.date), product=coalesce(t.product,src.product),
  active_ingredient=coalesce(t.active_ingredient,src.ai), owner=coalesce(t.owner,src.owner),
  method=coalesce(t.method,src.method)
from src where t.app_id=src.app_id and t.date is null;
