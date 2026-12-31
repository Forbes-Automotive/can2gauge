# Parts from other projects

`LICENSE.md` (PolyForm Noncommercial 1.0.0) covers Forbes Automotive's own work only. These parts keep their own licence:

| Part | From | Licence |
|---|---|---|
| OBDb car data (in `data/vdid/`) | OBDb (github.com/OBDb), changed by us | CC BY-SA 4.0 |
| `data/dtc/sae.json` | OBDex (github.com/foerbsnavi/OBDex) | CC0 1.0 |
| CAN database files from opendbc | comma.ai | MIT |
| BMW E-series CAN layout, checked against (no files copied) | HeinrichG-V12/E65_ReverseEngineering, dzid26/opendbc-BMW-E8x-E9x | see each project |
| `src/display/simd/` | Espressif esp-bsp / esp_lvgl_port | Apache-2.0 |
| `data/uPlot.*` | uPlot, Leon Sorokin | MIT |
| Td5 key sum (`src/kline/KLProfile.cpp`) | pajacobson/td5keygen, Copyright (c) 2017 paul@discotd5.com | BSD-2-Clause |
| `data/dtc/bmw_ms41.json` | tooming/garagediag | MIT |
| `data/dtc/bmw_ms42.json` | emdzej/ms42-wiki, Copyright (c) 2026 emdzej | MIT |
| `data/dtc/bmw_ms43.json` | emdzej/ms43-wiki, Copyright (c) 2026 emdzej | MIT |
| `data/dtc/bmw_dde3.json` | mancube/dde3-toolkit | MIT (its Cargo.toml says so) |
| `data/dtc/fiat_*.json` | intilinux-eng/iaw-scan-3, Copyright (c) 2011, Tomasz Orczyk | BSD-3-Clause, text below |
| `data/dtc/mitsu_mut.json` | Alb7C4/mitsu-kkl, Copyright (c) 2026 Alb7C4 | MIT |
| `data/dtc/lr_slabs.json` | openostler/ostler-pack-lr-d2 | CC BY-SA 4.0 (data) |
| Mitsubishi MUT-II values (`src/kline/brands/Japan.cpp`) | EvoEcu wiki, evoecu.logic.net/wiki/MUT_Requests, changed by us | CC BY-SA 3.0 |
| AsyncTCP, ESPAsyncWebServer (downloaded at build) | mathieucarbou | LGPL-3.0 |
| LVGL, ArduinoJson (downloaded at build) | their authors | MIT |
| NimBLE-Arduino (downloaded at build) | h2zero | Apache-2.0 |
| Baud byte and login key in `lib/ME7Read` | vagflasher (github.com/engcolombo/vagflasher), Copyright (c) 2026 dspl1236 | MIT, text below |

EDC diesel logging (`lib/EDCLogger`, `src/diag/Edc.cpp`) uses facts from Bosch's EDC15 function descriptions, moffa13's
VAGEDC15Logger and VAGEDC15LoggerPatcher (GPL-3), MTajik's McMess notes and motorlogik. No code was taken from them.

Thanks to NefMoto (github.com/NefMoto): how ME7 ECUs talk while they're read was first learned from their flasher.

## vagflasher's licence

MIT License

Copyright (c) 2026 dspl1236

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

emdzej/ms42-wiki has the same MIT text as vagflasher above, with: Copyright (c) 2026 emdzej

emdzej/ms43-wiki has the same MIT text as vagflasher above, with: Copyright (c) 2026 emdzej

## intilinux-eng/iaw-scan-3's licence

Copyright (c) 2011, Tomasz Orczyk
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:
    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.
    * Redistributions in binary form must reproduce the above copyright
      notice, this list of conditions and the following disclaimer in the
      documentation and/or other materials provided with the distribution.
    * Neither the name of the copyright owner nor the
      names of its contributors may be used to endorse or promote products
      derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND
ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL COPYRIGHT OWNER OR CONTRIBUTORS BE LIABLE FOR ANY
DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
(INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

Alb7C4/mitsu-kkl has the same MIT text as vagflasher above, with: Copyright (c) 2026 Alb7C4

tooming/garagediag has the same MIT text as vagflasher above, with: Copyright (c) 2026 Martin Tooming

## pajacobson/td5keygen's licence

BSD 2-Clause License

Copyright (c) 2017, paul@discotd5.com
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

* Redistributions of source code must retain the above copyright notice, this
  list of conditions and the following disclaimer.

* Redistributions in binary form must reproduce the above copyright notice,
  this list of conditions and the following disclaimer in the documentation
  and/or other materials provided with the distribution.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
