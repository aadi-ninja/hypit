# factory_check: gs_animatic.mp4: **FAIL**

720x1280 24 fps 2:11.21

| rule | check | result | detail |
|---|---|---|---|
| G01 | flash | PASS | none |
| M03/C02 | jump (cut or 1-frame snap) | FAIL | {"flagged": ["0:43.21 (fr 1037)", "0:55.42 (fr 1330)", "1:24.42 (fr 2026)"], "allowed": []} |
| G02 | black frames | FAIL | {"fail": ["0:01.08 (1 fr)", "0:03.12 (1 fr)", "0:07.92 (1 fr)", "0:35.08 (1 fr)", "1:02.21 (1 fr)", "1:16.29 (1 fr)", "1:36.08 (2 fr)", "1:46.50 (1 fr)", "2:03.21 (1 fr)", "2:07.12 (1 fr)"], "planned_dips": []} |
| G02 | frozen frames | PASS | none |
| C01 | camera holds > 2 s | PASS | none |
| C09 | loop: first vs last frame | PASS | mean diff 0.029 (pass < 0.040) |
| T01 | caption height | FAIL | {"median_y": 0.721, "samples_with_caption": 262, "samples": 262, "off_68_at": ["0:00.00", "0:00.50", "0:01.00", "0:01.50", "0:02.00", "0:02.50", "0:03.00", "0:03.50", "0:04.00", "0:04.50", "0:05.00", "0:05.50", "0:06.00", "0:06.50", "0:07.00", "0:07.50", "0:08.00", "0:08.50", "0:09.00", "0:09.50"]} |
| T02 | red problem words seen | PASS | ["0:05.50", "0:06.00", "0:16.50", "0:37.00", "0:53.50", "0:54.00", "0:54.50", "0:55.00", "0:59.00", "1:06.00", "1:06.50", "1:08.00", "1:08.50", "1:15.00", "1:33.00", "1:44.50", "1:45.00", "1:47.50", "1:48.00", "1:55.00", "1:55.50", "1:58.50", "1:59.00", "2:08.00"] |
| T02 | problem words are red | PASS | 13 words red |
| A01 | loudness | PASS | -16.0 LUFS, peak -2.2 dBFS (target -16.5..-13.5, < -1) |
| A02 | music level vs beaver | PASS | voice-music gap 20.2 dB vs beaver 19.5 dB (percentile): music 0.7 dB quieter than beaver |

Flagged frames: check\flags_sheet.jpg
