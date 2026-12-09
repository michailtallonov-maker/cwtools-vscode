#!/usr/bin/env python3
"""Портреты персонажей из Kaiserreich (KR) и Kaiserredux (KX).

Запуск в конце цепочки (после всех генераторов персонажей):
  python3 tools/kr_portraits.py democratic_russia /home/user/michailtallonov-maker

Для каждого персонажа берётся большой портрет (156x210) и малый (65x67) из KR/KX,
пишется в gfx/leaders/RUS/<id>.dds и gfx/leaders/RUS/small/<id>.dds, а ссылки
large/small в common/characters переписываются на эти файлы.
Таборицкий и Госсовет (Зимний дворец) — из tools/portraits_src.
"""
import sys, os, re, glob
from PIL import Image, ImageOps, ImageFilter

M = sys.argv[1]
R = sys.argv[2] if len(sys.argv) > 2 else "/home/user/michailtallonov-maker"
HERE = os.path.dirname(os.path.abspath(__file__))
KR = f"{R}/kaiserreich-hoi4/gfx"
KX = f"{R}/kx/gfx"

# id: (большой портрет, малый значок) — пути относительно KR/KX; None — взять из большого
P = {
 # политики
 "RUS_pavel_milyukov": (f"{KR}/leaders/RUS/RUS_pavel_milyukov.png", f"{KR}/interface/advisors/RUS/RUS_pavel_milyukov.png"),
 "RUS_alexander_kerensky": (f"{KX}/leaders/RUS/Portrait_RUS_Alexander_Kerensky.png", None),
 "RUS_vasily_shulgin": (f"{KR}/leaders/RUS/RUS_vasily_shulgin.png", f"{KR}/interface/advisors/RUS/RUS_vasily_shulgin.png"),
 "RUS_leon_trotsky": (f"{KX}/leaders/AAR/Portrait_ANT_Leon_Trotsky.png", None),
 "RUS_anton_denikin": (f"{KR}/leaders/RUS/RUS_anton_denikin.png", f"{KR}/interface/advisors/RUS/RUS_anton_denikin.png"),
 "RUS_mikhail_tukhachevsky": (f"{KR}/leaders/RUS/RUS_mikhail_tukhachevsky.png", f"{KR}/interface/advisors/RUS/RUS_mikhail_tukhachevsky.png"),
 "RUS_pyotr_krasnov": (f"{KX}/leaders/DKB/Portrait_DKB_Petr_Krasnov.png", f"{KR}/interface/advisors/RUS/RUS_pyotr_krasnov.png"),
 "RUS_nikolai_golovin": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Nikolay_Golovin.png", f"{KR}/interface/advisors/RUS/RUS_nikolay_golovin.png"),
 "RUS_alexander_kolchak": (f"{KR}/leaders/RUS/RUS_aleksandr_kolchak.png", f"{KR}/interface/advisors/RUS/RUS_aleksandr_kolchak.png"),
 "RUS_alexander_nemitts": (f"{KR}/leaders/RUS/RUS_aleksandr_nemits.png", f"{KR}/interface/advisors/RUS/RUS_aleksandr_nemits.png"),
 "RUS_vladimir_nabokov": (f"{KX}/leaders/RUS/Portrait_RUS_Vladimir_Nabokov.png", f"{KR}/interface/advisors/RUS/RUS_vladimir_nabokov.png"),
 "RUS_pyotr_struve": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Pyetr_Struve.png", f"{KX}/interface/ministers/RUS/RUS_Pyetr_Struve.png"),
 "RUS_vasily_maklakov": (f"{KR}/leaders/RUS/RUS_vasily_maklakov.png", f"{KR}/interface/advisors/RUS/RUS_vasily_maklakov.png"),
 "RUS_ariadna_tyrkova": (f"{KX}/leaders/RUS/Portrait_RUS_Ariadna_Tyrkova_Williams.png", f"{KX}/interface/ministers/RUS/RUS_Ariadna_Tyrkova_Williams.png"),
 "RUS_georgy_vernadsky": (f"{KX}/leaders/RUS/Portrait_RUS_Georgiy_Vernadskiy.png", f"{KR}/interface/advisors/RUS/RUS_georgy_vernadsky.png"),
 "RUS_viktor_chernov": (f"{KX}/leaders/RUS/Portrait_RUS_Viktor_Chernov.png", f"{KR}/interface/advisors/RUS/RUS_viktor_chernov.png"),
 "RUS_nikolai_avksentiev": (f"{KX}/leaders/RUS/Portrait_RUS_Nikolay_Avksentiev.png", None),
 "RUS_pitirim_sorokin": (f"{KR}/leaders/RUS/RUS_pitirim_sorokin.png", f"{KR}/interface/advisors/RUS/RUS_pitirim_sorokin.png"),
 "RUS_vladimir_zenzinov": (f"{KX}/leaders/RUS/Portrait_RUS_Vladimir_Zenzinov.png", f"{KR}/interface/advisors/RUS/RUS_vladimir_zenzinov.png"),
 "RUS_mark_vishnyak": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Mark_Vishnyak.png", f"{KX}/interface/ministers/RUS/RUS_Mark_Vishnyak.png"),
 "RUS_nikolai_kondratiev": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Nikolay_Kondratiev.png", f"{KR}/interface/advisors/RUS/RUS_nikolay_kondratyev.png"),
 "RUS_pyotr_wrangel": (f"{KR}/leaders/RUS/RUS_pyotr_wrangel_army.png", None),
 "RUS_ivan_ilyin": (f"{KX}/leaders/RUS/Portrait_RUS_Ivan_Ilyin.png", f"{KR}/interface/advisors/RUS/RUS_ivan_ilyin.png"),
 "RUS_anton_kartashev": (f"{KR}/leaders/RUS/RUS_anton_kartashyov.png", f"{KR}/interface/advisors/RUS/RUS_anton_kartashyov.png"),
 "RUS_ivan_solonevich": (f"{KR}/leaders/RUS/RUS_ivan_solonevich.png", f"{KR}/interface/advisors/RUS/RUS_ivan_solonevich.png"),
 "MON_RUS_peljidiin_genden": (f"{KR}/leaders/MON/MON_peljidiin_genden.png", None),
 "MON_RUS_tseren_ochiryn_dambadorj": (f"{KR}/leaders/MON/MON_tseren_ochiryn_dambadorj.png", f"{KR}/interface/advisors/MON/MON_tseren_ochiryn_dambadorj.png"),
 # военные
 "RUS_boris_shaposhnikov": (f"{KR}/leaders/RUS/RUS_boris_shaposhnikov.png", f"{KR}/interface/advisors/RUS/RUS_boris_shaposhnikov.png"),
 "RUS_alexander_yegorov": (f"{KR}/leaders/RUS/RUS_aleksandr_yegorov.png", f"{KR}/interface/advisors/RUS/RUS_aleksandr_yegorov.png"),
 "RUS_georgy_zhukov": (f"{KR}/leaders/RUS/RUS_georgy_zhukov.png", f"{KR}/interface/advisors/RUS/RUS_georgy_zhukov.png"),
 "RUS_konstantin_rokossovsky": (f"{KX}/leaders/RUS/Portrait_Soviet_Konstantin_Rokossovsky_KX.png", f"{KX}/interface/ministers/RUS/RUS_Konstantin_Rokossovsky.png"),
 "RUS_alexander_vasilevsky": (f"{KR}/leaders/RUS/RUS_aleksandr_vasilevsky.png", f"{KR}/interface/advisors/RUS/RUS_aleksandr_vasilevsky.png"),
 "RUS_ivan_konev": (f"{KR}/leaders/RUS/RUS_ivan_konev.png", f"{KR}/interface/advisors/RUS/RUS_ivan_konev.png"),
 "RUS_semyon_timoshenko": (f"{KR}/leaders/RUS/RUS_semyon_timoshenko.png", f"{KR}/interface/advisors/RUS/RUS_semyon_timoshenko.png"),
 "RUS_leonid_govorov": (f"{KR}/leaders/RUS/RUS_leonid_govorov.png", f"{KR}/interface/advisors/RUS/RUS_leonid_govorov.png"),
 "RUS_kirill_meretskov": (f"{KR}/leaders/RUS/RUS_kirill_meretskov.png", f"{KR}/interface/advisors/RUS/RUS_kirill_meretskov.png"),
 "RUS_nikolay_vatutin": (f"{KR}/leaders/RUS/RUS_nikolay_vatutin.png", f"{KR}/interface/advisors/RUS/RUS_nikolay_vatutin.png"),
 "RUS_rodion_malinovsky": (f"{KR}/leaders/RUS/RUS_rodion_malinovsky.png", f"{KR}/interface/advisors/RUS/RUS_rodion_malinovsky.png"),
 "RUS_semyon_budyonny": (f"{KX}/leaders/RUS/Portrait_SOV_Semyon_Budyonny.png", None),
 "RUS_ivan_chernyakhovsky": (f"{KX}/leaders/RUS/Portrait_SOV_Ivan_Chernyakhovsky.png", None),
 "RUS_alexander_gorbatov": (f"{KR}/leaders/RUS/RUS_aleksandr_gorbatov.png", f"{KR}/interface/advisors/RUS/RUS_aleksandr_gorbatov.png"),
 "RUS_dmitry_karbyshev": (f"{KX}/leaders/RUS/Portrait_SOV_Dimitry_Karbaskyev.png", None),
 "RUS_avgust_kork": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Avgust_Kork.png", f"{KX}/interface/ministers/RUS/RUS_Avgust_Kork.png"),
 "RUS_alexander_kutepov": (f"{KR}/leaders/RUS/RUS_aleksandr_kutepov.png", f"{KR}/interface/advisors/RUS/RUS_aleksandr_kutepov.png"),
 "RUS_evgeny_miller": (f"{KR}/leaders/RUS/RUS_yevgeny_miller.png", f"{KR}/interface/advisors/RUS/RUS_yevgeny_miller.png"),
 "RUS_mikhail_diterikhs": (f"{KR}/leaders/RUS/RUS_mikhail_diterikhs.png", f"{KR}/interface/advisors/RUS/RUS_mikhail_diterikhs.png"),
 "RUS_yakov_slashchov": (f"{KX}/leaders/TRM/Portrait_TRM_Yakov_Slashchov.png", f"{KR}/interface/advisors/RUS/RUS_yakov_slashchyov.png"),
 "RUS_vladimir_kappel": (f"{KR}/leaders/RUS/RUS_vladimir_kappel.png", f"{KR}/interface/advisors/RUS/RUS_vladimir_kappel.png"),
 "RUS_anton_turkul": (f"{KR}/leaders/RUS/RUS_anton_turkul.png", f"{KR}/interface/advisors/RUS/RUS_anton_turkul.png"),
 "RUS_andrey_shkuro": (f"{KR}/leaders/RUS/RUS_andrey_shkuro.png", f"{KR}/interface/advisors/RUS/RUS_andrey_shkuro.png"),
 "RUS_grigory_semyonov": (f"{KR}/leaders/RUS/RUS_grigory_semyonov_ataman.png", f"{KR}/interface/advisors/RUS/RUS_grigory_semyonov.png"),
 "RUS_konstantin_nechayev": (f"{KX}/leaders/RUS/Portrait_RUS_Konstantin_Nechaev.png", None),
 "RUS_alexander_rodzyanko": (None, f"{KR}/interface/advisors/RUS/RUS_aleksandr_rodzyanko.png"),
 "RUS_mikhail_kedrov": (f"{KR}/leaders/RUS/RUS_mikhail_kedrov.png", f"{KR}/interface/advisors/RUS/RUS_mikhail_kedrov.png"),
 "RUS_ivan_isakov": (f"{KR}/leaders/RUS/RUS_ivan_isakov.png", f"{KR}/interface/advisors/RUS/RUS_ivan_isakov.png"),
 "RUS_arseny_golovko": (f"{KR}/leaders/RUS/RUS_arseny_golovko.png", f"{KR}/interface/advisors/RUS/RUS_arseny_golovko.png"),
 "RUS_vyacheslav_tkachyov": (None, f"{KR}/interface/advisors/RUS/RUS_vyacheslav_tkachyov.png"),
 "RUS_alexander_novikov": (None, f"{KR}/interface/advisors/RUS/RUS_aleksandr_novikov.png"),
 "RUS_sergey_rudenko": (None, f"{KR}/interface/advisors/UKR/UKR_serhii_rudenko.png"),
 "RUS_nikolay_kuznetsov": (None, f"{KX}/interface/ministers/RUS/RUS_Nikolay_Kuznetsov.png"),
 "RUS_alexander_svechin": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Aleksandr_Svechin.png", f"{KX}/interface/ministers/RUS/RUS_Aleksandr_Svechin.png"),
 "RUS_vladimir_triandafillov": (f"{KR}/leaders/RUS/RUS_vladimir_triandafillov.png", f"{KR}/interface/advisors/RUS/RUS_vladimir_triandafillov.png"),
 "RUS_georgy_isserson": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Georgiy_Isserson.png", f"{KX}/interface/ministers/RUS/RUS_Georgiy_Isserson.png"),
 "RUS_alexei_putilov": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Aleksey_Putilov.png", f"{KX}/interface/ministers/RUS/RUS_Aleksey_Putilov.png"),
 "RUS_vladimir_burtsev": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Vladimir_Burtsev.png", f"{KX}/interface/ministers/RUS/RUS_Vladimir_Burtsev.png"),
 "RUS_mikhail_tereshchenko": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Mikhail_Tereshchenko.png", f"{KX}/interface/ministers/RUS/RUS_Mikhail_Tereshchenko.png"),
 # красные и чёрные
 "RUS_grigory_zinoviev": (f"{KR}/leaders/RUS/RUS_grigory_zinovyev.png", f"{KR}/interface/advisors/RUS/RUS_grigory_zinovyev.png"),
 "RUS_nikolai_bukharin": (f"{KX}/leaders/RUS/Portrait_RUS_Nikolay_Bukharin.png", f"{KR}/interface/advisors/RUS/RUS_nikolay_bukharin.png"),
 "RUS_karl_radek": (f"{KX}/leaders/RUS/Portrait_RUS_Karl_Radek.png", f"{KR}/interface/advisors/RUS/RUS_karl_radek.png"),
 "RUS_yevgeny_preobrazhensky": (None, f"{KR}/interface/advisors/RUS/RUS_yevgeni_preobrazhensky.png"),
 "RUS_alexei_rykov": (f"{KX}/leaders/RUS/Portrait_RUS_Aleksey_Rykov.png", f"{KX}/interface/ministers/RUS/RUS_Aleksey_Rykov.png"),
 "RUS_mikhail_tomsky": (f"{KR}/leaders/RUS/RUS_mikhail_tomsky.png", f"{KR}/interface/advisors/RUS/RUS_mikhail_tomsky.png"),
 "RUS_kliment_voroshilov": (f"{KX}/leaders/UKR/Portrait_UKR_Kliment_Voroshilov.png", f"{KX}/interface/ministers/RUS/RUS_Kliment_Voroshilov.png"),
 "RUS_vasily_blyukher": (f"{KR}/leaders/RUS/RUS_vasily_blyukher.png", f"{KR}/interface/advisors/RUS/RUS_vasily_blyukher.png"),
 "RUS_vitaly_primakov": (f"{KX}/leaders/UKR/Portrait_UKR_Vitaly_Primakov.png", f"{KX}/interface/ministers/RUS/RUS_Vitaliy_Primakov.png"),
 "RUS_iona_yakir": (f"{KX}/leaders/RUS/Portrait_SOV_Iona_Yakir.png", f"{KX}/interface/ministers/RUS/RUS_Iona_Yakir.png"),
 "RUS_ieronim_uborevich": (f"{KX}/leaders/RUS/Portrait_SOV_Ieronim_Uborevich.png", f"{KX}/interface/ministers/RUS/RUS_Ieronim_Uborevich.png"),
 "RUS_nicholas_ii": (f"{KX}/leaders/RUS/Portrait_RUS_Nicholas_II.png", None),
 "RUS_alexander_kazembek": (f"{KX}/leaders/TRM/Portrait_TRM_Alexander_Kazembek.png", f"{KX}/interface/ministers/TRM/TRM_Alexander_Kazembek.png"),
 "RUS_anastasy_vonsyatsky": (f"{KR}/leaders/RUS/RUS_anastasy_vonsyatsky.png", f"{KR}/interface/advisors/RUS/RUS_anastasy_vonsyatsky.png"),
 "RUS_nikolay_ustryalov": (f"{KX}/leaders/RUS/Portrait_RUS_Nikolay_Ustryalov.png", f"{KX}/interface/ministers/TRM/TRM_Nikolay_Ustryalov.png"),
 "RUS_boris_shteifon": (f"{KR}/leaders/RUS/RUS_boris_shteyfon.png", f"{KR}/interface/advisors/RUS/RUS_boris_shteyfon.png"),
 "RUS_mikhail_skorodumov": (f"{KX}/leaders/DKB/Portrait_DKB_Mikhail_Skorodumov.png", None),
 "RUS_andrey_vlasov": (f"{KR}/leaders/RUS/RUS_andrey_vlasov.png", f"{KR}/interface/advisors/RUS/RUS_andrey_vlasov.png"),
 "RUS_bronislav_kaminski": (f"{KX}/leaders/RUS/Portrait_RUS_Bronislav_Kaminski.png", f"{KX}/interface/ministers/RUS/RUS_Bronislav_Kaminski.png"),
 "RUS_konstantin_voskoboinik": (None, f"{KX}/interface/ministers/RUS/RUS_Konstantin_Voskoboinik.png"),
 # вторая гражданская война: Дальний Восток, Приморье, сепаратисты
 "RUS_fer_provisional_duma": (f"{KX}/leaders/RUS/Portrait_RUS_The_Senate.png", None),
 "RUS_vasily_boldyrev": (f"{KR}/leaders/RUS/RUS_vasily_boldyrev_civilian.png", None),
 "RUS_fer_dalrevkom": (f"{KX}/leaders/RUS/Portrait_RUS_Sovnarkom.png", None),
 "VLA_RUS_umezu_yoshijiro": (f"{KR}/leaders/JAP/JAP_umezu_yoshijiro.png", None),
 "UKR_RUS_pavlo_skoropadsky": (f"{KR}/leaders/UKR/UKR_pavlo_skoropadskyi_civilian.png", None),
 "GEO_RUS_noe_zhordania": (f"{KR}/leaders/GEO/GEO_noe_zhordania.png", None),
 "ARM_RUS_hovhannes_kajaznuni": (f"{KR}/leaders/ARM/ARM_hovhannes_kajaznuni.png", None),
 "AZR_RUS_mahammad_amin_rasulzade": (f"{KR}/leaders/AZR/AZR_mahammad_amin_rasulzade.png", None),
 "BUK_RUS_alim_khan": (f"{KR}/leaders/BUK/BUK_mohammed_alim_khan.png", None),
 "GEO_RUS_joseph_dzhugashvili": (f"{KX}/leaders/GEO/Portrait_GEO_Ioseb_Jughashvili_KX.png", None),
 "GEO_RUS_giorgi_mazniashvili": (f"{KX}/leaders/GEO/Portrait_GEO_Giorgi_Mazniashvili.png", None),
 "GEO_RUS_kakutsa_cholokashvili": (f"{KX}/leaders/GEO/Portrait_GEO_Kakutsa_Cholokashvili.png", None),
 "RUS_lavr_kornilov": (f"{KR}/leaders/RUS/RUS_lavr_kornilov.png", f"{KR}/interface/advisors/RUS/RUS_lavr_kornilov.png"),
 # у них в характерах ванильный портрет из No Step Back — это запасной вариант без дополнения
 "RUS_konstantin_voskoboinik": ("ICON:" + f"{KX}/interface/ministers/RUS/RUS_Konstantin_Voskoboinik.png", f"{KX}/interface/ministers/RUS/RUS_Konstantin_Voskoboinik.png"),
 "RUS_alexander_rodzyanko": ("ICON:" + f"{KR}/interface/advisors/RUS/RUS_aleksandr_rodzyanko.png", f"{KR}/interface/advisors/RUS/RUS_aleksandr_rodzyanko.png"),
 # присланные изображения
 "RUS_sergey_taboritsky": (f"{HERE}/portraits_src/taboritsky.jpg", None),
 "RUS_state_council": (f"{HERE}/portraits_src/winter_palace.jpg", None),
 # фото из Википедии / Wikimedia Commons (общественное достояние) — тем, у кого нет портрета ни в KR/KX, ни в ванилле
 "RUS_nikolai_yudenich": (f"{HERE}/portraits_src/yudenich.jpg", None),
 "RUS_andrei_shingarev": (f"{HERE}/portraits_src/shingarev.jpg", None),
 "RUS_alexander_chayanov": (f"{HERE}/portraits_src/chayanov.jpg", None),
 "RUS_alexander_chelintsev": (f"{HERE}/portraits_src/chelintsev.jpg", None),
 "RUS_nikolai_makarov": (f"{HERE}/portraits_src/makarov.jpg", None),
 "RUS_sergey_maslov": (f"{HERE}/portraits_src/maslov.jpg", None),   # в моде — Семён Леонтьевич Маслов
 "RUS_pavel_ryabushinsky": (f"{HERE}/portraits_src/ryabushinsky.jpg", None),
 "RUS_sergey_prokopovich": (f"{HERE}/portraits_src/prokopovich.jpg", None),
 "TAN_RUS_donggak_kuular": (f"{HERE}/portraits_src/kuular.jpg", None),
 "TAN_RUS_buyan_badyrgy": (f"{HERE}/portraits_src/badyrgy.jpg", None),
}
# приближение: область исходного фото (x0, y0, x1, y1) вокруг лица, вырезается до подгонки под рамку
CROP = {
 "RUS_nikolai_yudenich": (110, 50, 390, 427),
 "RUS_pavel_ryabushinsky": (120, 110, 380, 460),
 "TAN_RUS_donggak_kuular": (215, 15, 355, 203),
}

LW, LH, SW, SH = 156, 210, 65, 67
def fit(im, w, h, top=0.5):
    """кадрирование по пропорции и масштаб; top — доля смещения кадра по вертикали"""
    im = im.convert("RGBA"); iw, ih = im.size
    if iw / ih > w / h:
        nw = int(ih * w / h); x = (iw - nw) // 2; im = im.crop((x, 0, x + nw, ih))
    else:
        nh = int(iw * h / w); y = int((ih - nh) * top); im = im.crop((0, y, iw, y + nh))
    return im.resize((w, h), Image.LANCZOS)
def small_from_large(im):
    """значок из большого портрета: лицо — верхняя часть кадра"""
    im = im.convert("RGBA"); iw, ih = im.size
    side = int(iw * 0.8); x = (iw - side) // 2; y = int(ih * 0.06)
    return im.crop((x, y, x + side, y + int(side * SH / SW))).resize((SW, SH), Image.LANCZOS)

LD = f"{M}/gfx/leaders/RUS"; SD = f"{LD}/small"
os.makedirs(SD, exist_ok=True)
done, real, miss = {}, {}, []
for cid, (lg, sm) in P.items():
    icon = bool(lg) and lg.startswith("ICON:")
    if icon: lg = lg[5:]
    if lg and not os.path.exists(lg): miss.append(lg); lg = None
    if sm and not os.path.exists(sm): miss.append(sm); sm = None
    if not lg and not sm: continue
    L = S = None
    if lg:
        src = Image.open(lg)
        if cid in CROP: src = src.crop(CROP[cid])
        if icon:   # только значок советника: вырезать фото из карточки и увеличить
            src = src.convert("RGBA").crop((17, 10, 47, 51)).resize((112, 152), Image.BICUBIC)
            src = src.filter(ImageFilter.SMOOTH).filter(ImageFilter.UnsharpMask(2, 80, 2))
        top = 0.55 if cid == "RUS_state_council" else 0.2
        L = fit(src, LW, LH, top)
        L.save(f"{LD}/{cid}.dds")
    if sm:
        S = fit(Image.open(sm), SW, SH)
    elif L is not None:
        S = small_from_large(L)
    if S is not None:
        S.save(f"{SD}/{cid}.dds")
    done[cid] = (L is not None, S is not None)
    real[cid] = (L is not None and not icon, sm is not None or (icon and S is not None))

# Госсовет: и картинка события «Убийство Керенского» — Зимний дворец
wp = Image.open(f"{HERE}/portraits_src/winter_palace.jpg")
fit(wp, 210, 176, 0.25).save(f"{M}/gfx/event_pictures/rus_state_council.dds")

# переписать ссылки в персонажах
n = 0
for f in glob.glob(f"{M}/common/characters/*.txt"):
    s = open(f, encoding="utf-8-sig").read()
    def blk(m):
        global n
        cid, b = m.group(1), m.group(2)
        if cid not in done: return m.group(0)
        hasL, hasS = done[cid]
        if "GFX_" in b:
            # есть ванильный портрет: KR/KX берём только настоящие (большой портрет не из увеличенного значка),
            # значок советника — если в KR/KX он есть; остальное остаётся ванильным
            hasL, hasS = real[cid]
            # большой портрет заменён, а ванильного значка нет — значок из того же портрета (как и без GFX)
            if hasL and not re.search(r'small = GFX_', b): hasS = done[cid][1]
        if hasL: b = re.sub(r'large = ("[^"]*"|\S+)', f'large = "gfx/leaders/RUS/{cid}.dds"', b)
        if hasS: b = re.sub(r'small = ("[^"]*"|\S+)', f'small = "gfx/leaders/RUS/small/{cid}.dds"', b)
        if hasS and "small = " not in b:   # значка не было (например, генерал-советник) — добавить
            b = re.sub(r'(\n(\t+)large = [^\n]+)', lambda m: m.group(1) + f'\n{m.group(2)}small = "gfx/leaders/RUS/small/{cid}.dds"', b)
        n += 1
        return f"\t{cid} = {{\n{b}\n\t}}"
    s2 = re.sub(r'^\t(\w+) = \{\n(.*?)\n\t\}', blk, s, flags=re.S | re.M)
    if s2 != s: open(f, "w", encoding="utf-8").write(s2)
print(f"kr_portraits: {len(done)} portraits, {n} characters patched, missing sources {len(miss)}")
for x in miss: print("  MISSING", x)

# Приоритет портретов: KR/KX -> ванильный (GFX_..., в том числе из No Step Back) -> нарисованный.
# Ванильный большой портрет заменяется только настоящим портретом KR/KX, а не увеличенным значком. Варианты персонажа (instance) не используются:
# файлы персонажей правят на месте и другие генераторы, и разделение на варианты ломало их структуру.
