# Handoff Kỹ Thuật: Sửa Triệt Để Lỗi Lag, Delay, Overlap & Flip Rác Khi Chuyển Option Trong Menu VWF

> **Áp dụng cho:** Hệ thống Menu VWF tile-dynamic trên GBA (và cùng nguyên lý cho SNES / NDS / PS1 dùng EWRAM shadow + VRAM DMA).
> **Tham chiếu mã thực tế đã chạy 60 FPS trong dự án:** `adapter/vwf_patch.py` (`MENU_VWF_RAM` L1471–1483, `mv_alloc_tile` L2229–2647, `mv_blit_slot` L2652–2769, `menu_vwf_char` L2774–2820, `koto_tome_open` L5471–5509) · Các bug gốc: `BUG-021`, `BUG-059`, `BUG-063`, `BUG-067`, `BUG-072`, `BUG-079`, `BUG-082`, `BUG-085`, `BUG-109`.

---

## 1. Bắt Bệnh: 5 Triệu Chứng & Nguyên Nhân Gốc Rễ Khi Chuyển Option Trong Menu

Khi viết VWF động (cấp phát tile 8×8 theo thời gian thực) cho menu RPG, việc chỉ "cấp phát tile theo con trỏ vòng" hoặc "quét tilemap mỗi lần in ký tự" sẽ sinh ra **đúng 5 lỗi kinh điển** sau:

| # | Triệu chứng thấy trên màn hình | Nguyên nhân gốc rễ |
|---|---|---|
| **1. Lag / Input Delay nặng (0.5–0.7s mỗi lần bấm D-pad)** | Bấm Lên/Xuống hoặc chuyển nhân vật bị khựng cứng 20–40 frame nếu không bật fast-forward (`BUG-067`). | Allocator quét lại **toàn bộ screenblock (1024 ô EWRAM + 1024 ô VRAM = 2048 lượt đọc)** cho **MỖI MỘT KÝ TỰ**, cộng với vòng lặp blit pixel có `push/pop` bên trong → 1 lần vẽ lại menu (~150 ký tự) ngốn **~5.6 triệu chu kỳ CPU** (GBA chỉ có `280,896` chu kỳ/frame!). |
| **2. Chớp rác / Flip chữ cũ 1 frame (`zz.mp4`)** | Vừa bấm Equip hoặc chuyển option thì danh sách bên cạnh nháy lóe mảnh chữ cũ (`Tidal Surge` / `swords forged`) trong 1 frame rồi biến mất (`BUG-063`). | **Double-Buffer Race Condition:** Game ghi tilemap mới vào **EWRAM shadow**, đợi đến **VBlank** mới DMA sang **Live VRAM**, nhưng blitter lại ghi pixel thẳng vào **VRAM charblock ngay lập tức**. Nếu allocator chỉ nhìn EWRAM shadow (hoặc tái sử dụng tại chỗ ô trong shadow), nó thấy tile cũ đã bị xóa trên shadow nên cấp lại tile đó và ghi đè pixel mới lên đúng ô mà **Live VRAM đang vẽ ra màn hình ở frame hiện tại**! |
| **3. Chớp rác toàn màn hình khi mở submenu (1-Frame Flash)** | Bấm `Read Paopei Tome` hoặc `Hear a Kotodama` thấy màn hình rác lóe lên 1 frame trước khi hiện danh sách sạch (`BUG-109`). | Chuyển từ màn A (`Win[0]`) sang màn B (`Win[23]/[24]`) nhưng chưa đợi VBlank đẩy khung nền trống của màn B lên Live VRAM → Live VRAM vẫn đang trỏ vào các tile cũ của màn A trong lúc màn B bắt đầu xin tile VWF mới. |
| **4. Overlap / Rác tile khi cuộn trang hoặc mở nhiều khung cùng lúc** | Cuộn trang Recipes / mở Skills trong Battle làm thẻ nhân vật hoặc ảnh nền biến thành ký tự lặp / gạch chéo rác (`BUG-021`, `BUG-059`, `BUG-072`, `BUG-079`, `BUG-082`). | 1) **Cạn VRAM pool:** Double-buffer giữ đồng thời cả màn cũ (trên Live VRAM) + màn mới (trên EWRAM shadow) → cần gấp **~1.6×–2×** số tile của 1 màn hình; pool nhỏ (176–224 slot) sẽ quay vòng đè lên tile đang sống!<br>2) **Lấn vùng cấm:** Pool ghi đè vào font tĩnh `0..127` (đặc biệt là tile space `0x95` của `ClearRect` làm mọi khoảng trống thành chữ rác!), hoặc đè sang charblock của `BG1` (vách đá Battle ở `CBB3`). |
| **5. Bóng ma chữ cũ & Freeze sau vài lần chuyển** | Chuyển sang chuỗi ngắn hơn còn sót đuôi chữ cũ (`MP 05` đè `08`, `"rd"` sót sau tên Paopei); hoặc treo cứng sau lượt 1 Battle (`BUG-077`, `BUG-083`, `BUG-085`, `BUG-093`). | 1) In đè chuỗi mới mà không xóa ô tilemap cũ (`ClearWin` / `OpenWin`).<br>2) Hàm allocator + blitter dùng `136 B` trên **stack coroutine** siêu nhỏ của game → tràn qua ranh giới `0x02000400`, ghi đè địa chỉ trả về của coroutine hàng xóm. |

---

## 2. Kiến Trúc Giải Pháp 6 Lớp (Đã Đạt 60 FPS, 0 Lag, 0 Overlap, 0 Flip)

### Lớp 1: Cấu Trúc RAM Nhỏ Gọn (96 Byte EWRAM — `MENU_VWF_RAM`)

Dành cố định 96 byte trong vùng EWRAM trống (vd `0x0203FE40..0x0203FE9F`):

```text
+0   u8  pen_x         (0..7: vị trí pixel ngang hiện tại trong ô tile)
+1   u8  has_tile      (0/1: đã có tile đang vẽ dở hay chưa)
+2   u8  last_x        (0xFF = sentinel bắt đầu chuỗi mới)
+3   u8  last_y
+4   u8  last_col
+5   u8  is_16px       (0=8px, 1=16px, 2=11px Battle, 3/4=12px Craft/Hear)
+6   u16 last_pal
+8   u16 cur_slot      (slot tile hàng trên)
+10  u16 cur_slot_b    (slot tile hàng dưới khi font cao > 8px)
+12  u16 last_cursor   (con trỏ tìm kiếm vòng round-robin)
+14  u8  cache_valid   (0 = cần quét lại, 1 = dùng ngay in_use[64] đã cache!)
+15  u8  cached_mode   (0 = 2-plane 2bpp, 1 = 4bpp)
+16..+79 u8 in_use[64] (BITMASK 512 SLOT ĐANG BẬN = EWRAM shadow ∪ Live VRAM)
+80  u32 cached_sb     (địa chỉ screenblock hiện đang cache)
+84  u16 cached_base   (base_tile hiện đang cache)
+88  u8  btl_active    (trạng thái phụ khác nếu cần)
+92  u32 saved_sp      (lưu SP gốc của coroutine khi Pivot Stack)
```

---

### Lớp 2: Bất Biến Double-Buffer (Diệt 100% Lỗi Flip / Chớp Chữ Rác)

**Hai luật thép không bao giờ được phá vỡ:**

1. **Cấm tuyệt đối in-place reuse khi ghi vào EWRAM shadow:**
   - Chỉ cho phép tái sử dụng tại chỗ (xóa và viết lại đúng tile ở `[screenblock + idx]`) **khi và chỉ khi** đang ghi trực tiếp vào VRAM (`(screenblock >> 24) == 0x06`, tức không dùng double-buffer).
   - Nếu `screenblock` nằm trong EWRAM (`0x02xxxxxx`), **bắt buộc phải xin 1 slot mới hoàn toàn từ allocator**!
2. **Quét ĐÔI cả EWRAM Shadow LẪN Live VRAM khi dựng `in_use[64]`:**
   - **Pass 0:** Quét toàn bộ `0x500` byte (`32×20` ô) của **EWRAM shadow** (`[ctx + 0x44]`), bật bit cho mọi slot VWF đang nằm trong shadow.
   - **Pass 1:** Đọc địa chỉ **Live VRAM screenblock** (`[ctx + 0x08]`, dạng `0x0600xxxx`). Nếu khác Pass 0, quét tiếp toàn bộ `0x500` byte của Live VRAM và **OR thêm** vào chính `in_use[64]`.
   - **Kết quả:** Một slot chỉ có bit `= 0` khi **cả màn hình đang hiển thị lẫn bản nháp sắp DMA đều KHÔNG dùng nó**. Không thể nào xảy ra chuyện ghi đè pixel lên chữ đang hiển thị trước VBlank!

---

### Lớp 3: Cache Bitmask `in_use[64]` + Nhảy Cóc 8 Slot + Xóa 32-Bit (Tăng Tốc 200× — Hết Hẳn Lag & Delay)

Đây là bí quyết biến một menu lag 0.7 giây thành mượt 60 FPS tức thì:

1. **Fast-Path Cache Check (O(1)):**
   Mỗi lần `mv_alloc_tile()` được gọi, kiểm tra đúng 4 điều kiện:
   ```text
   if cache_valid == 1
      && cached_mode == mode
      && cached_sb == screenblock
      && cached_base == base_tile:
         -> BỎ QUA HOÀN TOÀN VIỆC QUÉT 2048 Ô! Nhảy thẳng vào tìm bit 0!
   ```
2. **Đánh dấu bận ngay khi cấp phát (Write-Through Invariant):**
   Ngay khi tìm thấy slot rảnh `c`:
   - Bật ngay `in_use[c >> 3] |= (1 << (c & 7))`.
   - Lưu `last_cursor = (c + 1) % pool_limit`.
   - Nhờ vậy, các ký tự tiếp theo không bao giờ đụng lại slot vừa cấp, và ta **không phải quét lại screenblock trong suốt ~300–400 tile liên tiếp**!
3. **Rescan Tự Động Chỉ Khi Cache Đầy (`mva_full`):**
   - Chỉ khi đi hết cả `pool_limit` mà mọi bit đều `1` (tức đã cấp hết các slot rảnh kể từ lần quét trước):
     - Nếu lượt này chưa quét (`did_scan == 0`): nhảy về `mva_do_scan` quét lại **1 lần duy nhất** từ `EWRAM Shadow ∪ Live VRAM` (lúc này mọi trang cũ đã qua VBlank sẽ tự động được giải phóng hàng loạt!), bật `did_scan = 1` và tìm lại!
     - Tần suất quét chậm giảm từ **1 lần / 1 tile** xuống còn **~1 lần / 300–400 tile**!
4. **8-Slot Byte-Skip & 32-Bit Word Clear:**
   - Trong vòng tìm slot rảnh: đọc cả byte `b = in_use[c >> 3]`. Nếu `b == 0xFF` và `(c & 7) == 0`, nhảy cóc `c += 8` luôn (tìm slot rảnh trong **~1–3 vòng lặp**!).
   - Khi xóa sạch tile 32 byte vừa cấp phát: dùng **`ldr`/`str` 32-bit** (8 vòng) thay vì `ldrh`/`strh` 16-bit (16 vòng) → nhanh gấp đôi.

#### Bảng Đo Thực Tế Hiệu Năng (GBA 16.78 MHz · 280,896 cycles/frame)

| Công đoạn (1 lần vẽ lại full menu ~150 tile) | Trước tối ưu (Quét lại mỗi tile) | Sau tối ưu (Cached Bitmask + Fast Blit) | Cải thiện |
|---|---|---|---|
| Quét `screenblock` (Shadow + VRAM) | ~150 lần × 2,048 ô ≈ **4,800,000 cycles** | **0 hoặc 1 lần** ≈ **32,000 cycles** | **~150×** |
| Tìm slot rảnh + xóa tile | ~250,000 cycles | ~12,000 cycles (byte-skip + 32-bit clear) | **~20×** |
| Blit pixel glyph (`mv_blit_slot`) | ~550,000 cycles (push/pop trong vòng cột) | ~26,000 cycles (0 push/pop, early-exit) | **~21×** |
| **Tổng thời gian / lần chuyển option** | **~5.6M cycles (20–40 frame ≈ 0.35–0.7s lag!)** | **~70K cycles (~0.25 frame < 5 ms → 60 FPS!)** | **~80×–200×** |

---

### Lớp 4: Tối Ưu Vòng Lặp Blitter (`mv_blit_slot`) — 0 `push/pop` Trong Inner Loop

Ba tối ưu bắt buộc trong hàm vẽ từng pixel 2bpp/4bpp:
1. **Dùng sạch thanh ghi cao `r8..r11`:** Giữ `r11 = tile_base`, `r9 = plane_shift` (0 hoặc 2), `r8 = row_base`, `r10 = col` → **không có bất kỳ lệnh `push`/`pop` hay truy cập stack nào** bên trong vòng lặp cột `mvb_col`!
2. **Hoist `row_base` + bỏ qua dòng trống:**
   - Kiểm `ldrh r7, [glyph_ptr, row*2]; cmp r7, #0; beq mvb_next_row` → các dòng trống trên/dưới ký tự (rất nhiều ở chữ thường `a, c, e, o, n`) bị bỏ qua ngay trong 3 chu kỳ!
   - Tính `row_base = tile_base + dst_y * 4` **1 lần cho cả hàng** thay vì tính lại cho từng pixel.
3. **Hai điểm thoát sớm (Early Exit) trong vòng lặp cột:**
   - Ngay khi `dx = x_off + col >= 8` → `bge mvb_next_row` (vì `dx` tăng đơn điệu, các cột sau chắc chắn ra ngoài tile).
   - Sau `lsrs r7, r7, #2`: cờ Z tự bật khi các pixel còn lại bên phải hàng đều bằng `0` → **`beq mvb_next_row` thoát ngay!** (Với chữ hẹp như `i, l, t, r`, chỉ chạy 2–4 cột thay vì 8 cột!).

---

### Lớp 5: Cô Lập & Mở Rộng VRAM Pool (Diệt 100% Overlap / Đè Font / Đè BG)

**Công thức chọn kích thước pool an toàn cho Double-Buffer:**
$$\text{Pool\_Slots} \ge 1.6 \times \text{Max\_Simultaneous\_Text\_Tiles\_On\_Screen}$$

Và **bắt buộc phải vẽ bản đồ VRAM của từng cảnh** (mở mGBA → *Tools → View Tiles / View Map*) trước khi chọn dải `tile_id`:

- **Pause / Overworld / Shop / Paopei Box (`mode == 0`, 2bpp packed 2-plane trong 4bpp tile):**
  - Vùng cấm: `tid 0..127` (chứa font tĩnh gốc + **tile space `0x95` của `ClearRect` ở `tid=21 Plane 1`** — đụng vào đây là toàn màn hình biến thành chữ rác!) và `0x0600B000..` (viền cửa sổ `ARC1[0xAE]` / `ARC0[7]`).
  - Vùng pool sạch: **`tid = 128..383` × 2 plane = 512 slot độc lập** (`0x06009000..0x0600AFFF`), ánh xạ `slot = (tid - 128) | (plane << 8)`.
- **Battle UI (`mode == 1`, 4bpp, `SBB = 15`):**
  - Vùng cấm: `tid = 0` (ô trong suốt), `tid = 192..255` (`ARC1[0xAD]` viền cửa sổ ở `0x06009800..0x06009FFF`), và **`CBB3` (`0x0600C000..0x0600FFFF`)** vì `BG1CNT=0x0C0E` dùng `CBB3` vẽ vách đá nền Battle!
  - Vùng pool sạch (nằm trọn 100% trong `CBB2`): **431 slot tách 2 mảnh**:
    - `slot 16..255` → `tid = 272..511` (`0x0600A200..0x0600BFFF`)
    - `slot 256..446` → `tid = 1..191` (`0x06008020..0x060097FF`)
  - Mức đỉnh trong Battle (4 Party Card + Command + 8 Skill + Desc + MP + double-buffer) ≈ `331` tile → còn dư **100+ slot dự phòng**, không bao giờ bị đè card Marin/Paohei hay đè BG1!
- **GC Link (`mode == 1`, `SBB = 31`):**
  - Giữ gọn **176 slot** (`16..191`), dừng đúng trước `ARC0[7]` ở `0x0600B800`.

---

### Lớp 6: Diệt 1-Frame Flash, Bóng Ma Chữ Cũ & Tràn Stack Coroutine

1. **Chuyển màn hình phủ kín (không chớp rác 1 frame — `BUG-109`):**
   ```text
   OpenWin(new_win_left)
   OpenWin(new_win_right)
   VBlank(1)                 // Ép DMA đẩy cửa sổ xanh trống lên Live VRAM NGAY!
   MENU_VWF_RAM.cache_valid = 0  // Hủy cache để lần cấp tile đầu quét thấy Live VRAM đã sạch!
   PrintAllMenuText()
   ```
   > **Tại sao hiệu quả?** Vì sau `VBlank(1)`, toàn bộ tile của cửa sổ cũ (vd `Win[0]`) đã biến mất khỏi **Live VRAM**. Màn mới có thể lấy lại toàn bộ 512 slot ngay lập tức mà màn hình không hề lóe 1 frame rác nào!

2. **Chuyển option trên cùng 1 khung cố định (không bóng ma chữ cũ — `BUG-077`, `BUG-083`, `BUG-093`, `BUG-095`):**
   - Trước khi in chuỗi mới đè lên vùng thay đổi liên tục (`Win[6]` Command khi bấm B, `Win[12]` `MP 00`, `Win[10]`/`Win[11]` Battle Status, hàng 7 `Win[14]` tên vũ khí): **luôn gọi `ClearWin(wid)` hoặc điền lại tile nền xanh (`0xB0CB`) cho cả hàng** trước khi gọi hàm in VWF.

3. **Stack Pivot chống Freeze Coroutine (`BUG-085`):**
   ```arm
   menu_vwf_char:
       push {r4, r5, lr}             @ Chỉ tốn đúng 12 byte trên stack coroutine gốc!
       ldr  r4, =MENU_VWF_RAM
       mov  r5, sp
       str  r5, [r4, #92]            @ Lưu SP gốc của coroutine
       ldr  r4, =0x0203FFFC          @ Chuyển sang stack EWRAM riêng (344 byte)
       mov  sp, r4
       ...                           @ Thoải mái gọi mv_alloc_tile & mv_blit_slot
       ldr  r4, =MENU_VWF_RAM
       ldr  r5, [r4, #92]
       mov  sp, r5                   @ Phục hồi SP gốc của coroutine
       pop  {r4, r5, pc}
   ```

---

## 3. Blueprint Pseudocode Chuẩn (Dùng Ngay Cho Dự Án Sau)

```c
// Gọi mỗi lần cần 1 tile VWF tại (sx, sy) trên screenblock (shadow hoặc VRAM)
int mv_alloc_tile(int sx, int sy, bool preserve) {
    u16 *cell = &screenblock[sy * 32 + sx];

    // 0. Nếu là dòng nén pixel-Y (11px/12px) và ô đã là tile VWF -> giữ nguyên pixel cũ để composite
    if (preserve && is_vwf_tile(*cell))
        return decode_slot(*cell);

    // 1. Chỉ cho phép tái sử dụng tại chỗ khi ghi TRỰC TIẾP vào VRAM (KHÔNG double-buffer!)
    if (is_direct_vram(screenblock) && is_same_pal_vwf_tile(*cell, cur_pal)) {
        int s = decode_slot(*cell);
        clear_tile_32bit(s);
        return s;
    }

    // 2. Fast-path cache check (O(1))
    bool did_scan = false;
    if (!ram.cache_valid || ram.cached_mode != mode
        || ram.cached_sb != screenblock || ram.cached_base != base_tile) {
    rescan:
        memset_u32(ram.in_use, 0, 64);
        scan_screenblock_into_bitmask(screenblock, ram.in_use);          // Pass 0: EWRAM shadow
        if (live_vram_sb != screenblock && is_direct_vram(live_vram_sb))
            scan_screenblock_into_bitmask(live_vram_sb, ram.in_use);     // Pass 1: Live VRAM!
        ram.cache_valid = 1;
        ram.cached_mode = mode;
        ram.cached_sb   = screenblock;
        ram.cached_base = base_tile;
        did_scan = true;
    }

    // 3. O(1) amortized search với 8-slot byte-skip
    int c = ram.last_cursor, tried = 0;
    while (tried < pool_limit) {
        if ((c & 7) == 0 && ram.in_use[c >> 3] == 0xFF) {
            c = wrap_slot(c + 8); tried += 8; continue;  // Nhảy cóc 8 slot bận!
        }
        if ((ram.in_use[c >> 3] & (1 << (c & 7))) == 0) {
            ram.in_use[c >> 3] |= (1 << (c & 7));        // Đánh dấu bận NGAY (Write-Through)!
            ram.last_cursor = wrap_slot(c + 1);
            *cell = encode_tile_entry(c, cur_pal);
            clear_tile_32bit(c);                         // 8 lệnh str 32-bit
            return c;
        }
        c = wrap_slot(c + 1); tried++;
    }

    // 4. Cache đầy -> chỉ rescan đúng 1 lần rồi tìm lại!
    if (!did_scan) goto rescan;
    return fallback_slot();
}
```

---

## 4. Checklist Chẩn Đoán Nhanh Khi Gặp Lỗi Menu VWF Ở Game Mới

1. **Bấm D-pad bị khựng/delay?** → Kiểm xem `mv_alloc_tile` đã bật **cache `in_use[64]`** chưa, có bị reset `cache_valid = 0` nhầm ở mỗi chuỗi/mỗi ký tự không, và vòng blit pixel có còn `push/pop` trong inner loop không.
2. **Đổi option thấy nháy chữ rác 1 frame rồi hết?** → 99% là quên **Pass 1 quét Live VRAM** hoặc đang cho phép **in-place reuse trên EWRAM shadow**; nếu xảy ra lúc mở màn mới thì thêm **`VBlank(1)` + `cache_valid = 0`** ngay sau `OpenWin`.
3. **Cuộn nhiều trang hoặc mở popup làm rác chữ / rác nền cố định?** → Mở VRAM Viewer đo tổng số tile đang dùng đồng thời, kiểm tra **pool ≥ 1.6× peak** và xác nhận dải `tid` không chạm tile `0`, tile space của `ClearRect`, viền cửa sổ hay charblock của `BG0/BG1/BG2`.
4. **Đổi sang dòng ngắn hơn còn sót ký tự đuôi?** → Gọi `ClearWin` / tô lại tile nền xanh cho vùng đó trước khi in chuỗi mới.
5. **Treo máy ngẫu nhiên khi menu/battle vẽ nhiều chữ?** → Kiểm tra độ sâu stack coroutine; áp dụng ngay **Stack Pivot sang EWRAM riêng**.
