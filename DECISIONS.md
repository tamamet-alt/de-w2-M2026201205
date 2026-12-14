# Qərar jurnalı

## 1. Boş məbləğ (N/A) olan sifarişləri silmək
- **Qərar:** 178 sətir silindi.
- **Rədd edilən alternativ:** median ilə doldurmaq.
- **Səbəb:** məbləğ gəlir hesabının əsasıdır, uydurma qiymət gəliri təhrif edərdi. 178 sətir azdır (təxminən 0.3%).

## 2. Mənfi məbləğləri silmək
- **Qərar:** 313 sətir silindi.
- **Rədd edilən alternativ:** mütləq qiymətə çevirmək.
- **Səbəb:** mənfi işarənin səhv yazılıb-yazılmadığını bilmirik, onu "düzəltmək" uydurma olardı. Sifariş məbləği mənfi ola bilməz.

## 3. 2027 tarixli sifarişləri silmək
- **Qərar:** 109 sətir silindi.
- **Rədd edilən alternativ:** tarixi boş qoyub sətri saxlamaq.
- **Səbəb:** data 2026-cı ilə aiddir, tarixsiz sifariş aylıq hesabata düşə bilməz.

## 4. Ekstremal məbləğləri (>1000) silmək
- **Qərar:** 128 sətir silindi. Hədd `OUTLIER_LIMIT = 1000` dəyişənində saxlanılır.
- **Rədd edilən alternativ 1:** IQR qaydası (hədd 113.27). Bu, 3812 sifarişi tutur, yəni adi böyük sifarişləri də outlier sayır.
- **Rədd edilən alternativ 2:** bayraqla saxlamaq.
- **Səbəb:** median 32.70 olduğu halda bu 128 sifarişin ən kiçiyi 2445, maksimumu 240985-dir, aralarında keçid yoxdur. Onlar (c) nəticəsini təhrif edirdi: outlier-lərlə ən çox gəlirli şəhər Bakı idi, onlarsız Gəncə oldu.

## 5. Müştərisi tapılmayan sifarişləri saxlamaq
- **Qərar:** 834 sifariş saxlandı, şəhəri "Naməlum" yazıldı.
- **Rədd edilən alternativ:** silmək.
- **Səbəb:** bu sifarişlərin məbləği düzgündür, silsək gəlirin bir hissəsini itirərik. "Naməlum" ayrı sətir kimi görünür və analitiki aldatmır.

## 6. Median hesabında bütün statusları saymaq
- **Qərar:** 1-ci və 2-ci sifariş arasındakı gün (4b) bütün təmizlənmiş sifarişlər üzrə hesablandı.
- **Rədd edilən alternativ:** yalnız tamamlanmış sifarişlər.
- **Səbəb:** tapşırıq 4(b)-də status süzgəci istəmir, müştərinin sifariş vermə vaxtı statusdan asılı olmayaraq sifariş faktıdır.