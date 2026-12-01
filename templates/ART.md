# Pixel art stil rehberi

Bu projenin sprite kuralları. Yeni sprite çizmeden önce oku; kurallar değişirse burayı güncelle.

## Araç
- Tanımlar `Art/Sprites/<Klasör>/<Ad>.py`, çıktılar `pixelart.json` → `out` altında aynı yolla `.png`.
- Palet `Art/palette.json`: tek karakterlik anahtarlar. Yalnızca palet renkleri; özel renk gerekiyorsa tanımda `COLORS`.

## Kurallar
- Kenar: her sprite `c.outline("K")` ile bitirilir (1 px koyu kenar, köşesiz).
- Işık: üstten. Üst satırlar açık (`H`/`L`), alt satırlar koyu (`D`).
- Yön: <projeye göre doldur, ör. silahlar +X'e bakar>.
- Boyutlar: <projeye göre doldur>.
- Ölçek: <oyunda kaç kat çizildiği ve nereden ayarlandığı>.

## Bağlama
<sprite'ın oyuna hangi alanla bağlandığı; tanımdaki BIND örneği>
