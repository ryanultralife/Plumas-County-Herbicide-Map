"""Build staging.planned_use rows for the Ozark Electric Cooperative 2026 herbicide schedule.

Transcribed from the "Scheduled ROW Work" table at https://www.ozarkelectric.com/right-of-way,
read 2026-12-29. Only the Herbicide Application rows are kept. Planned use, not confirmed application.
"""
import csv, json
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = 'https://www.ozarkelectric.com/right-of-way'
REQUEST = 'mo-ozark-electric-row-schedule-2026'
SCHEDULE = [
    ('Brown Springs', 'All'), ('Cape Fair', 'All'), ('Cave Springs', 'All'), ('Elsey', 'All'),
    ('Flat Creek', 'All'), ('Nixa', '2'), ('Riverdale', 'All'),
]
COLS = ['record_id', 'category', 'request_id', 'notification_year', 'county', 'operator', 'plan_kind',
        'source_ref', 'name', 'lat', 'lon', 'location_method', 'plan_acres', 'planned_chemicals',
        'chemicals_basis', 'details', 'application_status']

rows = []
for i, (sub, feeders) in enumerate(SCHEDULE, 1):
    details = {
        'agency': 'Ozark Electric Cooperative', 'state_abbr': 'MO',
        'record_type': 'published contractor herbicide schedule',
        'substation': sub, 'feeders': feeders,
        'target_start_date': '2026-06-01', 'target_completion_date': '2026-09-30',
        'source_url': URL, 'retrieved_on': '2026-12-29',
    }
    rows.append({
        'record_id': f'ozark-electric-row-2026:{i:03d}', 'category': 'contract_scope', 'request_id': REQUEST,
        'notification_year': 2026, 'county': '', 'operator': 'Progressive Solutions',
        'plan_kind': 'utility_row_herbicide', 'source_ref': URL,
        'name': f'{sub} substation, ' + ('all feeders' if feeders == 'All' else f'feeder {feeders}'),
        'lat': '', 'lon': '', 'location_method': 'none:table_only', 'plan_acres': '', 'planned_chemicals': '',
        'chemicals_basis': 'not_stated', 'details': json.dumps(details, sort_keys=True),
        'application_status': 'planned_use_not_confirmed_application',
    })
with open(HERE / 'mo-ozark-electric-planned-use-2026.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows))
