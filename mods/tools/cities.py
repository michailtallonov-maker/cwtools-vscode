# Дореволюционные и республиканские названия городов и штатов РДФР вместо советских.
# Ключи сверены с ванильными history/states (экстрактор SOV 1936) и victory_points_l_*.yml.
# Пишет localisation/<lang>/replace/rus_cities_l_<lang>.yml, чтобы переопределить ванильные ключи.
import sys, os
M = sys.argv[1]
# (ключ, русский, английский, пояснение)
N = [
 # --- штаты ---
 ("STATE_195", "Петроград", "Petrograd", "Ленинград"),
 ("STATE_217", "Царицын", "Tsaritsyn", "Сталинград"),
 ("STATE_227", "Юзовка", "Yuzovka", "Сталино"),
 ("STATE_228", "Луганск", "Lugansk", "Ворошиловград"),
 ("STATE_226", "Екатеринослав", "Yekaterinoslav", "Днепропетровск"),
 ("STATE_200", "Александровск", "Aleksandrovsk", "Запорожье"),
 ("STATE_247", "Тверь", "Tver", "Калинин"),
 ("STATE_250", "Симбирск", "Simbirsk", "Ульяновск"),
 ("STATE_251", "Самара", "Samara", "Куйбышев"),
 ("STATE_252", "Нижний Новгород", "Nizhny Novgorod", "Горький"),
 ("STATE_400", "Вятка", "Vyatka", "Киров"),
 ("STATE_653", "Екатеринбург", "Yekaterinburg", "Свердловск"),
 ("STATE_742", "Душанбе", "Dushanbe", "Сталинабад"),
 ("STATE_829", "Покровск", "Pokrovsk", "Энгельс/Маркс-Штадт"),
 ("STATE_586", "Верный", "Verny", "Алма-Ата"),
 ("STATE_654", "Горный Алтай", "Gorny Altai", "Ойратская область"),
 ("STATE_397", "Усть-Сысольск", "Ust-Sysolsk", "Сыктывкар"),
 ("STATE_584", "Асхабад", "Askhabad", "Ашхабад"),
 ("STATE_657", "Тихонькая", "Tikhonkaya", "Биробиджан"),
 ("STATE_234", "Екатеринодар", "Yekaterinodar", "Краснодар"),
 ("STATE_570", "Новониколаевск", "Novonikolaevsk", "Новосибирск"),
 ("STATE_238", "Сальск", "Salsk", "Волгодонск"),
 ("STATE_402", "Актюбинск", "Aktyubinsk", "Ахтубинск"),
 ("STATE_404", "Перовск", "Perovsk", "Кзыл-Орда"),
 ("STATE_585", "Кермине", "Kermine", "Навои"),
 ("STATE_583", "Кустанай", "Kustanai", "Костанай"),
 ("STATE_832", "Ташауз", "Tashauz", "Дашогуз"),
 ("STATE_40", "Алтай", "Altai", "Алтайский край"),
 ("STATE_828", "Терская область", "Terek Oblast", "Северная Осетия"),
 # --- города (victory points) ---
 ("VICTORY_POINTS_3151", "Петроград", "Petrograd", "Ленинград"),
 ("VICTORY_POINTS_3529", "Царицын", "Tsaritsyn", "Сталинград"),
 ("VICTORY_POINTS_6474", "Юзовка", "Yuzovka", "Сталино"),
 ("VICTORY_POINTS_9461", "Луганск", "Lugansk", "Ворошиловград"),
 ("VICTORY_POINTS_11437", "Екатеринослав", "Yekaterinoslav", "Днепропетровск"),
 ("VICTORY_POINTS_11405", "Александровск", "Aleksandrovsk", "Запорожье"),
 ("VICTORY_POINTS_6245", "Тверь", "Tver", "Калинин"),
 ("VICTORY_POINTS_392", "Симбирск", "Simbirsk", "Ульяновск"),
 ("VICTORY_POINTS_11225", "Самара", "Samara", "Куйбышев"),
 ("VICTORY_POINTS_11375", "Нижний Новгород", "Nizhny Novgorod", "Горький"),
 ("VICTORY_POINTS_6124", "Вятка", "Vyatka", "Киров"),
 ("VICTORY_POINTS_1821", "Екатеринбург", "Yekaterinburg", "Свердловск"),
 ("VICTORY_POINTS_1384", "Душанбе", "Dushanbe", "Сталинабад"),
 ("VICTORY_POINTS_12583", "Пишпек", "Pishpek", "Фрунзе"),
 ("VICTORY_POINTS_9628", "Владикавказ", "Vladikavkaz", "Орджоникидзе"),
 ("VICTORY_POINTS_11523", "Покровск", "Pokrovsk", "Энгельс"),
 ("VICTORY_POINTS_9432", "Екатериненштадт", "Katharinenstadt", "Маркс-Штадт"),
 ("VICTORY_POINTS_1591", "Верный", "Verny", "Алма-Ата"),
 ("VICTORY_POINTS_4800", "Улала", "Ulala", "Ойрот-Тура"),
 ("VICTORY_POINTS_7835", "Верхнеудинск", "Verkhneudinsk", "Улан-Удэ"),
 ("VICTORY_POINTS_108", "Усть-Сысольск", "Ust-Sysolsk", "Сыктывкар"),
 ("VICTORY_POINTS_12333", "Асхабад", "Askhabad", "Ашхабад"),
 ("VICTORY_POINTS_9402", "Царевококшайск", "Tsarevokokshaysk", "Йошкар-Ола"),
 ("VICTORY_POINTS_3734", "Екатеринодар", "Yekaterinodar", "Краснодар"),
 ("VICTORY_POINTS_6701", "Порт-Петровск", "Port-Petrovsk", "Махачкала"),
 ("VICTORY_POINTS_11674", "Елисаветполь", "Elisavetpol", "Гянджа"),
 ("VICTORY_POINTS_12441", "Александрополь", "Alexandropol", "Гюмри"),
 ("VICTORY_POINTS_1599", "Тифлис", "Tiflis", "Тбилиси"),
 ("VICTORY_POINTS_3653", "Батум", "Batum", "Батуми"),
 ("VICTORY_POINTS_11617", "Сухум", "Sukhum", "Сухуми"),
 ("VICTORY_POINTS_7274", "Новониколаевск", "Novonikolaevsk", "Новосибирск"),
 ("VICTORY_POINTS_7757", "Щегловск", "Shcheglovsk", "Кемерово"),
 ("VICTORY_POINTS_7822", "Кузнецк", "Kuznetsk", "Новокузнецк"),
 ("VICTORY_POINTS_6269", "Иваново-Вознесенск", "Ivanovo-Voznesensk", "Иваново"),
 ("VICTORY_POINTS_7341", "Актюбинск", "Aktyubinsk", "Актобе"),
 ("VICTORY_POINTS_7597", "Перовск", "Perovsk", "Кзыл-Орда"),
 ("VICTORY_POINTS_1554", "Кермине", "Kermine", "Навои"),
 ("VICTORY_POINTS_1517", "Форт-Александровский", "Fort-Alexandrovsky", "Мангыстау"),
 ("VICTORY_POINTS_10312", "Кустанай", "Kustanai", "Костанай"),
 ("VICTORY_POINTS_1493", "Ташауз", "Tashauz", "Дашогуз"),
 ("VICTORY_POINTS_1573", "Бухара", "Bukhara", "опечатка ванили"),
 ("VICTORY_POINTS_12465", "Хива", "Khiva", "опечатка ванили"),
 ("VICTORY_POINTS_1684", "Обдорск", "Obdorsk", "Салехард"),
 ("VICTORY_POINTS_1659", "Самарово", "Samarovo", "Ханты-Мансийск"),
 ("VICTORY_POINTS_105", "Пустозерск", "Pustozersk", "Нарьян-Мар"),
 ("VICTORY_POINTS_13063", "Ново-Мариинск", "Novo-Mariinsk", "Анадырь"),
]
for lang in ("russian", "english"):
    d = f"{M}/localisation/{lang}/replace"
    os.makedirs(d, exist_ok=True)
    with open(f"{d}/rus_cities_l_{lang}.yml", "w", encoding="utf-8-sig") as f:
        f.write(f"l_{lang}:\n")
        for k, ru, en, old in N:
            if old: f.write(f" # было: {old}\n")
            f.write(f' {k}:0 "{ru if lang == "russian" else en}"\n')
print("ok", len(N), "names")
