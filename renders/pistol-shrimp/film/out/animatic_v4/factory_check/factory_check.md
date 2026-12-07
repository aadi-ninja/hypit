# factory_check: pistol_animatic_v4.mp4: **PASS**

1080x1920 30 fps 2:32.62

| rule | check | result | detail |
|---|---|---|---|
| G01 | flash | PASS | none |
| M03/C02 | jump (cut or 1-frame snap) | PASS | {"flagged": [], "allowed": ["0:07.57", "0:09.57", "1:29.30", "2:08.60", "2:18.27", "2:23.70"]} |
| G02 | black frames | PASS | {"fail": [], "planned_dips": ["0:40.10-0:40.10", "1:19.80-1:19.80", "1:33.77-1:33.80"]} |
| G02 | frozen frames | PASS | none |
| C01 | camera holds > 2 s | PASS | none |
| C09 | loop: first vs last frame | PASS | mean diff 0.014 (pass < 0.040) |
| T01 | caption height | PASS | {"median_y": 0.687, "samples_with_caption": 305, "samples": 305, "off_68_at": ["0:00.00", "0:25.00", "0:25.50", "1:44.50", "2:06.50", "2:07.50", "2:11.00", "2:11.50", "2:18.50", "2:19.00"]} |
| T02 | red problem words seen | PASS | ["0:00.00", "0:00.50", "0:01.00", "0:05.00", "0:05.50", "0:06.00", "0:06.50", "0:07.00", "0:07.50", "0:08.00", "0:08.50", "0:09.00", "0:09.50", "0:11.00", "0:17.50", "0:18.00", "0:18.50", "0:23.50", "0:24.00", "0:24.50", "0:25.00", "0:25.50", "0:26.00", "0:29.50", "0:33.50", "0:34.50", "0:35.50", "0:36.00", "0:39.00", "0:41.50"] |
| T02 | problem words are red | PASS | 34 words red |
| A01 | loudness | PASS | -15.9 LUFS, peak -4.0 dBFS (target -16.5..-13.5, < -1) |
| A02 | music level vs beaver | PASS | voice-music gap 19.9 dB vs beaver 19.5 dB (percentile): music 0.4 dB quieter than beaver |
