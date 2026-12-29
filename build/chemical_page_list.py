"""Which chemicals get a page at /chemicals/<slug>/, and which reported names belong to each.

A chemical is listed when California's use reports hold at least 5,000 applications of it for
2020-2025, or when it is a forestry, roadside, fumigant or widely searched chemical with enough
records to say something real. Left out on purpose: spray oils, soaps, adjuvants, disinfectants,
insect pheromones and single microbial strains, which would only repeat a template.

Columns: slug | page name | kind | reported-name pattern | USGS compound names (; separated)
Salts and esters of one active ingredient share a page, as build/gen_chemical_maps.py does.
"""
import re

RAW = r"""
glyphosate|Glyphosate|herbicide|^GLYPHOSATE|GLYPHOSATE
2-4-d|2,4-D|herbicide|^(2,4-D(,|$)|2,4-DICHLOROPHENOXYACETIC ACID)|2,4-D
atrazine|Atrazine|herbicide|^ATRAZINE|ATRAZINE
dicamba|Dicamba|herbicide|^DICAMBA|3,6-DICHLORO-O-ANISIC ACID|DICAMBA
glufosinate|Glufosinate|herbicide|^GLUFOSINATE|GLUFOSINATE
paraquat|Paraquat|herbicide|^PARAQUAT|PARAQUAT
simazine|Simazine|herbicide|^SIMAZINE|SIMAZINE
triclopyr|Triclopyr|herbicide|^TRICLOPYR|TRICLOPYR
oxyfluorfen|Oxyfluorfen|herbicide|^OXYFLUORFEN|OXYFLUORFEN
clethodim|Clethodim|herbicide|^CLETHODIM|CLETHODIM
pendimethalin|Pendimethalin|herbicide|^PENDIMETHALIN|PENDIMETHALIN
indaziflam|Indaziflam|herbicide|^INDAZIFLAM|INDAZIFLAM
rimsulfuron|Rimsulfuron|herbicide|^RIMSULFURON|RIMSULFURON
saflufenacil|Saflufenacil|herbicide|^SAFLUFENACIL|SAFLUFENACIL
carfentrazone-ethyl|Carfentrazone-ethyl|herbicide|^CARFENTRAZONE|CARFENTRAZONE-ETHYL
pyraflufen-ethyl|Pyraflufen-ethyl|herbicide|^PYRAFLUFEN|
flumioxazin|Flumioxazin|herbicide|^FLUMIOXAZIN|FLUMIOXAZIN
propyzamide|Propyzamide (pronamide)|herbicide|^(PROPYZAMIDE|PRONAMIDE)|PROPYZAMIDE
bensulide|Bensulide|herbicide|^BENSULIDE|BENSULIDE
diquat|Diquat|herbicide|^DIQUAT|DIQUAT
trifluralin|Trifluralin|herbicide|^TRIFLURALIN|TRIFLURALIN
propanil|Propanil|herbicide|^PROPANIL|PROPANIL
metolachlor|Metolachlor (including S-metolachlor)|herbicide|^(S-)?METOLACHLOR|METOLACHLOR & METOLACHLOR-S
dithiopyr|Dithiopyr|herbicide|^DITHIOPYR|
fluazifop|Fluazifop|herbicide|^FLUAZIFOP|FLUAZIFOP
prometryn|Prometryn|herbicide|^PROMETRYN|PROMETRYN
dcpa|DCPA (chlorthal-dimethyl)|herbicide|^(CHLORTHAL|DCPA)|DCPA
isoxaben|Isoxaben|herbicide|^ISOXABEN|
linuron|Linuron|herbicide|^LINURON|LINURON
prodiamine|Prodiamine|herbicide|^PRODIAMINE|
aminopyralid|Aminopyralid|herbicide|^AMINOPYRALID|AMINOPYRALID
clopyralid|Clopyralid|herbicide|^CLOPYRALID|CLOPYRALID
imazapyr|Imazapyr|herbicide|^IMAZAPYR|IMAZAPYR
hexazinone|Hexazinone|herbicide|^HEXAZINONE|HEXAZINONE
sulfometuron-methyl|Sulfometuron-methyl|herbicide|^SULFOMETURON|
chlorsulfuron|Chlorsulfuron|herbicide|^CHLORSULFURON|CHLORSULFURON
aminocyclopyrachlor|Aminocyclopyrachlor|herbicide|^AMINOCYCLOPYRACHLOR|
tribenuron-methyl|Tribenuron-methyl|herbicide|^TRIBENURON|TRIBENURON METHYL
mcpa|MCPA|herbicide|^MCPA|MCPA
halosulfuron-methyl|Halosulfuron-methyl|herbicide|^HALOSULFURON|HALOSULFURON
sethoxydim|Sethoxydim|herbicide|^SETHOXYDIM|SETHOXYDIM
mesotrione|Mesotrione|herbicide|^MESOTRIONE|MESOTRIONE
tembotrione|Tembotrione|herbicide|^TEMBOTRIONE|TEMBOTRIONE
bromoxynil|Bromoxynil|herbicide|^BROMOXYNIL|BROMOXYNIL
imazamox|Imazamox|herbicide|^IMAZAMOX|IMAZAMOX
imazethapyr|Imazethapyr|herbicide|^IMAZETHAPYR|IMAZETHAPYR
diuron|Diuron|herbicide|^DIURON|DIURON
metribuzin|Metribuzin|herbicide|^METRIBUZIN|METRIBUZIN
penoxsulam|Penoxsulam|herbicide|^PENOXSULAM|PENOXSULAM
thiobencarb|Thiobencarb|herbicide|^THIOBENCARB|THIOBENCARB
2-4-db|2,4-DB|herbicide|^(2,4-DB|4-\(2,4-DB\))|2,4-DB
clomazone|Clomazone|herbicide|^CLOMAZONE|CLOMAZONE
napropamide|Napropamide|herbicide|^NAPROPAMIDE|NAPROPAMIDE
oryzalin|Oryzalin|herbicide|^ORYZALIN|ORYZALIN
eptc|EPTC|herbicide|^EPTC|EPTC
sulfentrazone|Sulfentrazone|herbicide|^SULFENTRAZONE|SULFENTRAZONE
dimethenamid|Dimethenamid-P|herbicide|^DIMETHENAMID|DIMETHENAMID & DIMETHENAMID-P
acetochlor|Acetochlor|herbicide|^ACETOCHLOR|ACETOCHLOR
picloram|Picloram|herbicide|^PICLORAM|PICLORAM
tebuthiuron|Tebuthiuron|herbicide|^TEBUTHIURON|TEBUTHIURON
fluroxypyr|Fluroxypyr|herbicide|^FLUROXYPYR|FLUROXYPYR
endothall|Endothall|herbicide|^ENDOTHALL|
fluridone|Fluridone|herbicide|^FLURIDONE|FLURIDONE
bifenthrin|Bifenthrin|insecticide|^BIFENTHRIN|BIFENTHRIN
lambda-cyhalothrin|Lambda-cyhalothrin|insecticide|^LAMBDA-CYHALOTHRIN|CYHALOTHRIN-LAMBDA
imidacloprid|Imidacloprid|insecticide|^IMIDACLOPRID|IMIDACLOPRID
abamectin|Abamectin|insecticide|^ABAMECTIN|ABAMECTIN
spinetoram|Spinetoram|insecticide|^SPINETORAM|SPINETORAM
spinosad|Spinosad|insecticide|^SPINOSAD|SPINOSYN
spirotetramat|Spirotetramat|insecticide|^SPIROTETRAMAT|SPIROTETRAMAT
fipronil|Fipronil|insecticide|^FIPRONIL|FIPRONIL
indoxacarb|Indoxacarb|insecticide|^INDOXACARB|INDOXACARB
permethrin|Permethrin|insecticide|^PERMETHRIN|PERMETHRIN
chlorantraniliprole|Chlorantraniliprole|insecticide|^CHLORANTRANILIPROLE|CHLORANTRANILIPROLE
dinotefuran|Dinotefuran|insecticide|^DINOTEFURAN|DINOTEFURAN
methoxyfenozide|Methoxyfenozide|insecticide|^METHOXYFENOZIDE|METHOXYFENOZIDE
deltamethrin|Deltamethrin|insecticide|^DELTAMETHRIN|DELTAMETHRIN
thiamethoxam|Thiamethoxam|insecticide|^THIAMETHOXAM|THIAMETHOXAM
clothianidin|Clothianidin|insecticide|^CLOTHIANIDIN|CLOTHIANIDIN
acetamiprid|Acetamiprid|insecticide|^ACETAMIPRID|ACETAMIPRID
pyriproxyfen|Pyriproxyfen|insecticide|^PYRIPROXYFEN|PYRIPROXYFEN
beta-cyfluthrin|Beta-cyfluthrin|insecticide|^BETA-CYFLUTHRIN|
cyfluthrin|Cyfluthrin|insecticide|^CYFLUTHRIN|CYFLUTHRIN
cyantraniliprole|Cyantraniliprole|insecticide|^CYANTRANILIPROLE|CYANTRANILIPROLE
pyrethrins|Pyrethrins|insecticide|^PYRETHRINS|
methomyl|Methomyl|insecticide|^METHOMYL|METHOMYL
flupyradifurone|Flupyradifurone|insecticide|^FLUPYRADIFURONE|FLUPYRADIFURONE
esfenvalerate|Esfenvalerate|insecticide|^ESFENVALERATE|ESFENVALERATE
zeta-cypermethrin|Zeta-cypermethrin|insecticide|^ZETA-CYPERMETHRIN|ZETA-CYPERMETHRIN
cypermethrin|Cypermethrin|insecticide|^CYPERMETHRIN|CYPERMETHRIN
emamectin-benzoate|Emamectin benzoate|insecticide|^EMAMECTIN|
flonicamid|Flonicamid|insecticide|^FLONICAMID|FLONICAMID
hydroprene|Hydroprene|insecticide|^HYDROPRENE|
etoxazole|Etoxazole|insecticide|^ETOXAZOLE|ETOXAZOLE
sulfoxaflor|Sulfoxaflor|insecticide|^SULFOXAFLOR|SULFOXAFLOR
acephate|Acephate|insecticide|^ACEPHATE|ACEPHATE
bifenazate|Bifenazate|insecticide|^BIFENAZATE|BIFENAZATE
chlorfenapyr|Chlorfenapyr|insecticide|^CHLORFENAPYR|
novaluron|Novaluron|insecticide|^NOVALURON|NOVALURON
malathion|Malathion|insecticide|^MALATHION|MALATHION
diflubenzuron|Diflubenzuron|insecticide|^DIFLUBENZURON|DIFLUBENZURON
fenpropathrin|Fenpropathrin|insecticide|^FENPROPATHRIN|FENPROPATHRIN
buprofezin|Buprofezin|insecticide|^BUPROFEZIN|BUPROFEZIN
dimethoate|Dimethoate|insecticide|^DIMETHOATE|DIMETHOATE
methoprene|Methoprene|insecticide|^(S-)?METHOPRENE|
naled|Naled|insecticide|^NALED|NALED
carbaryl|Carbaryl|insecticide|^CARBARYL|CARBARYL
oxamyl|Oxamyl|insecticide|^OXAMYL|OXAMYL
chlorpyrifos|Chlorpyrifos|insecticide|^CHLORPYRIFOS|CHLORPYRIFOS
diazinon|Diazinon|insecticide|^DIAZINON|DIAZINON
propargite|Propargite|insecticide|^PROPARGITE|PROPARGITE
phosmet|Phosmet|insecticide|^PHOSMET|PHOSMET
boric-acid|Boric acid|insecticide|^BORIC ACID|
bacillus-thuringiensis|Bacillus thuringiensis (Bt)|insecticide|THURINGIENSIS|BACILLUS THURINGIENSIS
sulfur|Sulfur|fungicide|^SULFUR$|SULFUR
azoxystrobin|Azoxystrobin|fungicide|^AZOXYSTROBIN|AZOXYSTROBIN
mancozeb|Mancozeb|fungicide|^MANCOZEB|MANCOZEB
copper-hydroxide|Copper hydroxide|fungicide|^COPPER HYDROXIDE|COPPER HYDROXIDE
propiconazole|Propiconazole|fungicide|^PROPICONAZOLE|PROPICONAZOLE
pyraclostrobin|Pyraclostrobin|fungicide|^PYRACLOSTROBIN|PYRACLOSTROBIN
chlorothalonil|Chlorothalonil|fungicide|^CHLOROTHALONIL|CHLOROTHALONIL
boscalid|Boscalid|fungicide|^BOSCALID|BOSCALID
cyprodinil|Cyprodinil|fungicide|^CYPRODINIL|CYPRODINIL
myclobutanil|Myclobutanil|fungicide|^MYCLOBUTANIL|MYCLOBUTANIL
tebuconazole|Tebuconazole|fungicide|^TEBUCONAZOLE|TEBUCONAZOLE
trifloxystrobin|Trifloxystrobin|fungicide|^TRIFLOXYSTROBIN|TRIFLOXYSTROBIN
thiophanate-methyl|Thiophanate-methyl|fungicide|^THIOPHANATE|THIOPHANATE-METHYL
fluopyram|Fluopyram|fungicide|^FLUOPYRAM|FLUOPYRAM
fosetyl-al|Fosetyl-Al|fungicide|^FOSETYL|FOSETYL
iprodione|Iprodione|fungicide|^IPRODIONE|IPRODIONE
captan|Captan|fungicide|^CAPTAN|CAPTAN
ziram|Ziram|fungicide|^ZIRAM|ZIRAM
diphacinone|Diphacinone|rodenticide|^DIPHACINONE|
bromethalin|Bromethalin|rodenticide|^BROMETHALIN|
cholecalciferol|Cholecalciferol|rodenticide|^CHOLECALCIFEROL|
bromadiolone|Bromadiolone|rodenticide|^BROMADIOLONE|
chlorophacinone|Chlorophacinone|rodenticide|^CHLOROPHACINONE|
strychnine|Strychnine|rodenticide|^STRYCHNINE|
difethialone|Difethialone|rodenticide|^DIFETHIALONE|
brodifacoum|Brodifacoum|rodenticide|^BRODIFACOUM|
zinc-phosphide|Zinc phosphide|rodenticide|^ZINC PHOSPHIDE|
1-3-dichloropropene|1,3-Dichloropropene (1,3-D, Telone)|fumigant|^1,3-DICHLOROPROPENE|DICHLOROPROPENE
chloropicrin|Chloropicrin|fumigant|^CHLOROPICRIN|CHLOROPICRIN
metam|Metam (metam-sodium and metam-potassium)|fumigant|^(METAM-SODIUM|POTASSIUM N-METHYLDITHIOCARBAMATE)|METAM;METAM POTASSIUM
methyl-bromide|Methyl bromide|fumigant|^METHYL BROMIDE|METHYL BROMIDE
sulfuryl-fluoride|Sulfuryl fluoride|fumigant|^SULFURYL FLUORIDE|
aluminum-phosphide|Aluminum phosphide|fumigant|^ALUMINUM PHOSPHIDE|
"""

EXISTING = {'glyphosate', '2-4-d', 'atrazine', 'dicamba', 'glufosinate', 'paraquat', 'simazine', 'triclopyr'}


def families():
    out = []
    for line in RAW.strip().splitlines():
        parts = line.split('|')
        slug, name, kind, usgs = parts[0], parts[1], parts[2], parts[-1]
        out.append({'slug': slug, 'name': name, 'kind': kind,
                    'pattern': re.compile('|'.join(parts[3:-1])),
                    'usgs': [u for u in usgs.split(';') if u]})
    return out
