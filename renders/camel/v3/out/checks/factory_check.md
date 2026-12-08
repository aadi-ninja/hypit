# factory_check: camel_anim3_v001.mp4: **FAIL**

1080x1920 30 fps 2:02.10

| rule | check | result | detail |
|---|---|---|---|
| G01 | flash | PASS | none |
| M03/C02 | jump (cut or 1-frame snap) | FAIL | {"flagged": ["0:02.60 (fr 78)", "0:05.07 (fr 152)", "0:07.73 (fr 232)", "0:09.00 (fr 270)", "0:10.93 (fr 328)", "0:11.80 (fr 354)", "0:15.13 (fr 454)", "0:16.33 (fr 490)", "0:19.33 (fr 580)", "0:20.60 (fr 618)", "0:24.07 (fr 722)", "0:26.27 (fr 788)", "0:29.00 (fr 870)", "0:30.33 (fr 910)", "0:33.47 (fr 1004)", "0:35.93 (fr 1078)", "0:37.67 (fr 1130)", "0:38.93 (fr 1168)", "0:41.27 (fr 1238)", "0: |
| G02 | black frames | PASS | {"fail": [], "planned_dips": []} |
| G02 | frozen frames | PASS | none |
| C01 | camera holds > 2 s | PASS | none |
| C09 | loop: first vs last frame | WARN | mean diff 0.049 (pass < 0.040) |
| A01 | loudness | PASS | -14.5 LUFS, peak -1.4 dBFS (target -16.5..-13.5, < -1) |
| A02 | music level vs beaver | WARN | no baseline given; gap 13.1 dB |

Flagged frames: checks\flags_sheet.jpg
