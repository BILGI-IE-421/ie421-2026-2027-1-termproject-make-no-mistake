# draft/art kaynaklar

- italy.svg: Natural Earth 1:50m Admin 0 - Countries (kamu malı), https://www.naturalearthdata.com/downloads/50m-cultural-vectors/50m-admin-0-countries-2/ . GeoJSON kopyası: https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_50m_admin_0_countries.geojson (ADMIN = "Italy"). Ana kara, Sicilya ve Sardinya; Douglas-Peucker ile sadeleştirildi, x ekseni cos(42°) ile ölçeklendi. Ham veri commit edilmedi.
- Diğer SVG'ler (scene_finish, scene_iceberg, divider_floes, icon_*, side_thermometer/ruler/calendar/sunarc/pencil/books, texture_*) ve index.html içindeki çizimler (kapak, hareketli kenar resimleri: harita, bahar, bacalar, bayrak, buzdağı, yol kenarı resimleri) elle çizildi; dış kaynak yok. Düz renk; gradyan ve filtre yok (dokularda yalnız saydamlık var). Renkler sayfa paletinden: teal #1F7A74/#134E57, mercan #D2504A/#9E3530, kömür #34404A, buz #FFFFFF/#CFE3EC/#9CC3D5, veri renkleri #0072B2 ve #E69F00.
- preview.html: tüm çizimleri tek sayfada gösterir (tarayıcıda aç).

# draft/fonts kaynaklar (hepsi SIL Open Font License 1.1; lisans metinleri fonts/OFL-*.txt)

- Libre Franklin (Regular, Italic, Bold, Black): metin ve tüm şekiller. Google Fonts statik dosyaları (fonts.googleapis.com css2 API'sinin verdiği TTF'ler).
- Climate Crisis: yalnız başlık. https://github.com/google/fonts/tree/main/ofl/climatecrisis ; proje: https://github.com/dancoull/ClimateCrisis (Helsingin Sanomat için; Eino Korkala, Daniel Coull, Eunyou Noh, Joohee Lee). README'ye göre kalınlık ekseni NSIDC Arktik deniz buzu verisine (1979–2019) ve 2050'ye kadar tahminlere göre çizilmiş; 2025 şekli bu yüzden tahmin bölümünden. YEAR ekseni korunarak Latin harflerine indirildi (3,6 MB -> 105 KB): `pyftsubset "ClimateCrisis[YEAR].ttf" --unicodes="U+0020-007E,U+00A0-00FF,U+011E,U+011F,U+0130,U+0131,U+015E,U+015F,U+2013,U+2014,U+2019" --layout-features='*'`. Eksenin yıl şekilleri font tasarımcısınındır, bizim verimiz değildir.
- Alfa Slab One (tema 2 başlık/sayı fontu), Chivo Black (tema 3 başlık/sayı fontu): Google Fonts statik dosyaları.
