# Həftə 2 — Hesabat (ID: 2026201205)

## 1. Sətir sayları
- Başlanğıc: orders **61 590**, customers **2 233**.
- Son: orders **60 477**, customers **2 205**.
- Birləşdirmədən sonra (left join): **60 477** sətir, sətir sayı dəyişmədi.

## 2. Atılan sətir qrupları və səbəbləri

| Addım | Sətir | Səbəb |
|---|---|---|
| orders: tam dublikat | 385 | eyni sətir iki dəfə yüklənib (unikallıq) |
| orders: boş məbləğ (N/A) | 178 | məbləğ yoxdur, gəlir hesablamaq olmaz (tamlıq) |
| orders: mənfi məbləğ | 313 | sifariş məbləği mənfi ola bilməz (düzgünlük) |
| orders: 2027 tarixi | 109 | tarix mümkün deyil (vaxtında olma) |
| orders: ekstremal məbləğ (>1000) | 128 | median 32.70, bunlar 2445–240985 (dəqiqlik) |
| customers: tam dublikat | 28 | eyni müştəri iki dəfə yüklənib (unikallıq) |

Orders-dən atılan cəmi: 385 + 178 + 313 + 109 + 128 = **1 113** (61 590 − 60 477).
Atılmayıb, yalnız düzəldilib: status yazılışı (15 161 sətir), şəhər adları (1 335 sətir).

## 3. Altı keyfiyyət ölçüsü

| Ölçü | Tapılan problem | Say |
|---|---|---|
| Tamlıq | boş məbləğ (N/A); müştərilərdə boş email | 178; 83 (email saxlanıldı, analitikada istifadə olunmur) |
| Unikallıq | təkrar sifariş; təkrar müştəri | 385; 28 |
| Düzgünlük | mənfi məbləğ | 313 |
| Ardıcıllıq | status (Completed/completed), şəhər (Bakı/BAKU/baki...) | 15 161; 1 335 |
| Vaxtında olma | gələcək tarix (2027) | 109 |
| Dəqiqlik | ekstremal məbləğ | 128 |

## 4. Müştərisi tapılmayan sifarişlər
Merge nəticəsi: `both` 59 643, `left_only` **834**, `right_only` 0. Bu sifarişləri silmədik, şəhərini "Naməlum" yazdıq, çünki məbləğləri düzgündür.

## 5. Outlier-lər
IQR qaydası (hədd 113.27) 3 812 sifarişi tutur, bu adi böyük sifarişləri də outlier sayır. Ona görə IQR ilə silmədik. 1000-dən böyük 128 sifarişin ən kiçiyi 2 445, medianı 15 135-dir, ümumi median isə 32.70. Aralarında keçid yoxdur, bu giriş/vahid səhvi kimi görünür. Silmədən əvvəl ən çox gəlirli şəhər Bakı idi, sonra Gəncə oldu, yəni outlier-lər nəticəni dəyişirdi.

## 6. Analitik nəticələr
- 4(b): 1-ci və 2-ci sifariş arasındakı günlərin medianı: **9.0 gün**.
- 4(c): ən çox gəlirli ay **2026-10** (118 358.94), şəhər **Gəncə** (357 340.63), şəhər+ay **Sumqayıt, 2026-01** (32 170.50).

## 7. pandas və Polars
Nəticələr eynidir (fərq 0.0). 3 ölçmənin ortası (median): pandas **0.172 san**, Polars (lazy) **0.044 san**, yəni Polars təxminən **3.9 dəfə sürətlidir**. `explain()` çıxışı `polars_explain.txt` faylındadır: süzgəclər `LEFT JOIN`-dan əvvəl tətbiq olunur.

## 8. Sınanan məsləhətlər
- `df.sample(15, random_state=1)`: Təsadüfi 15 sətrə baxanda `Completed` və `completed` kimi fərqli yazılan statusları gördüm, `head()` isə bunu göstərməzdi.
- `lf.explain(optimized=True)`: Plandan gördüm ki, Polars süzgəcləri (`amount`, `order_date`, `status`) `LEFT JOIN`-dan əvvəl tətbiq edir, ona görə lazımsız sətirlər birləşdirməyə düşmür.