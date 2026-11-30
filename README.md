# Day 16 · Đề C · Chọn mẫu đa dạng trong ngân sách gán nhãn

**Mã nhóm (`group_id`):** `2A202603305`

So sánh hai cách chọn cùng số ảnh. Đo mức đa dạng và xem mỗi cách còn giữ được bao nhiêu mẫu khó. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề C. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Chốt `K` trong khoảng **15–25 ảnh** và dùng cùng kho cho cả hai cách. Đối chứng có thể chọn ngẫu nhiên hoặc chỉ chọn theo điểm tin cậy thấp.
- Điền `evidence/selected.csv`. Ghi `method=baseline` hoặc `method=proposed`, đánh `rank` từ 1 đến `K` cho mỗi cách. `verified=true` khi đã xác minh ảnh là mẫu khó, `false` khi đã kiểm và ảnh không khó. Dùng `scene_id=unknown` nếu chưa xác định được cảnh.
- Trong `evidence/pairs.csv`, cả `left_id` và `right_id` phải có trong `selected.csv` với cùng `method`. Ghi mỗi cặp một lần. Cùng cách lấy và kiểm cặp cho hai phương pháp. Nếu chỉ kiểm một phần, ghi số cặp đã kiểm của mỗi cách.
- Báo số nhóm cảnh, số cặp gần trùng trên số cặp đã kiểm và tỷ lệ mẫu khó. Hiển thị các ảnh đã chọn bằng tư liệu được phép chia sẻ. Dùng nhãn hoặc nhận xét độc lập để kiểm chứng độ đa dạng.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "2A202603305",
  "track": "C",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "image",
    "baseline": {
      "name": "Chọn ngẫu nhiên",
      "seed": 16
    },
    "proposed": {
      "name": "Chọn từ nhiều cụm ảnh",
      "seed": 16
    },
    "split_rule": "Cả hai cách chọn từ cùng kho ứng viên.",
    "verification_rule": "Dùng nhãn xem lại bằng mắt để xác nhận cảnh và các mẫu khó.",
    "k": 15,
    "pair_review_rule": "Lấy cùng số cặp theo một quy tắc cho mỗi cách rồi kiểm bằng mắt.",
    "hard_sample_rule": "Mẫu khó có đối tượng mục tiêu bị che khuất một phần."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
img-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

Bảng `selected.csv` trích hai dòng đầu của mỗi cách. Với `K=15`, tiếp tục điền hạng 3 đến 15 cho mỗi cách, rồi thêm các cặp thực sự đã kiểm.

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference,scene_id
baseline,1,img-01,true,README.md,scene-01
baseline,2,img-02,false,README.md,scene-01
proposed,1,img-16,true,README.md,scene-08
proposed,2,img-17,false,README.md,scene-09
```

`evidence/pairs.csv`

```csv
method,left_id,right_id,near_duplicate,reference
baseline,img-01,img-02,true,README.md
proposed,img-16,img-17,false,README.md
```

Trong các dòng minh họa, cặp đối chứng gần trùng còn cặp đề xuất không gần trùng. Tính tỷ lệ mẫu khó và số nhóm cảnh sau khi điền đủ danh sách của hai cách.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

[Nêu phạm vi, giả thuyết, ít nhất một tài liệu kỹ thuật đáng tin cậy đã đọc và lý do chọn phương pháp.]

### Dữ liệu và quyền sử dụng

[Nêu lý do chọn dữ liệu, cách chia tập, số mẫu hoặc số cảnh và những giới hạn. Ghi quyền của dữ liệu, nhãn và mô hình nếu dùng. Nếu tự thu dữ liệu, mô tả cách xin đồng ý, bảo vệ người tham gia và giới hạn quyền xem. Ghi rõ nguồn nếu dùng dữ liệu diễn cảnh hoặc mô phỏng.]

### Cài đặt và chạy lại

**Môi trường:** Python 3.11.0, torch 2.8.0 (CPU), torchvision 0.23.0, ultralytics 8.4.208 (`yolov8n.pt`), timm 1.0.31 (`vit_small_patch14_dinov2.lvd142m`), scikit-learn 1.6.1, numpy 2.4.6, pandas 2.2.3, pillow 11.1.0.

**Dữ liệu cần có:** thư mục `C/data/` không được đẩy lên git (xem `.gitignore`). Trước khi chạy, đặt 300 ảnh kho vào `data/pool/img-XXX.png` và nhãn vào `data/hard_labels.csv`. Danh sách ảnh và nguồn KITTI Raw của từng ảnh nằm trong `data_manifest.csv`.

**Thứ tự chạy** (trong thư mục `C/`):

```bash
python run_selection.py      # mù nhãn: embedding DINOv2 + điểm bất định YOLO → outputs/blind_*.csv
python populate_evidence.py  # mở nhãn sau khi đã chốt danh sách → evidence/selected.csv, evidence/pairs.csv, data_manifest.csv
python build_visuals.py      # vẽ evidence/grid_*.png và evidence/pairs_*.png
```

Cấu hình đọc từ `submission.json`: `K=20`, `seed=16` (KMeans của Proposed). Baseline tất định (`seed=null`). **Bước demo chạy lại:** `python run_selection.py` rồi so `outputs/blind_selected.csv` với `evidence/selected.csv`. Với cùng seed thì danh sách phải trùng khớp.

### Đối chứng và kết quả

**Điều kiện so sánh:** cả hai cách chọn cùng `K=20` ảnh từ cùng kho 300 ảnh KITTI (10 drive). Lúc chọn không đọc nhãn. Đơn vị đếm là **ảnh**. Nhóm cảnh tính theo `scene_id` = drive. Cặp gần trùng là Top-15 cặp có cosine similarity embedding cao nhất trong 190 cặp của mỗi cách, sau đó kiểm bằng mắt. Mẫu khó tính theo `H2_ge3_occluded` (≥ 3 đối tượng bị che khuất), có kiểm thêm bằng mắt.

- **Baseline:** Uncertainty-only, lấy Top-20 theo entropy độ tin cậy của YOLOv8n.
- **Proposed:** KMeans toàn kho trên embedding DINOv2 (20 cụm), mỗi cụm lấy 1 ảnh bất định nhất.

| Chỉ số | Baseline | Proposed | Tham chiếu |
| --- | --- | --- | --- |
| Số nhóm cảnh (`scene_id` duy nhất) ↑ | **3 / 10** drive | **10 / 10** drive | `evidence/selected.csv` |
| Tỷ lệ cặp gần trùng ↓ | **14 / 15 = 93,3%** | **1 / 15 = 6,7%** | `evidence/pairs.csv` |
| Tỷ lệ mẫu khó (`verified=true`) ↑ | **14 / 20 = 70,0%** | **10 / 20 = 50,0%** | `evidence/selected.csv` |
| *(Tham khảo)* Tỷ lệ mẫu khó cả kho | 107 / 300 = 35,7% | 107 / 300 = 35,7% | `data/hard_labels.csv` |

Baseline dồn 16/20 ảnh vào `drive_0051` (3 ảnh ở `drive_0023`, 1 ảnh ở `drive_0035`). Các ảnh này là những frame liên tiếp gần như giống nhau (ví dụ `img-239…img-261`). Proposed phủ đủ 10/10 drive và giảm cặp gần trùng từ 14 xuống 1. Đổi lại, tỷ lệ mẫu khó giảm 20 điểm phần trăm (14 → 10 ảnh), dù vẫn cao hơn tỷ lệ nền của kho (35,7%).

**Lưới ảnh đã chọn (4×5):**

| Baseline (Uncertainty-only) | Proposed (Cụm + bất định) |
| --- | --- |
| ![Baseline grid](C/evidence/grid_baseline.png) | ![Proposed grid](C/evidence/grid_proposed.png) |

Các cặp đã kiểm: [pairs_baseline.png](C/evidence/pairs_baseline.png) · [pairs_proposed.png](C/evidence/pairs_proposed.png).

### Phân tích lỗi và bước tiếp theo

**Ca sai 1: Proposed vẫn chọn 2 frame gần trùng của cùng một drive.** Cặp `img-205` (frame 169) và `img-207` (frame 192) đều thuộc `drive_0032`. Hai ảnh cách nhau 23 frame, cùng góc nhìn và cùng bối cảnh đường, nhưng KMeans đặt chúng vào hai cụm khác nhau (cụm 17 và cụm 2). Mỗi cụm lấy một ảnh nên cả hai đều được chọn. Đây cũng là cặp gần trùng duy nhất của Proposed (1/15). Cả hai ảnh đều **không** phải mẫu khó (`n_occluded` = 1 và 2), nên 2 suất trong ngân sách bị lãng phí. Nguyên nhân: embedding DINOv2 toàn ảnh nhạy với khác biệt nhỏ như vị trí xe hay ánh sáng. Với `K=20` cụm trên 300 ảnh, một drive dài có thể bị tách ra nhiều cụm.

**Ca sai 2: Ảnh bất định cao nhưng không khó.** `img-260` (`drive_0051`, frame 419) có `uncertainty_score=0,978` (hạng 2) nên **cả hai** cách đều chọn, nhưng ảnh chỉ có 1/3 đối tượng bị che (`H2_ge3_occluded=false`). Detector bất định vì có nhiều box nhiễu (30 box ở `conf=0,10`) do tram/van và bóng râm, không phải vì bị che khuất. Vậy độ bất định của YOLO là chỉ báo nhiễu cho định nghĩa "khó = che khuất".

**Giới hạn: ép đa dạng làm giảm tỷ lệ mẫu khó.** Trong kho, `drive_0028` (0/31) và `drive_0079` (0/11) **không có ảnh khó nào**. Khi Proposed phủ cả 10 drive, các ảnh `img-185`, `img-170` (0028) và `img-296` (0079) chắc chắn là `false`. Riêng 3 ảnh này đã chiếm 3/10 ảnh không khó của Proposed. Đây là đánh đổi có chủ đích giữa đa dạng và độ khó, không phải lỗi cài đặt.

**Bước tiếp theo:**

1. **Lọc gần trùng sau khi chọn:** loại ảnh có cosine > ngưỡng (ví dụ 0,9) với ảnh đã chọn, hoặc với ảnh cùng drive cách nhau < 30 frame, rồi lấy ảnh thay thế trong cùng cụm. Kiểm bằng cách đếm lại số cặp gần trùng trên Top-15.
2. **Phân bổ ngân sách theo độ bất định của cụm** thay vì chia đều mỗi cụm 1 ảnh: cụm có điểm bất định trung bình thấp nhận ít suất hơn. Mục tiêu là giữ ≥ 7/10 drive và tăng tỷ lệ mẫu khó lên ≥ 60%.
3. **Đổi tín hiệu "khó"**: dùng số box chồng lấp (IoU giữa các box > 0,3) thay cho entropy độ tin cậy để bắt đúng che khuất. Kiểm bằng cách so tương quan điểm mới với `n_occluded` trên toàn kho.
4. Chạy lại với nhiều seed (ví dụ 5 seed) để báo trung bình ± độ lệch, vì hiện chỉ có 1 lần chạy với `seed=16`.

### Demo và đóng góp

**Phân công (chia đều 5 thành viên, mỗi người khoảng 20%):**

| Thành viên | MSSV | Phụ trách | Sản phẩm |
| --- | --- | --- | --- |
| Nguyễn Thị Hồng Hạnh | 2A202603272 | Nghiên cứu, đặt vấn đề, thiết kế protocol: chọn Baseline/Proposed, định nghĩa mẫu khó `H2_ge3_occluded`, quy tắc kiểm cặp Top-15 | Mục *Vấn đề và nghiên cứu*, `submission.json` (`protocol`) |
| Lâm Hoài Kim Ngân | 2A202603305 | Dữ liệu và quyền sử dụng: lấy 300 ảnh từ 10 drive KITTI Raw, kiểm license, tính checksum, quản lý repo và README | `data_manifest.csv`, mục *Dữ liệu và quyền sử dụng*, `.gitignore` |
| Đặng Gia Tuấn | 2A202603067 | Cài đặt chọn mẫu mù nhãn: embedding DINOv2, điểm bất định YOLOv8n, KMeans `K=20`, `seed=16` | `run_selection.py`, `outputs/blind_*.csv` |
| Tạ Ngọc Huyền Trang | 2A202603251 | Mở nhãn sau khi chốt danh sách, kiểm bằng mắt mẫu khó và cặp gần trùng, tính 3 chỉ số so sánh | `populate_evidence.py`, `evidence/selected.csv`, `evidence/pairs.csv`, bảng *Đối chứng và kết quả* |
| Hoàng Minh Hải | 2A202603275 | Trực quan hóa và phân tích lỗi: vẽ lưới ảnh và các cặp đã kiểm, phân tích ca sai, đề xuất bước tiếp theo | `build_visuals.py`, `evidence/*.png`, mục *Phân tích lỗi và bước tiếp theo* |

**Bước đã demo:** chạy lại `python run_selection.py` trong thư mục `C/` với `K=20` và `seed=16`. Sau đó so `outputs/blind_selected.csv` với `evidence/selected.csv`: hai danh sách 20 ảnh của mỗi cách trùng khớp, chứng tỏ bước chọn tất định và không đọc nhãn.

**Giải thích một ca sai (Ca sai 1):** Proposed chọn cả `img-205` và `img-207` của `drive_0032`. Hai ảnh cách nhau 23 frame và gần như giống nhau, nhưng KMeans đặt chúng vào hai cụm khác nhau (17 và 2). Vì mỗi cụm lấy 1 ảnh nên cả hai đều được chọn. Cả hai đều không phải mẫu khó, nên 2/20 suất bị lãng phí. Cách sửa là lọc gần trùng sau khi chọn (bước tiếp theo số 1).

**Thử thách bổ sung:** không thực hiện.
