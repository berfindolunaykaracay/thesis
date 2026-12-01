#!/usr/bin/env python3
"""
Build a Journal of Materials Science (Springer Basic, numeric) reference list
as a standalone .docx from the APA-style list in Berfin_MMT_manuscript_draft_v0_2.pdf.

Springer Basic journal-article pattern:
    Surname AB, Surname CD (Year) Article title. J Abbrev Vol:first-last. https://doi.org/...
- author initials: no periods, no spaces
- article title: sentence case, terminal period
- journal: ISSN LTWA abbreviation, no periods
- volume only (issue numbers are dropped), colon, page range or article number
- DOI as full https://doi.org/ link

Numbering is kept identical to draft v0.2 so existing in-text [n] citations still
resolve. Renumbering into citation order is a separate step.
"""

from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn

REFS = [
    # 1-5: prior work of the author group
    "Donmez F, Kandemir AC, Can H (2022) Biocompatible nanocomposite production via nanoclays with diverse morphology. Int J Polym Anal Charact 27:158–179. https://doi.org/10.1080/1023666X.2022.2029998",
    "Kandemir AC, Donmez F, Can H (2024) Biocompatible organic coating fabrication via polymer/clay nanocomposites: evaluation of mechanical improvements. Polym Compos 45:2352–2366. https://doi.org/10.1002/pc.27924",
    "Kandemir AC, Donmez F, Davut K, Can H (2022) Design and fabrication of polymer micro/nano composites with two-level mechanical reinforcing procedure. Polym Compos 43:4609–4625. https://doi.org/10.1002/pc.26717",
    "Kandemir AC, Sajid A, Khan M, Rafiq T, Can H (2025) Impact of gradient nanocomposite coating design on the surface mechanical properties of soft composite substrate. Prog Org Coat 204:109228. https://doi.org/10.1016/j.porgcoat.2025.109228",
    "Ozkaraca AC, Kaynak C (2012) Contribution of nanoclays to the performance of traditional flame retardants in ABS. Polym Compos 33:420–429. https://doi.org/10.1002/pc.22165",
    # 6-
    "Abdel-Gawad AM, Ramadan AR, Flores A, Esawi AMK (2022) Fabrication of nylon 6-montmorillonite clay nanocomposites with enhanced structural and mechanical properties by solution compounding. Polymers 14:4471. https://doi.org/10.3390/polym14214471",
    "Abhisha VS, Augustine A, Joseph J, Thomas SP, Stephen R (2020) Effect of halloysite nanotubes and organically modified bentonite clay hybrid filler system on the properties of natural rubber. J Elastomers Plast 52:432–452. https://doi.org/10.1177/0095244319865573",
    "Akbari B, Bagheri R (2007) Deformation mechanism of epoxy/clay nanocomposite. Eur Polym J 43:782–788. https://doi.org/10.1016/j.eurpolymj.2006.11.028",
    "Akbarzadeh M, Gorji T, Tayouri MI, Estaji S, Akbari H, Ahmadi Z, Dawi EA, Khonakdar HA (2024) Machine learning-driven optimization and prediction of poly(lactic acid)/poly(butylene-adipate-co-terephthalate)/clay blend nanocomposites in structure–property relationships: a combination of experimental and computational techniques. Polym Eng Sci. https://doi.org/10.1002/pen.27054",
    "Alamri H, Low IM (2012) Effect of water absorption on the mechanical properties of nano-filler reinforced epoxy nanocomposites. Mater Des 42:214–222. https://doi.org/10.1016/j.matdes.2012.05.060",
    "Ali Y, Al-Qadhi M, Merah N, Rafiq A (2015) Influence of degassing and nanoclay loading on physical and flexural properties of epoxy. Defect Diffus Forum 365:237–243. https://doi.org/10.4028/www.scientific.net/DDF.365.237",
    "Al-Qadhi M, Merah N (2015) Mechanical and physical properties of polymer-based nanocomposites containing different types of clay. Polym Compos 36:1998–2007. https://doi.org/10.1002/pc.23109",
    "Al-Qadhi M, Merah N, Gasem ZM (2013) Mechanical properties and water uptake of epoxy-clay nanocomposites containing different clay loadings. J Mater Sci 48:3798–3804. https://doi.org/10.1007/s10853-013-7180-5",
    "Al-Qadhi M, Merah N, Gasem ZM, Abu-Dheir N, Aleem BJA (2014) Effect of water and crude oil on mechanical and thermal properties of epoxy-clay nanocomposites. Polym Compos 35:318–326. https://doi.org/10.1002/pc.22664",
    "Amendola E (2012) Epoxy nanocomposites based on silylated montmorillonite: effect of the coupling agents structure on the mechanical properties. Open Macromol J 6:33–36. https://doi.org/10.2174/1874343901206010033",
    "Aradhya R, Renukappa NM (2020) Mechanical and tribological properties of epoxy nano composites for high voltage applications. In: Nanorods and nanocomposites. IntechOpen, London. https://doi.org/10.5772/intechopen.88236",
    "Arjmandi R, Hassan A, Eichhorn SJ, Mohamad Haafiz MK, Zakaria Z, Tanjung FA (2015) Enhanced ductility and tensile properties of hybrid montmorillonite/cellulose nanowhiskers reinforced polylactic acid nanocomposites. J Mater Sci 50:3118–3130. https://doi.org/10.1007/s10853-015-8873-8",
    "Azeez AA, Rhee KY, Park SJ, Hui D (2013) Epoxy clay nanocomposites—processing, properties and applications: a review. Compos Part B Eng 45:308–320. https://doi.org/10.1016/j.compositesb.2012.04.012",
    "Basturk SB, Erbas SC (2018) Mechanical and thermo-mechanical properties of nanoclay/epoxy composites: synergistic effects of silanization and surfactant application. Mater Res Express 5:095017. https://doi.org/10.1088/2053-1591/aad60c",
    "Bayar S, Delale F, Liaw BM (2014) Effect of temperature on mechanical properties of nanoclay reinforced polymeric nanocomposites—part I: experimental results. J Aerosp Eng 27:491–504. https://doi.org/10.1061/(ASCE)AS.1943-5525.0000388",
    "Bhatnagar A (2006) Lightweight ballistic composites: military and law-enforcement applications. Woodhead Publishing, Cambridge",
    "Bindu Sharmila TK, Ayswarya EP, Abraham BT, Sabura Begum PM, Thachil ET (2014) Fabrication of partially exfoliated and disordered intercalated cloisite epoxy nanocomposites via in situ polymerization: mechanical, dynamic mechanical, thermal and barrier properties. Appl Clay Sci 102:220–230. https://doi.org/10.1016/j.clay.2014.09.043",
    "Buehler MJ (2024) Accelerating scientific discovery with generative knowledge extraction, graph-based representation, and multimodal intelligent graph reasoning. arXiv preprint arXiv:2403.11996. https://doi.org/10.48550/arXiv.2403.11996",
    "Carli LN, Crespo JS, Mauler RS (2011) PHBV nanocomposites based on organomodified montmorillonite and halloysite: the effect of clay type on the morphology and thermal and mechanical properties. Compos Part A Appl Sci Manuf 42:1601–1608. https://doi.org/10.1016/j.compositesa.2011.07.007",
    "Cerit A, Marti ME, Soydal U, Kocaman S, Ahmetli G (2016) Effect of modification with various epoxide compounds on mechanical, thermal, and coating properties of epoxy resin. Int J Polym Sci 2016:4968365. https://doi.org/10.1155/2016/4968365",
    "Chafidz A, Tamzysi C, Kistriyani L, Kusumaningtyas RD, Hartanto D (2019) Mechanical properties of PP/clay nanocomposites prepared from masterbatch: effect of nanoclay loadings and re-processing. Key Eng Mater 805:59–64. https://doi.org/10.4028/www.scientific.net/KEM.805.59",
    "Chan ML, Lau KT, Wong TT, Ho MP, Hui D (2011) Mechanism of reinforcement in a nanoclay/polymer composite. Compos Part B Eng 42:1708–1712. https://doi.org/10.1016/j.compositesb.2011.03.011",
    "Chee SS, Jawaid M (2019) The effect of bi-functionalized MMT on morphology, thermal stability, dynamic mechanical, and tensile properties of epoxy/organoclay nanocomposites. Polymers 11:2012. https://doi.org/10.3390/polym11122012",
    "Chinnapandi M, Sharma AP, Ashok Kumar Reddy B, Velmurugan R (2024) Mechanical and thermal properties of glass fiber reinforced polymer-clay nanocomposites. J Phys Conf Ser 2817:012020. https://doi.org/10.1088/1742-6596/2817/1/012020",
    "Cho JW, Paul DR (2001) Nylon 6 nanocomposites by melt compounding. Polymer 42:1083–1094. https://doi.org/10.1016/S0032-3861(00)00380-3",
    "Lee DC, Jang LW (1996) Preparation and characterization of PMMA-clay hybrid composite by emulsion polymerization. J Appl Polym Sci 61:1117–1122. https://doi.org/10.1002/(SICI)1097-4628(19960815)61:7<1117::AID-APP7>3.0.CO;2-P",
    "Daniel IM, Miyagawa H, Gdoutos EE, Luo JJ (2003) Processing and characterization of epoxy/clay nanocomposites. Exp Mech 43:348–354. https://doi.org/10.1007/BF02410534",
    "Dantas de Oliveira A, Augusto Gonçalves Beatrice C (2019) Polymer nanocomposites with different types of nanofiller. In: Nanocomposites—recent evolutions. IntechOpen, London. https://doi.org/10.5772/intechopen.81329",
    "de Menezes LR, da Silva EO (2016) The use of montmorillonite clays as reinforcing fillers for dental adhesives. Mater Res 19:236–242. https://doi.org/10.1590/1980-5373-MR-2015-0375",
    "Domun N, Hadavinia H, Zhang T, Sainsbury T, Liaghat GH, Vahid S (2015) Improving the fracture toughness and the strength of epoxy using nanomaterials—a review of the current status. Nanoscale 7:10294–10329. https://doi.org/10.1039/c5nr01354b",
    "Dua M, Mertiny P (2021) Comparison of the elastic modulus of elastomer clay nanocomposites predicted by various mechanical models. In: Proceedings of the Canadian Society for Mechanical Engineering international congress (CSME 2021). https://doi.org/10.32393/CSME.2021.174",
    "Ebadi-Dehaghani H, Khonakdar HA, Barikani M, Jafari SH (2015) Experimental and theoretical analyses of mechanical properties of PP/PLA/clay nanocomposites. Compos Part B Eng 69:133–144. https://doi.org/10.1016/j.compositesb.2014.09.006",
    "Ebrahimi Jahromi A, Ebrahimi Jahromi HR, Hemmati F, Saeb MR, Goodarzi V, Formela K (2016) Morphology and mechanical properties of polyamide/clay nanocomposites toughened with NBR/NBR-g-GMA: a comparative study. Compos Part B Eng 90:478–484. https://doi.org/10.1016/j.compositesb.2015.12.042",
    "Moftakharian Esfahani J, Esfandeh M, Sabet AR (2012) Effect of nanoclay on quasi static perforation of thin-walled polymer composites laminates. Polym Polym Compos 20:737–748. https://doi.org/10.1177/096739111202000809",
    "Encalada-Alayola JJ, Veranes-Pantoja Y, Uribe-Calderón JA, Cauich-Rodríguez JV, Cervantes-Uc JM (2020) Effect of type and concentration of nanoclay on the mechanical and physicochemical properties of bis-GMA/TTEGDMA dental resins. Polymers 12:601. https://doi.org/10.3390/polym12030601",
    "Esmizadeh E, Naderi G, Arezoomand S, Mazinani S (2018) Fabrication and characterization properties of polypropylene/polycarbonate/clay nanocomposites prepared with twin-screw extruder. Sci Eng Compos Mater 25:31–39. https://doi.org/10.1515/secm-2015-0406",
    "Esteves M, Ramalho A, Ferreira JAM, Nobre JP (2013) Tribological and mechanical behaviour of epoxy/nanoclay composites. Tribol Lett 52:1–10. https://doi.org/10.1007/s11249-013-0174-2",
    "Fakhreddini-Najafabadi S, Torabi M, Taheri-Behrooz F (2021) An investigation on the effects of synthesis on the mechanical properties of nanoclay/epoxy. J Mater Res Technol 15:5375–5395. https://doi.org/10.1016/j.jmrt.2021.10.129",
    "Fornes TD, Hunter DL, Paul DR (2004) Nylon-6 nanocomposites from alkylammonium-modified clay: the role of alkyl tails on exfoliation. Macromolecules 37:1793–1798. https://doi.org/10.1021/ma0305481",
    "Firdosh S, Narasimha Murthy HN, Angadi G, Raghavendra N (2018) Investigation of water absorption characteristics of nano-gelcoat for marine application. Prog Org Coat 114:173–187. https://doi.org/10.1016/j.porgcoat.2017.10.004",
    "Fornes TD, Hunter DL, Paul DR (2004) Effect of sodium montmorillonite source on nylon 6/clay nanocomposites. Polymer 45:2321–2331. https://doi.org/10.1016/j.polymer.2004.01.061",
    "Fornes TD, Yoon PJ, Keskkula H, Paul DR (2001) Nylon 6 nanocomposites: the effect of matrix molecular weight. Polymer 42:9929–9940. https://doi.org/10.1016/S0032-3861(01)00552-3",
    "Gabr MH, Uzawa K (2018) Mechanical, thermal, and interfacial shear properties of polyamide/nanoclay nanocomposites: study the effect of nanoclay on the micromechanism of fracture. J Thermoplast Compos Mater 31:447–464. https://doi.org/10.1177/0892705717705692",
    "Ghafarloo S, Kokabi M (2010) Mechanical properties of epoxy clay nanocomposites. Adv Mater Res 123–125:145–148. https://doi.org/10.4028/www.scientific.net/AMR.123-125.145",
    "González TV, Salazar CG, de La Rosa JR, González V (2008) Nylon 6/organoclay nanocomposites by extrusion. J Appl Polym Sci 108:2923–2933. https://doi.org/10.1002/app.27307",
    "Gyoo PM, Venkataramani S, Kim SC (2006) Morphology, thermal, and mechanical properties of polyamide 66/clay nanocomposites with epoxy-modified organoclay. J Appl Polym Sci 101:1711–1722. https://doi.org/10.1002/app.23339",
    "Hamim SU, Singh RP (2014) Effect of hygrothermal aging on the mechanical properties of fluorinated and nonfluorinated clay-epoxy nanocomposites. Int Sch Res Notices 2014:489453. https://doi.org/10.1155/2014/489453",
    "Harshita PN, Rathore DK, Prusty RK, Ray BC (2018) Extrapolation of mechanical strengthening effect in nanoclay/epoxy nanocomposites to elevated temperature environments. Trans Indian Inst Met 71:2015–2024. https://doi.org/10.1007/s12666-018-1334-8",
    "Heydari-Meybodi M, Saber-Samandari S, Sadighi M (2015) A new approach for prediction of elastic modulus of polymer/nanoclay composites by considering interfacial debonding: experimental and numerical investigations. Compos Sci Technol 117:379–385. https://doi.org/10.1016/j.compscitech.2015.07.014",
    "Heydari-Meybodi M, Saber-Samandari S, Sadighi M (2016) 3D multiscale modeling to predict the elastic modulus of polymer/nanoclay composites considering realistic interphase property. Compos Interfaces 23:641–661. https://doi.org/10.1080/09276440.2016.1166742",
    "Huang J, Uhrig M, Weber U, Schmauder S (2015) Numerical simulation of mechanical properties of nano particle modified polyamide 6 via RVE modeling. J Mater Sci Chem Eng 3:95–102. https://doi.org/10.4236/msce.2015.31014",
    "Hussain F, Hojjati M, Okamoto M, Gorga RE (2006) Polymer-matrix nanocomposites, processing, manufacturing, and application: an overview. J Compos Mater 40:1511–1575. https://doi.org/10.1177/0021998306067321",
    "Jamsheed M, Rashid FM, Velmurugan R (2025) An experimental investigation on the effect of montmorillonite nanoclay on the mechanical properties of Ti6Al4V titanium-based carbon fiber/epoxy laminates. Polym Compos 46:12296–12324. https://doi.org/10.1002/pc.29745",
    "Jeyakumar R, Sampath PS, Ramamoorthi R, Ramakrishnan T (2017) Structural, morphological and mechanical behaviour of glass fibre reinforced epoxy nanoclay composites. Int J Adv Manuf Technol 93:527–535. https://doi.org/10.1007/s00170-017-0565-x",
    "Jia X, Zheng J, Lin S, Li W, Cai Q, Sui G, Yang X (2015) Highly moisture-resistant epoxy composites: an approach based on liquid nano-reinforcement containing well-dispersed activated montmorillonite. RSC Adv 5:44853–44864. https://doi.org/10.1039/c5ra06397c",
    "Jo C, Naguib HE (2007) Processing, characterization, and modeling of polymer/clay nanocomposite foams. J Phys Conf Ser 61:861–868. https://doi.org/10.1088/1742-6596/61/1/172",
    "Jumahat A, Amir WW, Soutis C, Kasolang S (2014) Flexural response of nanoclay-modified epoxy polymers. Mater Res Innov 18:S6-280–S6-285. https://doi.org/10.1179/1432891714Z.0000000001021",
    "Jumahat A, Soutis C, Jones FR, Hodzic A (2012) Compressive behaviour of nanoclay modified aerospace grade epoxy polymer. Plast Rubber Compos 41:225–232. https://doi.org/10.1179/1743289811Y.0000000028",
    "Jumahat A, Soutis C, Mahmud J, Ahmad N (2012) Compressive properties of nanoclay/epoxy nanocomposites. Procedia Eng 41:1607–1613. https://doi.org/10.1016/j.proeng.2012.07.357",
    "Kassa A, Benhamida A, Kaci M, Bruzaud S (2020) Effects of montmorillonite, sepiolite, and halloysite clays on the morphology and properties of polycaprolactone bionanocomposites. Polym Polym Compos 28:338–347. https://doi.org/10.1177/0967391119877040",
    "Kornmann X, Berglund LA, Sterte J, Giannelis EP (1998) Nanocomposites based on montmorillonite and unsaturated polyester. Polym Eng Sci 38:1351–1358. https://doi.org/10.1002/pen.10305",
    "Kowshik S, Shettar M, Rangaswamy N, Chate G, Somdee P (2022) Effect of nanoclay on mechanical, flammability, and water absorption properties of glass fiber-epoxy composite. Cogent Eng 9:2069070. https://doi.org/10.1080/23311916.2022.2069070",
    "Kumar MA, Reddy KH, Reddy YVM, Reddy GR, Naidu SV (2010) Improvement of tensile and flexural properties in epoxy/clay nanocomposites reinforced with weave glass fiber reel. Int J Polym Mater Polym Biomater 59:854–862. https://doi.org/10.1080/00914037.2010.504144",
    "Kusmono, Arifin Mohd Ishak Z (2013) Effect of clay addition on mechanical properties of unsaturated polyester/glass fiber composites. Int J Polym Sci 2013:797109. https://doi.org/10.1155/2013/797109",
    "Lam CK, Lau KT (2009) Optimization effect of micro hardness by nanoclay clusters in nanoclay/epoxy composites. J Thermoplast Compos Mater 22:213–225. https://doi.org/10.1177/0892705708091856",
    "Lepoittevin B, Pantoustier N, Devalckenaere M, Alexandre M, Kubies D, Calberg C, Jérôme R, Dubois P (2002) Poly(ε-caprolactone)/clay nanocomposites by in-situ intercalative polymerization catalyzed by dibutyltin dimethoxide. Macromolecules 35:8385–8390. https://doi.org/10.1021/ma020300w",
    "Li X, Zhan Z, Peng G, Wang W (2011) A new method for preparing completely exfoliated epoxy/clay nanocomposites: nano-disassembling method. Polym Bull 67:719–727. https://doi.org/10.1007/s00289-011-0496-x",
    "Liu X, Wu Q, Berglund LA, Fan J, Qi Z (2001) Polyamide 6-clay nanocomposites/polypropylene-grafted-maleic anhydride alloys. Polymer 42:8235–8239. https://doi.org/10.1016/S0032-3861(01)00307-X",
    "Luo JJ, Daniel IM (2003) Characterization and modeling of mechanical behavior of polymer/clay nanocomposites. Compos Sci Technol 63:1607–1616. https://doi.org/10.1016/S0266-3538(03)00060-5",
    "Maksimov RD, Plume E (2012) Elastic properties of a polyurethane/montmorillonite nanocomposite. Mech Compos Mater 48:487–498. https://doi.org/10.1007/s11029-012-9294-2",
    "Maleki Moghadam R, Saber-Samandari S, Hosseini SA (2016) On the tensile behavior of clay-epoxy nanocomposite considering interphase debonding damage via mixed-mode cohesive zone material. Compos Part B Eng 89:303–315. https://doi.org/10.1016/j.compositesb.2015.11.043",
    "Manfredi LB, de Santis H, Vázquez A (2008) Influence of the addition of montmorillonite to the matrix of unidirectional glass fibre/epoxy composites on their mechanical and water absorption properties. Compos Part A Appl Sci Manuf 39:1726–1731. https://doi.org/10.1016/j.compositesa.2008.07.016",
    "Manias E, Touny A, Wu L, Strawhecker K, Lu B, Chung TC (2001) Polypropylene/montmorillonite nanocomposites. Review of the synthetic routes and materials properties. Chem Mater 13:3516–3523. https://doi.org/10.1021/cm0110627",
    "Marras SI, Zuburtikudis I, Panayiotou C (2007) Nanostructure vs. microstructure: morphological and thermomechanical characterization of poly(l-lactic acid)/layered silicate hybrids. Eur Polym J 43:2191–2206. https://doi.org/10.1016/j.eurpolymj.2007.03.013",
    "Masenelli-Varlot K, Reynaud E, Vigier G, Varlet J (2002) Mechanical properties of clay-reinforced polyamide. J Polym Sci Part B Polym Phys 40:272–283. https://doi.org/10.1002/polb.10088",
    "Mat Yazik MH, Sultan MTH, Shah AUM, Jawaid M, Mazlan N (2020) Effect of nanoclay content on the thermal, mechanical and shape memory properties of epoxy nanocomposites. Polym Bull 77:5913–5931. https://doi.org/10.1007/s00289-019-03049-7",
    "Merah N, Mohamed O (2019) Nanoclay and water uptake effects on mechanical properties of unsaturated polyester. J Nanomater 2019:8130419. https://doi.org/10.1155/2019/8130419",
    "Merijs Meri R, Zicans J, Maksimovs R, Ivanova T, Kalnins M, Berzina R, Japins G (2014) Elasticity and long-term behavior of recycled polyethylene terephthalate (rPET)/montmorillonite (MMT) composites. Compos Struct 111:453–458. https://doi.org/10.1016/j.compstruct.2014.01.017",
    "Merzah ZF, Fakhry S, Allami TG, Yuhana NY, Alamiery A (2022) Enhancement of the properties of hybridizing epoxy and nanoclay for mechanical, industrial, and biomedical applications. Polymers 14:526. https://doi.org/10.3390/polym14030526",
    "Moghri M, Shamaee H, Shahrajabian H, Ghannadzadeh A (2015) The effect of different parameters on mechanical properties of PA-6/clay nanocomposite through genetic algorithm and response surface methods. Int Nano Lett 5:133–140. https://doi.org/10.1007/s40089-015-0146-7",
    "Mohan TP, Kumar MR, Velmurugan R (2006) Thermal, mechanical and vibration characteristics of epoxy-clay nanocomposites. J Mater Sci 41:5915–5925. https://doi.org/10.1007/s10853-006-0278-2",
    "Mohsenzadeh R (2021) Experimental studies on mechanical properties and toughening mechanisms of PA6/zeolite nanocomposites. Proc Inst Mech Eng Part C J Mech Eng Sci 235:7233–7240. https://doi.org/10.1177/09544062211005798",
    "Morits M, Verho T, Sorvari J, Liljeström V, Kostiainen MA, Gröschel AH, Ikkala O (2017) Toughness and fracture properties in nacre-mimetic clay/polymer nanocomposites. Adv Funct Mater 27:1605378. https://doi.org/10.1002/adfm.201605378",
    "Müller K, Bugnicourt E, Latorre M, Jorda M, Sanz YE, Lagaron JM, Miesbauer O, Bianchin A, Hankin S, Bölz U, Pérez G, Jesdinszki M, Lindner M, Scheuerer Z, Castelló S, Schmid M (2017) Review on the processing and properties of polymer nanocomposites and nanocoatings and their applications in the packaging, automotive and solar energy fields. Nanomaterials 7:74. https://doi.org/10.3390/nano7040074",
    "Nakhaei MR, Mostafapour A, Naderi G (2017) Optimization of mechanical properties of PP/EPDM/clay nanocomposite fabricated by friction stir processing with response surface methodology and neural networks. Polym Compos 38:E421–E432. https://doi.org/10.1002/pc.23942",
    "Naveau E, Dominkovics Z, Detrembleur C, Jérôme C, Hári J, Renner K, Alexandre M, Pukánszky B (2011) Effect of clay modification on the structure and mechanical properties of polyamide-6 nanocomposites. Eur Polym J 47:5–15. https://doi.org/10.1016/j.eurpolymj.2010.10.031",
    "Nguyen TA, Pham TMH, Dang TH, Do TH, Nguyen QT (2020) Study on mechanical properties and fire resistance of epoxy nanocomposite reinforced with environmentally friendly additive: nanoclay I.30E. J Chem 2020:3460645. https://doi.org/10.1155/2020/3460645",
    "Nordin A, Baosheng R, Noda J, Goda K (2009) Effect of nanoclay loading on mechanical properties of nanocomposites. In: Proceedings of the 17th international conference on composite materials (ICCM-17), Edinburgh",
    "Okada A, Usuki A (1995) The chemistry of polymer-clay hybrids. Mater Sci Eng C 3:109–115. https://doi.org/10.1016/0928-4931(95)00110-7",
    "Okada A, Usuki A (2006) Twenty years of polymer-clay nanocomposites. Macromol Mater Eng 291:1449–1476. https://doi.org/10.1002/mame.200600260",
    "Olad A (2011) Polymer/clay nanocomposites. In: Advances in diverse industrial applications of nanocomposites. InTech, Rijeka. https://doi.org/10.5772/14464",
    "Örçen G, Bayram D (2024) Effect of nanoclay on the mechanical and thermal properties of glass fiber-reinforced epoxy composites. J Mater Sci 59:3467–3487. https://doi.org/10.1007/s10853-024-09387-w",
    "Ozsoy I, Demirkol A, Mimaroglu A, Unal H, Demir Z (2015) The influence of micro- and nano-filler content on the mechanical properties of epoxy composites. Stroj Vestn J Mech Eng 61:601–609. https://doi.org/10.5545/sv-jme.2015.2632",
    "Pérez MA, Rivas BL, Rodríguez M, Maldonado Á, Venegas C (2010) Polypropylene/clay nanocomposites: synthesis and characterization. J Chil Chem Soc 55:440–444. https://doi.org/10.4067/S0717-97072010000400006",
    "Plummer CJG, Rodlert M, Bucaille JL, Grünbauer HJM, Månson JAE (2005) Correlating the rheological and mechanical response of polyurethane nanocomposites containing hyperbranched polymers. Polymer 46:6543–6553. https://doi.org/10.1016/j.polymer.2005.05.006",
    "Gupta B, Lacrampe MF, Krawczak P (2006) Polyamide-6/clay nanocomposites: a critical review. Polym Polym Compos 14:13–38. https://doi.org/10.1177/096739110601400102",
    "Rehman SU, Javaid S, Shahid M, Gul IH, Rashid B, Szczepanski CR, Naveed M, Curley SJ (2022) Polystyrene-sepiolite clay nanocomposites with enhanced mechanical and thermal properties. Polymers 14:3576. https://doi.org/10.3390/polym14173576",
    "Quaresimin M, Salviato M, Zappalorto M (2012) Fracture and interlaminar properties of clay-modified epoxies and their glass reinforced laminates. Eng Fract Mech 81:80–93. https://doi.org/10.1016/j.engfracmech.2011.10.004",
    "Ranade A, D’Souza NA, Gnade B, Dharia A (2003) Nylon-6 and montmorillonite-layered silicate (MLS) nanocomposites. J Plast Film Sheeting 19:271–285. https://doi.org/10.1177/8756087903042810",
    "Rao YQ, Pochan JM (2007) Mechanics of polymer-clay nanocomposites. Macromolecules 40:290–296. https://doi.org/10.1021/ma061445w",
    "Rashmi, Renukappa NM, Suresha B, Devarajaiah RM, Shivakumar KN (2011) Dry sliding wear behaviour of organo-modified montmorillonite filled epoxy nanocomposites using Taguchi’s techniques. Mater Des 32:4528–4536. https://doi.org/10.1016/j.matdes.2011.03.028",
    "Ratna D, Manoj NR, Varley R, Singh Raman RK, Simon GP (2003) Clay-reinforced epoxy nanocomposites. Polym Int 52:1403–1407. https://doi.org/10.1002/pi.1166",
    "Rauschendorfer JE, Thien KM, Denz M, Köster S, Ehlers F, Vana P (2021) Tuning the mechanical properties of poly(methyl acrylate) via surface-functionalized montmorillonite nanosheets. Macromol Mater Eng 306:2000595. https://doi.org/10.1002/mame.202000595",
    "Ravichandran G, Rathnakar G, Santhosh N, Chennakeshava R, Hashmi MA (2019) Enhancement of mechanical properties of epoxy/halloysite nanotube (HNT) nanocomposites. SN Appl Sci 1:296. https://doi.org/10.1007/s42452-019-0323-9",
    "Ray SS (2014) Recent trends and future outlooks in the field of clay-containing polymer nanocomposites. Macromol Chem Phys 215:1162–1179. https://doi.org/10.1002/macp.201400069",
    "Rull N, Ollier RP, Francucci G, Rodriguez ES, Alvarez VA (2015) Effect of the addition of nanoclays on the water absorption and mechanical properties of glass fiber/UP resin composites. J Compos Mater 49:1629–1637. https://doi.org/10.1177/0021998314538869",
    "Saikia P (2020) Clay nanostructures for biomedical applications. In: Two-dimensional nanostructures for biomedical technology: a bridge between material science and bioengineering. Elsevier, Amsterdam, pp 137–172. https://doi.org/10.1016/B978-0-12-817650-4.00005-X",
    "Scocchi G, Posocco P, Handgraaf JW, Fraaije JGEM, Fermeglia M, Pricl S (2009) A complete multiscale modelling approach for polymer-clay nanocomposites. Chem Eur J 15:7586–7592. https://doi.org/10.1002/chem.200900995",
    "Shanti Kiran Z, Suresh Babu V, Soma Sekhar KVL, Muvvala P, Kameswara Reddy M, Gugulothu S (2021) Tensile and flexural characteristics of an epoxy-glass composite reinforced with Cloisite 15A nanoclay. Iran Polym J 30:831–841. https://doi.org/10.1007/s13726-021-00934-9",
    "Sharma AP, Purusothaman M, Mohan TP, Kanny K, Velmurugan R (2024) Mechanical behavior of GFRP-polymer sandwich composites with montmorillonite nanoclay. J Phys Conf Ser 2817:012017. https://doi.org/10.1088/1742-6596/2817/1/012017",
    "Shen L, Tjiu WC, Liu T (2005) Nanoindentation and morphological studies on injection-molded nylon-6 nanocomposites. Polymer 46:11969–11977. https://doi.org/10.1016/j.polymer.2005.10.006",
    "Shettar M, Kini UA, Sharma S, Hiremath P, Gowrishankar GCG (2020) Hygrothermal chamber aging effect on mechanical behavior and morphology of glass fiber-epoxy-nanoclay composites. Mater Res Express 7:015318. https://doi.org/10.1088/2053-1591/ab6405",
    "Shettar M, Kowshik CSS, Manjunath M, Hiremath P (2020) Experimental investigation on mechanical and wear properties of nanoclay-epoxy composites. J Mater Res Technol 9:9108–9116. https://doi.org/10.1016/j.jmrt.2020.06.058",
    "Shettar M, Kowshik S, Gowrishankar, Hiremath P, Sharma S (2022) Water sorption-desorption-resorption effects on mechanical properties of epoxy-nanoclay nanocomposites. Int J Automot Mech Eng 19:9478–9486. https://doi.org/10.15282/ijame.19.1.2022.11.0730",
    "Shou ZJ, Le HR, Qu SY, Rothwell RA, Mackay RE (2012) Fabrication and mechanical properties of chitosan-montmorillonite nano-composite. Key Eng Mater 512–515:1746–1750. https://doi.org/10.4028/www.scientific.net/KEM.512-515.1746",
    "Silani M, Ziaei-Rad S, Esfahanian M, Tan VBC (2012) On the experimental and numerical investigation of clay/epoxy nanocomposites. Compos Struct 94:3142–3148. https://doi.org/10.1016/j.compstruct.2012.04.033",
    "Sinha Ray S, Okamoto M (2003) Polymer/layered silicate nanocomposites: a review from preparation to processing. Prog Polym Sci 28:1539–1641. https://doi.org/10.1016/j.progpolymsci.2003.08.002",
    "Stojšic J, Raos P, Kalendova A (2016) A study of structure and tensile properties of polyamide 12/clay nanocomposites. Polym Compos 37:684–691. https://doi.org/10.1002/pc.23225",
    "Stojšić J, Raos P, Milinović A, Damjanović D (2022) A study of the flexural properties of PA12/clay nanocomposites. Polymers 14:434. https://doi.org/10.3390/polym14030434",
    "Su L, Fang C, Luo H (2024) Functionalized montmorillonite/epoxy resin nanocomposites with enhanced thermal and mechanical properties. RSC Adv 14:31251–31258. https://doi.org/10.1039/d4ra03125c",
    "Sur GS, Sun HL, Lyu SG, Mark JE (2001) Synthesis, structure, mechanical properties, and thermal stability of some polysulfone/organoclay nanocomposites. Polymer 42:9783–9789. https://doi.org/10.1016/S0032-3861(01)00527-4",
    "Tarapow JA, Bernai CR, Alvarez VA (2009) Mechanical properties of polypropylene/clay nanocomposites: effect of clay content, polymer/clay compatibility, and processing conditions. J Appl Polym Sci 111:768–778. https://doi.org/10.1002/app.29066",
    "Tcherbi-Narteh A, Hosur M, Jeelani S (2016) Effects of different montmorillonite nanoclay loading on cure behavior and properties of diglycidyl ether of bisphenol A epoxy. J Nanomater 2016:3840348. https://doi.org/10.1155/2016/3840348",
    "Voicu RC, Gologanu M, Tibeica C, Santiago-Calvo M, Asensio M, Cañibano E, Nedelcu O, Sandu T (2024) Prediction of mechanical properties of nano-clay-based biopolymeric composites. Nanomaterials 14:1403. https://doi.org/10.3390/nano14171403",
    "Wang HW, Dong RX, Liu CL, Chang HY (2007) Effect of clay on properties of polyimide-clay nanocomposites. J Appl Polym Sci 104:318–324. https://doi.org/10.1002/app.25740",
    "Wang HW, Ji HW, Shao WQ, Miao H (2011) Finite element modeling for particle-reinforced polymer composites for wind energy application. Adv Mater Res 189–193:2177–2180. https://doi.org/10.4028/www.scientific.net/AMR.189-193.2177",
    "Wang K, Ahzi S, Matadi Boumbimba R, Bahlouli N, Addiego F, Rémond Y (2013) Micromechanical modeling of the elastic behavior of polypropylene based organoclay nanocomposites under a wide range of temperatures and strain rates/frequencies. Mech Mater 64:56–68. https://doi.org/10.1016/j.mechmat.2013.04.009",
    "Wang K, Wang L, Wu J, Chen L, He C (2005) Preparation of highly exfoliated epoxy/clay nanocomposites by “slurry compounding”: process and mechanisms. Langmuir 21:3613–3618. https://doi.org/10.1021/la047709u",
    "Weon JI (2009) Mechanical and thermal behavior of polyamide-6/clay nanocomposite using continuum-based micromechanical modeling. Macromol Res 17:797–806. https://doi.org/10.1007/BF03218617",
    "Wetzel B, Rosso P, Haupert F, Friedrich K (2006) Epoxy nanocomposites—fracture and toughening mechanisms. Eng Fract Mech 73:2375–2398. https://doi.org/10.1016/j.engfracmech.2006.05.018",
    "Wilkinson AN, Man Z, Stanford JL, Matikainen P, Clemens ML, Lees GC, Liauw CM (2007) Tensile properties of melt intercalated polyamide 6—montmorillonite nanocomposites. Compos Sci Technol 67:3360–3368. https://doi.org/10.1016/j.compscitech.2007.03.024",
    "Wolf C, Angellier-Coussy H, Gontard N, Doghieri F, Guillard V (2018) How the shape of fillers affects the barrier properties of polymer/non-porous particles nanocomposites: a review. J Membr Sci 556:393–418. https://doi.org/10.1016/j.memsci.2018.03.085",
    "Xie S, Zhang S, Zhao B, Qin H, Wang F, Yang M (2005) Tensile fracture morphologies of nylon-6/montmorillonite nanocomposites. Polym Int 54:1673–1680. https://doi.org/10.1002/pi.1901",
    "Yasmin A, Luo JJ, Abot JL, Daniel IM (2006) Mechanical and thermal behavior of clay/epoxy nanocomposites. Compos Sci Technol 66:2415–2422. https://doi.org/10.1016/j.compscitech.2006.03.011",
    "Zainuddin S, Hosur MV, Zhou Y, Narteh AT, Kumar A, Jeelani S (2010) Experimental and numerical investigations on flexural and thermal properties of nanoclay-epoxy nanocomposites. Mater Sci Eng A 527:7920–7926. https://doi.org/10.1016/j.msea.2010.08.078",
    "Zaïri F, Gloaguen JM, Naït-Abdelaziz M, Mesbah A, Lefebvre JM (2011) Study of the effect of size and clay structural parameters on the yield and post-yield response of polymer/clay nanocomposites via a multiscale micromechanical modelling. Acta Mater 59:3851–3863. https://doi.org/10.1016/j.actamat.2011.03.009",
    "Zaman HU, Hun PD, Khan RA, Yoon KB (2014) Polypropylene/clay nanocomposites: effect of compatibilizers on the morphology, mechanical properties and crystallization behaviors. J Thermoplast Compos Mater 27:338–349. https://doi.org/10.1177/0892705712446017",
    "Zanetti M, Camino G, Canavese D, Morgan AB, Lamelas FJ, Wilkie CA (2002) Fire retardant halogen-antimony-clay synergism in polypropylene layered silicate nanocomposites. Chem Mater 14:189–193. https://doi.org/10.1021/cm011124t",
    "Zare Y (2017) An approach to study the roles of percolation threshold and interphase in tensile modulus of polymer/clay nanocomposites. J Colloid Interface Sci 486:249–254. https://doi.org/10.1016/j.jcis.2016.09.080",
    "Zare Y, Fasihi M, Rhee KY (2017) Efficiency of stress transfer between polymer matrix and nanoplatelets in clay/polymer nanocomposites. Appl Clay Sci 143:265–272. https://doi.org/10.1016/j.clay.2017.03.043",
    "Zare Y, Rhee KY (2017) Development of Hashin-Shtrikman model to determine the roles and properties of interphases in clay/CaCO3/PP ternary nanocomposite. Appl Clay Sci 137:176–182. https://doi.org/10.1016/j.clay.2016.12.033",
    "Zare Y, Rhee KY (2020) Simulation of Young’s modulus for clay-reinforced nanocomposites assuming mechanical percolation, clay-interphase networks and interfacial linkage. J Mater Res Technol 9:12473–12483. https://doi.org/10.1016/j.jmrt.2020.08.097",
    "Zare Y, Rhee KY (2022) Development of a model for modulus of polymer halloysite nanotube nanocomposites by the interphase zones around dispersed and networked nanotubes. Sci Rep 12:2443. https://doi.org/10.1038/s41598-022-06465-4",
    "Zare Y, Rhee KY (2020) Effects of critical interfacial shear modulus between polymer matrix and nanoclay on the effective interphase properties and tensile modulus of nanocomposites. Constr Build Mater 247:118536. https://doi.org/10.1016/j.conbuildmat.2020.118536",
    "Zazoum B, Triki E, Bachri A (2020) Modeling of mechanical properties of clay-reinforced polymer nanocomposites using deep neural network. Materials 13:4266. https://doi.org/10.3390/ma13194266",
    "Zhang J, Deng S, Wang Y, Ye L (2016) Role of rigid nanoparticles and CTBN rubber in the toughening of epoxies with different cross-linking densities. Compos Part A Appl Sci Manuf 80:82–94. https://doi.org/10.1016/j.compositesa.2015.10.017",
    "Zicans J, Merijs Meri R, Kalniņš M, Maksimovs R, Jansons J (2015) Modeling and experimental investigations of elastic and creep properties of thermoplastic polymer nanocomposites. ZAMM Z Angew Math Mech 95:1098–1110. https://doi.org/10.1002/zamm.201400288",
]

OUT = "/Users/berfinkaracay/Desktop/JMS_References_SpringerBasic.docx"
PLAN = "/Users/berfinkaracay/Desktop/Thesis/manuscript_figures/JMS_CITATION_PLAN.md"

# ---------------------------------------------------------------------------
# Ordering. JMS numbers references in order of citation. The manuscript cites a
# subset individually; the remaining entries are the literature data sources of
# the 942-record dataset, cited as one grouped range in Sect. 2.1.
#
# CITED_ORDER holds draft-v0.2 numbers in the order they are first cited in the
# revised text (see PLAN file for the sentence-level placement). Everything not
# listed here follows alphabetically after them.
# ---------------------------------------------------------------------------
CITED_ORDER = [
    94, 95, 122, 57,      # Sect. 1 P1 - foundational polymer/clay reviews
    1, 2, 3, 4, 5,        # Sect. 1 P1 - prior work of the author group
    110, 18,              # Sect. 1 P2 - MMT platelet geometry / surface modification
    135, 35,              # Sect. 1 P3 - stiffness gain vs ductility/fracture penalty
    145, 147,             # Sect. 1 P4 - interphase and stress-transfer mechanisms
    23, 150, 129,         # Sect. 1 P5 - graph-based and ML materials informatics
    108, 71, 102, 9,      # Sect. 2.2 - C1/C2 source systems (PMA, PCL, PS, PLA/PBAT)
    127, 26,              # Sect. 3.5/3.9 - PP
    31, 17, 60, 66,       # Sect. 3.5/3.9 - PMMA, PLA, DGEAC, UP
    30, 46,               # Sect. 3.6 - PA6 knowledge hubs
    91, 133,              # Sect. 3.8 - clay modification and dispersion control
    88, 151,              # Sect. 3.9 - toughness in clay/polymer systems
]

# Where each individually cited reference goes in the text. Keyed by draft number.
PLACEMENT = {
    94: ("1, P1", "…alter the stiffness, strength, barrier behavior, thermal stability, and surface mechanical response of polymer matrices [1–4]."),
    95: ("1, P1", "(same grouped citation [1–4])"),
    122: ("1, P1", "(same grouped citation [1–4])"),
    57: ("1, P1", "(same grouped citation [1–4])"),
    1: ("1, P1", "already cited - renumbered"),
    2: ("1, P1", "already cited - renumbered"),
    3: ("1, P1", "already cited - renumbered"),
    4: ("1, P1", "already cited - renumbered"),
    5: ("1, P1", "already cited - renumbered"),
    110: ("1, P2", "…capacity for surface modification enable both mechanical reinforcement and interfacial design [10, 11]."),
    18: ("1, P2", "(same grouped citation [10, 11])"),
    135: ("1, P3", "…may be less useful if that gain is accompanied by a large strain-to-failure penalty [12, 13]."),
    35: ("1, P3", "(same grouped citation [12, 13])"),
    145: ("1, P4", "Clay platelets restrict chain mobility, modify the interphase, and redistribute stress [14, 15]."),
    147: ("1, P4", "(same grouped citation [14, 15])"),
    23: ("1, P5", "already cited as [23] - renumbered to [16]"),
    150: ("1, P5", "ADD: 'Machine-learning models have likewise been applied to the prediction of polymer/clay mechanical properties [17, 18].'"),
    129: ("1, P5", "(same grouped citation [17, 18])"),
    108: ("2.2 / 2.6 / 3.4", "…two matrix types (PMA [19] and a rubbery epoxy). Also cite at every 'PMA-grafted MMT' mention in Sect. 2.6 and 3.4."),
    71: ("2.2", "…three matrix types (PCL [20], PS [21], and PLA/PBAT [22])."),
    102: ("2.2", "(same sentence, PS)"),
    9: ("2.2", "(same sentence, PLA/PBAT)"),
    127: ("3.5 and 3.9", "…PP is the most reliable family-level signal in the present dataset [23, 24]."),
    26: ("3.5 and 3.9", "(same grouped citation [23, 24])"),
    31: ("3.5 and 3.9", "…while PMMA [25], PLA [26], DGEAC [27], and UP [28] should be treated as promising but under-sampled candidate families."),
    17: ("3.5 and 3.9", "(same sentence, PLA)"),
    60: ("3.5 and 3.9", "(same sentence, DGEAC)"),
    66: ("3.5 and 3.9", "(same sentence, UP)"),
    30: ("3.6", "…rigid engineering polymer families such as PA6, epoxy, and DGEBA can act as knowledge hubs because they are abundant [29, 30]."),
    46: ("3.6", "(same grouped citation [29, 30])"),
    91: ("3.8", "…it can enhance compatibility, promote intercalation or exfoliation, and improve interfacial stress transfer [31, 32]."),
    133: ("3.8", "(same grouped citation [31, 32])"),
    88: ("3.9", "…a polymer family with sufficient deformation tolerance, interfacial design that promotes stress transfer without excessive embrittlement [33, 34]."),
    151: ("3.9", "(same grouped citation [33, 34])"),
}


def sort_key(ref):
    """Alphabetical key on the leading author surname, accent- and dash-insensitive."""
    import unicodedata
    head = ref.split(" (")[0]
    head = unicodedata.normalize("NFKD", head)
    head = "".join(c for c in head if not unicodedata.combining(c))
    return "".join(c for c in head if c.isalnum()).lower()


def build_order():
    """Return (ordered_refs, old_to_new) with cited refs first, rest alphabetical."""
    n = len(REFS)
    assert len(set(CITED_ORDER)) == len(CITED_ORDER), "duplicate in CITED_ORDER"
    assert all(1 <= k <= n for k in CITED_ORDER), "CITED_ORDER index out of range"

    cited = list(CITED_ORDER)
    rest = sorted((i for i in range(1, n + 1) if i not in set(cited)),
                  key=lambda i: sort_key(REFS[i - 1]))
    order = cited + rest
    assert sorted(order) == list(range(1, n + 1)), "ordering lost or duplicated an entry"
    old_to_new = {old: new for new, old in enumerate(order, start=1)}
    return [REFS[i - 1] for i in order], old_to_new, len(cited)


def write_plan(old_to_new, n_cited):
    lines = [
        "# JMS citation plan and renumbering map",
        "",
        f"Generated by `make_jms_references.py`. References **1-{n_cited}** are cited",
        "individually in the text, in order of first citation. References",
        f"**{n_cited + 1}-{len(REFS)}** are the remaining literature data sources, ordered",
        "alphabetically and cited as one grouped range in Sect. 2.1.",
        "",
        "## Sentence to add in Sect. 2.1",
        "",
        "> The full dataset contains 942 records from 153 source articles; the complete",
        f"> list of source studies is given in refs [{n_cited + 1}-{len(REFS)}].",
        "",
        "## Citations to insert in the text",
        "",
        "| New no. | Draft no. | Section | Placement |",
        "|---|---|---|---|",
    ]
    for old in CITED_ORDER:
        sect, note = PLACEMENT[old]
        lines.append(f"| {old_to_new[old]} | {old} | {sect} | {note} |")

    lines += [
        "",
        "## Full renumbering map (draft v0.2 -> JMS submission)",
        "",
        "| Draft | New |" * 1,
        "|---|---|",
    ]
    for old in sorted(old_to_new):
        lines.append(f"| {old} | {old_to_new[old]} |")

    with open(PLAN, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {PLAN}")


def set_base_style(doc):
    """10 pt Times New Roman throughout, per JMS text-formatting rules."""
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(10)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), "Times New Roman")
    pf = style.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0


def add_page_numbers(doc):
    """Automatic page numbering in the footer (manual numbering is disallowed)."""
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for instr, kind in (("begin", None), (None, "PAGE"), ("end", None)):
        fld = run._r.makeelement(qn("w:fldChar") if instr else qn("w:instrText"), {})
        if instr:
            fld.set(qn("w:fldCharType"), instr)
        else:
            fld.set(qn("xml:space"), "preserve")
            fld.text = " PAGE "
        run._r.append(fld)
    p.runs[0].font.name = "Times New Roman"
    p.runs[0].font.size = Pt(10)


def main():
    doc = Document()
    set_base_style(doc)

    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = Cm(2.5)
    sec.left_margin = sec.right_margin = Cm(2.5)
    add_page_numbers(doc)

    h = doc.add_paragraph()
    h.paragraph_format.space_after = Pt(10)
    r = h.add_run("References")
    r.bold = True
    r.font.size = Pt(12)
    r.font.name = "Times New Roman"

    ordered, old_to_new, n_cited = build_order()

    for i, ref in enumerate(ordered, start=1):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(0.8)
        pf.first_line_indent = Cm(-0.8)
        pf.space_after = Pt(4)
        pf.line_spacing = 1.0
        run = p.add_run(f"{i}. {ref}")
        run.font.name = "Times New Roman"
        run.font.size = Pt(10)

    doc.save(OUT)
    print(f"wrote {OUT} with {len(ordered)} references "
          f"({n_cited} individually cited, {len(ordered) - n_cited} grouped data sources)")
    write_plan(old_to_new, n_cited)


if __name__ == "__main__":
    main()
