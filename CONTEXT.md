# esp32_c6_n4_devkit — proje haritasi
Durum: AKTIF
Yigin: KiCad 6/7/8/9 (sema + baski devre). Firmware icermez.

ESP32-C6-N4 gelistirme karti icin donanim tasarimi. Ayni MCU'yu kullanan
projelere taban olusturur (bkz. `../VaxGuard_KiCad`).

## SU AN
Canli dosya: `esp32_c6_n4_devkit.kicad_sch`
Nerede kaldik: <DOLDURULACAK>
Siradaki: - [ ] <DOLDURULACAK>

Dal: `main`. Tek commit (2026-09-03, ilk commit: sema + baski devre).

## Calistirma
| Komut | Ne yapar |
|---|---|
| KiCad -> `esp32_c6_n4_devkit.kicad_pro` | Projeyi acar |
| Schematic Editor | Semayi duzenler |
| PCB Editor | Baski devre duzenini duzenler |
| Tools -> Annotate, Inspect -> ERC / DRC | Uretim oncesi zorunlu kontroller |

## Dosyalar
| Dosya | Is |
|---|---|
| `esp32_c6_n4_devkit.kicad_sch` | Sema |
| `esp32_c6_n4_devkit.kicad_pcb` | Baski devre duzeni |
| `esp32_c6_n4_devkit.kicad_pro` | Proje dosyasi |
| `esp32_c6_n4_devkit.kicad_prl` | Yerel gorunum ayarlari (makineye ozel) |

## Bagimliliklar
- KiCad standart sembol ve footprint kutuphaneleri
  (`RF_Module:ESP32-C6-WROOM-1`). Eksikse
  `Preferences -> Manage Footprint Libraries`.

## Dikkat
- Uretime gonderilmeden once footprint pad numaralari ESP32-C6-WROOM-1
  datasheet'i ile teyit edilir.
- `.kicad_prl` makineye ozel gorunum durumudur; catismasi onemsenmez.
