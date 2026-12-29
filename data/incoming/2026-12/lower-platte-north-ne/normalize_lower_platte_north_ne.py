#!/usr/bin/env python3
"""Lower Platte North NRD (NE): two drone phragmites applications from contractor invoices (Sept 10, 2026).

Transcribed from the scanned invoices on pages 9-10 of the released PDF and checked against the page images.
Applicator name, field names, contractor address and phone, and prices are not included.

Usage: python3 normalize_lower_platte_north_ne.py [output csv]
"""
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ne_lower_platte_north_nrd_drone_applications_2026.csv')
import csv, json, collections, pickle, datetime
# ---- Lower Platte North NRD: two drone application invoices
K='ne_lower_platte_north_nrd_drone_applications_2026'
cols=['state_abbr','source_key','record_id','year','county','operator','activity','chemical','acres','lat','lon','raw_props']
L=[
 ('3406183','2949461','2026-09-10','09:00 AM','10:00 AM',16,'Saunders','Marble','16-14N-9E',41.179348,-96.415554,
   [('Accero (adjuvant)','9.0 fl oz/ac',1.1250,'gallons'),('Polaris','48.0 fl oz/ac',6.0,'gallons')],'Weeds - Phragmite',''),
 ('3406225','2949462','2026-09-10','11:15 AM','12:15 PM',13,'Saunders','Marble','16-14N-9E',41.185231,-96.420152,
   [('Accero (adjuvant)','9.0 fl oz/ac',0.9141,'gallons'),('Polaris','48.0 fl oz/ac',4.8750,'gallons')],'Weeds - Phragmite',''),
]
with open(OUT,'w',newline='') as f:
    w=csv.writer(f); w.writerow(cols)
    for i,(job,inv,date,st,en,ac,co,twp,tr,lat,lon,prods,purpose,note) in enumerate(L,1):
        rp={'job_no':job,'application_date':date,'start_time':st,'end_time':en,'acres':ac,'township':twp,'tier_range_section':tr,
            'products':[{'product':p,'epa_reg_no':('228-534' if p=='Polaris' else 'Exempt'),'rate':r,'quantity':q,'unit':u} for p,r,q,u in prods],'site_as_written':('Clear Creek 22-A' if job=='3406183' else 'Clear Creek Dam 22-A'),'purpose':purpose,
            'method':'drone application (contractor invoice)','carrier_gal_per_acre':5,
            'location':'field center printed on the invoice','source_file':'Request for Herbicide Use Records.pdf (pages 9-10, scanned invoices)',
            'extraction':'OCR of scanned invoice, checked against the page image','confidence':'high'}
        
        w.writerow(['NE',K,f'ne_lpnnrd_drone_{job}',2026,co,'Lower Platte North NRD (contractor drone application)','Phragmites control, drone herbicide application','Accero (adjuvant); Polaris',ac,lat,lon,json.dumps(rp,ensure_ascii=False,sort_keys=True)])
print('LPN rows', len(L))

