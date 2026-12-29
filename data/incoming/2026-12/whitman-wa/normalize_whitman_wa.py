#!/usr/bin/env python3
"""Whitman County (WA) Public Works 2024 pesticide application records: one staged row per filled application block.

The rows below were transcribed from the text layer of the 13 released PDF sheets and checked against each sheet.
Applicator names, license numbers, vehicle license and the department address and phone are not included.

Usage: python3 normalize_whitman_wa.py [output csv]
"""
import csv, json, collections
K='wa_whitman_county_public_works_application_records_2024'
# Transcribed from the text layer of the 13 released PDF sheets (one row per filled application block).
R=[
 ('2024-04-02 PV 1.pdf','2024-04-02','8:00 AM','8:20 AM','Wilma Drive 9006 & Wilma Drive E. 9007','puncturevine',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon')],20.00,30,0.667,''),
 ('2024-04-02 PV 1.pdf','2024-04-02','8:30 AM','8:35 AM','Steptoe Canyon Rd. 9280','puncturevine',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon')],15.00,30,0.500,''),
 ('2024-04-02 PV 1.pdf','2024-04-02','9:00 AM','9:05 AM','Wawawai Rd 9000','puncturevine',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon')],10.00,30,0.333,''),
 ('2024-04-02 PV 1.pdf','2024-04-02','9:50 AM','10:35 AM','Moyes Rd 8500','puncturevine',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon')],100.00,30,3.333,''),
 ('2024-04-02 PV 1.pdf','2024-04-02','11:00 AM','11:30 AM','Steiger Rd 8210; Wilcox Rd 8130; Penewawa Rd 8100','puncturevine',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon')],35.00,30,1.167,''),
 ('2024-04-02 PV 1.pdf','2024-04-02','12:00 PM','12:35 PM','Pat Oneil Rd 5630; Conrad Rd 8320','',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon')],20.00,30,0.667,''),
 ('2024-04-02 PV 2.pdf','2024-04-02','1:40 PM','1:55 PM','Central Ferry Rd 8195','puncturvine/volunteer wheat',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon'),('Roundup Pro Concentrate','524-529','32 oz/gallon')],20.00,30,0.667,''),
 ('2024-04-02 PV 2.pdf','2024-04-02','2:50 PM','3:15 PM','Bob Shultz Rd 4420','puncturvine',[('Panoramic 2SL','66222-141-81927','12 oz/gallon'),('Esplanade 200 SC','101563-144','5 oz/gallon'),('Efficax','n/a','8 oz/gallon'),('Roundup Pro Concentrate','524-529','32 oz/gallon')],80.00,30,2.667,''),
 ('2024-04-10 PV.pdf','2024-04-10','7:15 AM','7:30 AM','Hatley Rd 9550','puncturevine',[('Telar XP','432-1561','2 oz/gallon'),('Efficax','n/a','8 oz/gallon')],10.00,30,0.333,''),
 ('2024-04-10 PV.pdf','2024-04-10','7:40 AM','8:00 AM','Halpin Rd 8390','puncturevine',[('Telar XP','432-1561','2 oz/gallon'),('Efficax','n/a','8 oz/gallon')],25.00,30,0.833,''),
 ('2024-04-10 PV.pdf','2024-04-10','8:30 AM','8:55 AM','Bob Schultz Rd 4420','puncturevine',[('Telar XP','432-1561','2 oz/gallon'),('Efficax','n/a','8 oz/gallon')],15.00,30,0.500,''),
 ('2024-04-10 Yellow Mustard.pdf','2024-04-10','9:35 AM','9:50 AM','Jordan-Knott Rd 4010','yellow mustard',[('Telar XP','432-1561','2 oz/gallon'),('Syl-Tac','n/a','4 oz/gallon'),('Efficax','n/a','8 oz/gallon'),('Tordon 22K','62719-6','32 oz/gallon')],10.00,30,0.333,''),
 ('2024-04-22 DTF River.pdf','2024-04-22','8:00 AM','12:15 PM','Wawawai Rd. 9000','Dalmatian toadflax, whitetop, scotch thistle',[('Telar XP','432-1561','2 oz/gallon'),('Syl-Tac','n/a','4 oz/gallon'),('Efficax','n/a','8 oz/gallon'),('Tordon 22K','62719-6','32 oz/gallon')],55.00,30,1.833,'Spot sprayed from start of road at the east end, past Steptoe Canyon Rd about 1.2 miles and back, both sides'),
 ('2024-05-02 DTF Winona.pdf','2024-05-02','7:30 AM','8:15 AM','Grove Rd 4240','Dalmatian toadflax, poison hemlock',[('Telar XP','432-1561','2 oz/gallon'),('Syl-Tac','n/a','4 oz/gallon'),('Efficax','n/a','8 oz/gallon'),('Tordon 22K','62719-6','32 oz/gallon')],15.00,30,0.500,''),
 ('2024-05-02 DTF Winona.pdf','2024-05-02','8:40 AM','10:45 AM','Chicken Rd 4190; McCall Rd 4200, 4205','Dalmation toadflax',[('Telar XP','432-1561','2 oz/gallon'),('Syl-Tac','n/a','4 oz/gallon'),('Efficax','n/a','8 oz/gallon'),('Tordon 22K','62719-6','32 oz/gallon')],45.00,30,1.500,''),
 ('2024-05-02 DTF Winona.pdf','2024-05-02','10:45 AM','12:15 PM','Lancaster Rd 4100; Kackman Rd 4210','Dalmatian toadflax',[('Telar XP','432-1561','2 oz/gallon'),('Syl-Tac','n/a','4 oz/gallon'),('Efficax','n/a','8 oz/gallon'),('Tordon 22K','62719-6','32 oz/gallon')],15.00,30,0.500,''),
 ('2024-05-20 LS.pdf','2024-05-20','7:00 AM','9:15 AM','Upper Union Flat Creek Road - 8530','leafy spurge, poison hemlock',[('Method 240 SL','101563-177','8 oz/gallon'),('Telar XP','2217-813-2935','2 oz/gallon'),('Syl-Tac','n/a','6.4 oz/gallon'),('Crosshair','n/a','4 oz/gallon')],45.00,50,0.900,'Got blown out. A further note on the same sheet, with no date, gallons or acres, describes spot spraying the north side from Almota to Hamilton Hill, then the south side from Hamilton Hill to Klemgard Park; not staged as a separate application.'),
 ('2024-05-21 LS.pdf','2024-05-21','6:45 AM','8:10 AM','Upper Union Flat Creek Road - 8530','leafy spurge, poison hemlock',[('Method 240 SL','101563-177','8 oz/gallon'),('Telar XP','2217-813-2935','2 oz/gallon'),('Syl-Tac','n/a','6.4 oz/gallon'),('Crosshair','n/a','4 oz/gallon')],55.00,50,1.100,'spot sprayed south side from Klemgard Park to Almota'),
 ('2024-05-21 LS.pdf','2024-05-21','8:30 AM','9:45 AM','Penewawa - 8100','',[('Method 240 SL','101563-177','8 oz/gallon'),('Telar XP','2217-813-2935','2 oz/gallon'),('Syl-Tac','n/a','6.4 oz/gallon'),('Crosshair','n/a','4 oz/gallon')],45.00,50,0.900,'spot sprayed; started 2.5 miles south of Wilcox to the south; sprayed east side to Corps parking lot, then back up the west side for 2 miles; got blown out'),
 ('2024-05-28 PH, SKW, AW.pdf','2024-05-28','6:45 AM','8:00 AM','Garrison Rd - 9470','poison hemlock, spotted knapweed, absinth wormwood',[('Method 240 SL','101563-177','8 oz/gallon'),('Telar XP','2217-813-2935','2 oz/gallon'),('Syl-Tac','n/a','6.4 oz/gallon'),('Crosshair','n/a','4 oz/gallon')],55.00,50,1.100,'spot sprayed'),
 ('2024-05-28 PH, SKW, AW.pdf','2024-05-28','9:15 AM','9:40 AM','Bennett Road, both sides - 8040','',[('High Noon','62719-755','20 oz/gallon'),('Syl-Tac','n/a','6.4 oz/gallon'),('Crosshair','n/a','4 oz/gallon')],25.00,50,0.500,'spot sprayed'),
 ('2024-05-28 PH, SKW, AW.pdf','2024-05-28','10:15 AM','1:30 PM','Endicott - 4000 & Sheilds - 4500','',[('High Noon','62719-755','20 oz/gallon'),('Syl-Tac','n/a','6.4 oz/gallon'),('Crosshair','n/a','4 oz/gallon')],75.00,50,1.500,'spot sprayed; Endicott north side only from Winona to Diamond; Sheilds east side only from Endicott road to Gene Feenan Rd.; got blown out'),
 ('2024-06-13 PH, PT, ST Endicott, Lancaster.pdf','2024-06-13','6:45 AM','9:55 AM','Endicott Rd (4000); Lancaster Road (4100)','plumeless thistle, scotch thistle, poison hemlock',[('Escort XP','432-1549','2 oz/gallon'),('High Noon','62719-755','20 oz/gallon'),('Vista XRT','62719-586','8 oz/gallon'),('Syl-Tac','n/a','2.5 oz/gallon'),('Crosshair','n/a','4 oz/gallon')],200.00,25,8.000,'Spot sprayed Endicott Rd (4000), south side from Diamond to Lancaster Road; spot sprayed Lancaster Road (4100), west/north side from Endicott Rd to Kackman Rd.'),
 ('2024-06-13 PH, PT, ST Endicott, Lancaster.pdf','2024-06-13','12:00 PM','3:30 PM','Lancaster road','plumeless thistle, scotch thistle, poison hemlock',[('High Noon','62719-755','20 oz/gallon'),('Syl-Tac','n/a','2.5 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Broadrange 55','2217-813-2935','32 oz/gallon')],200.00,50,4.000,'Sprayed north/west side of Lancaster road from Kackman to St. John; sprayed east/south side of Lancaster road from St. John to one mile south of Kackman.'),
 ('2024-07-25 Phragmites.pdf','2024-07-25','6:45 AM','3:45 PM','Almota, Prune Orchard, Johnson, Flemming, Ed Hamilton, Endicott-St. John, and Green Hollow roads','phragmites',[('Ecomazapyr 2 SL','81927-22','96 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Syl-tac','n/a','6 oz/gallon')],25.00,50,0.500,'Spot sprayed various spots of phragmites throughout the county; got blown out'),
 ('2024-07-29 Phragmites.pdf','2024-07-29','6:00 AM','11:30 AM','Gardener, Little Alkalai roads','phragmites',[('Ecomazapyr 2 SL','81927-22','96 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Syl-tac','n/a','6 oz/gallon')],15.00,50,0.300,'Spot sprayed various spots of phragmites throughout the county; got blown out'),
 ('2024-07-31 PV, RSW.pdf','2024-07-31','6:45 AM','7:30 AM','Bob Shultz Road','puncturevine',[('Ecomazapyr 2 SL','81927-22','96 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Syl-tac','n/a','6 oz/gallon')],30.00,50,0.600,'spot sprayed'),
 ('2024-07-31 PV, RSW.pdf','2024-07-31','7:30 AM','8:15 AM','Steiger Road','puncturevine',[('Ecomazapyr 2 SL','81927-22','96 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Syl-tac','n/a','6 oz/gallon')],10.00,50,0.200,'spot sprayed'),
 ('2024-07-31 PV, RSW.pdf','2024-07-31','8:15 AM','9:45 AM','Moys Road','puncturevine',[('Ecomazapyr 2 SL','81927-22','96 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Syl-tac','n/a','6 oz/gallon')],35.00,50,0.700,'spot sprayed'),
 ('2024-07-31 PV, RSW.pdf','2024-07-31','9:45 AM','10:30 AM','Jenkins Road','rush skeletonweed',[('Ecomazapyr 2 SL','81927-22','96 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Syl-tac','n/a','6 oz/gallon')],50.00,50,None,'spot sprayed; acres left blank on the sheet'),
 ('2024-07-31 PV, RSW.pdf','2024-07-31','10:30 AM','11:45 AM','Upper Union Flat & Pat Oniel roads','rush skeletonweed',[('Ecomazapyr 2 SL','81927-22','96 oz/gallon'),('Crosshair','n/a','4 oz/gallon'),('Syl-tac','n/a','6 oz/gallon')],35.00,50,None,'spot sprayed; acres left blank on the sheet'),
]
cols=['state_abbr','source_key','record_id','year','county','operator','activity','chemical','acres','lat','lon','raw_props']
tg=0; ta=0
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wa_whitman_county_public_works_application_records_2024.csv')
with open(OUT,'w',newline='') as f:
    w=csv.writer(f); w.writerow(cols)
    for i,(src,date,st,en,site,target,prods,gal,rate,ac,note) in enumerate(R,1):
        rp={'application_date':date,'start_time':st,'end_time':en,'roads_as_recorded':site,'target_weeds_as_recorded':target,
            'products':[{'product':p,'epa_reg_no':e,'concentration':c} for p,e,c in prods],
            'gallons_applied':gal,'rate_gal_per_acre':rate,'acres_sprayed':ac,'project_no':'D005',
            'source_file':src,'extraction':'text layer of PDF (Excel export), transcribed and checked against the sheet',
            'location':'road names only; not geolocated','confidence':'high'}
        if note: rp['sheet_note']=note
        tg+=gal; ta+=ac or 0
        w.writerow(['WA',K,f'wa_whitman_pw_2024_{i:03d}',2024,'Whitman','Whitman County Public Works Department','Roadside noxious weed control (county road spray record)','; '.join(p for p,_,_ in prods),'' if ac is None else ac,'','',json.dumps(rp,ensure_ascii=False,sort_keys=True)])
print('rows',len(R),'gallons',tg,'acres',round(ta,3),'acres blank',sum(1 for r in R if r[9] is None))
print(collections.Counter(r[0] for r in R))
# consistency: acres ~= gallons/rate
for r in R:
    if r[9] is not None and abs(r[7]/r[8]-r[9])>0.01: print('acre mismatch', r[0], r[1], r[7], r[8], r[9])
