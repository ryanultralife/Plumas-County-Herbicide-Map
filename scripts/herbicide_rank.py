"""Herbicide list used for watershed rankings.

The live map still uses the database classifier. Rankings use this fuller
list, which adds herbicides the shorter map rule misses. Sulfur stays a
fungicide. Petroleum and mineral oils stay adjuvants.

Salts and esters of the same active ingredient are combined in the
top-chemicals column, for example glyphosate salts as "Glyphosate and salts".
"""
from __future__ import annotations

import re

from chem_class import HERBICIDE, chem_class

# Added after reviewing every 2024 and 2025 chemical at or above about
# 1,000 lb that the map rule left unclassified. Names are CDPR chemical names.
EXTRA_HERBICIDE = re.compile(
    r"EPTC|ENDOTHALL|BROMOXYNIL|ACROLEIN|CLOMAZONE|PROMETRYN|ORTHOSULFAMURON|"
    r"CYHALOFOP|PENOXSULAM|TEBUTHIURON|BISPYRIBAC|FLORPYRAUXIFEN|MECOPROP|\bMCPP|"
    r"SODIUM CHLORATE|UREA DIHYDROGEN SULFATE|CAPRYLIC ACID|CAPRIC ACID|"
    r"BENZOBICYCLON|DICHLOBENIL|3,6-DICHLORO-O-ANISIC|ETHOFUMESATE|THIDIAZURON|"
    r"IRON HEDTA|BENEFIN|NONANOIC ACID|AMMONIUM NONANOATE|PINOXADEN|\bMSMA\b|"
    r"PYROXSULAM|QUINCLORAC|DIFLUFENZOPYR|PYRACLONIL|AMINOCYCLOPYRACHLOR|"
    r"TRIALLATE|CHLORPROPHAM|DICHLOBENIL|ASULAM|DSMA|CACODYLIC|MONURON|"
    r"FENURON|SIDURON|TERBACIL|PYRAZON|CHLORIDAZON|DESMEDIPHAM|PHENMEDIPHAM|"
    r"CYCLOATE|PEBULATE|VERNOLATE|BUTYLATE|DIALLATE|TRIALLATE|MOLINATE|"
    r"THIOBENCARB|BENSULIDE|DCPA|CHLORTHAL|NAPTALAM|DINOSEB|DNOC|"
    r"FLUMICLORAC|FLUTHIACET|CARFENTRAZONE|PYRAFLUFEN|SAFLUFENACIL|"
    r"TEMBOTRIONE|TOPRAMEZONE|ISOXAFLUTOLE|MESOTRIONE|SULCOTRIONE|"
    r"FLUROXYPYR|HALAUXIFEN|FLORASULAM|PYROXSULAM|FLUCARBAZONE|"
    r"PROPOXYCARBAZONE|THIENCARBAZONE|FORAMSULFURON|IODOSULFURON|"
    r"MESOSULFURON|NICOSULFURON|PRIMISULFURON|PROSULFURON|RIMSULFURON|"
    r"THIFENSULFURON|TRIBENURON|TRIFLOXYSULFURON|HALOSULFURON|"
    r"CHLORSULFURON|METSULFURON|SULFOMETURON|CHLORIMURON|"
    r"IMAZAPIC|IMAZAPYR|IMAZAMOX|IMAZETHAPYR|IMAZAQUIN|"
    r"CLOPYRALID|AMINOPYRALID|PICLORAM|AMINOPYRALID|"
    r"TRICLOPYR|FLUROXYPYR|QUINCLORAC|AMINOPYRALID|"
    r"SETHOXYDIM|CLETHODIM|FLUAZIFOP|QUIZALOFOP|FENOXAPROP|"
    r"CYHALOFOP|PINOXADEN|TEPRALOXYDIM|"
    r"ACETOCHLOR|ALACHLOR|METOLACHLOR|DIMETHENAMID|FLUFENACET|"
    r"PYROXASULFONE|NAPROPAMIDE|PRONAMIDE|PROPYZAMIDE|"
    r"PENDIMETHALIN|TRIFLURALIN|ETHALFLURALIN|BENEFIN|ORYZALIN|"
    r"PRODIAMINE|DITHIOPYR|INDAZIFLAM|"
    r"ATRAZINE|SIMAZINE|PROMETRYN|AMETRYN|PROPAZINE|CYANAZINE|"
    r"METRIBUZIN|HEXAZINONE|BROMACIL|TERBACIL|"
    r"DIURON|LINURON|FLUMETURON|SIDURON|TEBUTHIURON|"
    r"BENTAZON|PYRIDATE|"
    r"PARAQUAT|DIQUAT|"
    r"GLYPHOSATE|GLUFOSINATE|"
    r"2,4-D(?![A-Z])|2,4-DB|MCPA|MCPB|DICHLORPROP|MECOPROP|"
    r"DICAMBA|CLOPYRALID|"
    r"OXADIAZON|OXADIARGYL|SULFENTRAZONE|FLUMIOXAZIN|FLUMICLORAC|"
    r"OXYFLUORFEN|LACTOFEN|FOMESAFEN|ACIFLUORFEN|"
    r"CARFENTRAZONE|"
    r"FLURIDONE|FLURTAMONE|"
    r"ENDOTHALL|ACROLEIN|FLURIDONE|"
    r"NORFLURAZON|CLOMAZONE|"
    r"ISOXABEN|"
    r"DICHLOBENIL|"
    r"MSMA|DSMA|"
    r"PELARGONIC|NONANOIC|"
    r"AMITROLE|"
    r"ASULAM|"
    r"ETHOFUMESATE|"
    r"CYCLOATE|"
    r"EPTC|"
    r"BUTYLATE|"
    r"PEBULATE|"
    r"VERNOLATE|"
    r"MOLINATE|"
    r"THIOBENCARB|"
    r"PROPANIL|"
    r"BENSULIDE|"
    r"DCPA|"
    r"CHLORTHAL|"
    r"NAPTALAM|"
    r"BENZOBICYCLON|"
    r"ORTHOSULFAMURON|"
    r"BISPYRIBAC|"
    r"PENOXSULAM|"
    r"FLORPYRAUXIFEN|"
    r"HALOSULFURON|"
    r"ORTHOSULFAMURON|"
    r"PYRACLONIL|"
    r"FENQUINOTRIONE|"
    r"TOLPYRALATE|"
    r"BICYCLOPYRONE|"
    r"TEMBOTRIONE|"
    r"TOPRAMEZONE|"
    r"ISOXAFLUTOLE|"
    r"MESOTRIONE|"
    r"FLUTHIACET|"
    r"FLUMIOXAZIN|"
    r"SAFLUFENACIL|"
    r"TIAFENACIL|"
    r"EPYRIFENACIL|"
    r"TRIFLUDIMOXAZIN|"
    r"CINMETHYLIN|"
    r"TETFLUPYROLIMET|"
    r"RINSKOR|FLORPYRAUXIFEN"
)

# Reviewed and left out of the herbicide ranking: sanitizers, oils,
# insecticides, fungicides, pheromones, growth regulators, and nutrients.
REVIEWED_NOT_HERBICIDE = (
    "SODIUM HYPOCHLORITE",
    "HYDROGEN CYANAMIDE",
    "SODIUM PERCARBONATE",
    "CARBON DIOXIDE",
    "SODIUM BROMIDE",
    "SODIUM CHLORITE",
    "PROPYLENE OXIDE",
    "CHLORINE",
    "POTASSIUM LAURATE",
    "CRYOLITE",
    "MARGOSA OIL",
    "GLUTARALDEHYDE",
    "SOYBEAN OIL",
    "CANOLA OIL",
    "MALEIC HYDRAZIDE",
    "DIKEGULAC",
    "FLURPRIMIDOL",
    "NAA, ETHYL ESTER",
    "1,4-DIMETHYLNAPHTHALENE",
    "CHLORINE DIOXIDE",
    "CALCIUM HYPOCHLORITE",
)

PARENTS = (
    ("GLYPHOSATE", "Glyphosate and salts"),
    ("GLUFOSINATE", "Glufosinate and salts"),
    ("3,6-DICHLORO-O-ANISIC", "Dicamba and salts"),
    ("DICAMBA", "Dicamba and salts"),
    ("2,4-D", "2,4-D and salts"),  # matched with a boundary in canonical_chemical
    ("TRICLOPYR", "Triclopyr and salts"),
    ("CLOPYRALID", "Clopyralid and salts"),
    ("AMINOPYRALID", "Aminopyralid and salts"),
    ("IMAZAPYR", "Imazapyr and salts"),
    ("IMAZAMOX", "Imazamox and salts"),
    ("IMAZETHAPYR", "Imazethapyr and salts"),
    ("ENDOTHALL", "Endothall and salts"),
    ("BROMOXYNIL", "Bromoxynil and esters"),
    ("MCPA", "MCPA and salts"),
    ("MECOPROP", "Mecoprop and salts"),
    ("MCPP", "Mecoprop and salts"),
    ("QUINCLORAC", "Quinclorac and salts"),
    ("BISPYRIBAC", "Bispyribac and salts"),
    ("FLORPYRAUXIFEN", "Florpyrauxifen and esters"),
    ("CYHALOFOP", "Cyhalofop and esters"),
    ("DIFLUFENZOPYR", "Diflufenzopyr and salts"),
    ("AMINOCYCLOPYRACHLOR", "Aminocyclopyrachlor and salts"),
    ("PICLORAM", "Picloram and salts"),
    ("HALAUXIFEN", "Halauxifen and esters"),
)


def is_herbicide(name):
    if not name:
        return False
    upper = str(name).upper()
    if chem_class(upper) == "herbicide":
        return True
    # Do not let the extra list override a more specific non-herbicide class
    # already assigned by the map rule, except where the map rule returned other.
    if chem_class(upper) not in ("other", "unknown"):
        return False
    return bool(EXTRA_HERBICIDE.search(upper) or HERBICIDE.search(upper))


def canonical_chemical(name):
    if not name:
        return "Not reported"
    upper = str(name).upper()
    for needle, label in PARENTS:
        if needle == "2,4-D":
            if re.search(r"2,4-D(?![A-Z])", upper):
                return label
            continue
        if needle in upper:
            return label
    return str(name).strip()
