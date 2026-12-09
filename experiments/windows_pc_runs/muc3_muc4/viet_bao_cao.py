"""Generate the compact main report and expandable full tables from Colab JSON."""
from pathlib import Path
import json
import re
from bao_cao_muc3 import sections as muc3_details
from tieu_de_bang import sections as muc4_details

Q=Path(__file__).resolve().parent
j=json.loads((Q/'KET_QUA.json').read_text(encoding='utf8'))
def meters(x,n=2,sign=False):
    if x is None: return '—'
    if round(x,n)==0: return f'{0.:.{n}f}'.replace('.',',')
    return f'{x:{("+" if sign else "")}.{n}f}'.replace('.',',').replace('-','−')
def ci(rec):
    return '['+'; '.join(meters(x,sign=True) for x in rec['ci'])+']' if all(x is not None for x in rec['ci']) else '—'
def delta(rec,n=2):
    return f"{meters(rec['mean'],n,True)} m {ci(rec)}"
def marks(rec):
    lo,hi=rec['ci']
    if lo is None or hi is None: return 'thiếu cặp có nghiệm'
    if hi < -1e-6: return 'KTC theo ảnh nằm dưới 0'
    if lo > 1e-6: return 'KTC theo ảnh nằm trên 0'
    if abs(lo)<=1e-6 or abs(hi)<=1e-6: return 'KTC theo ảnh chạm 0 ở độ chính xác hiển thị'
    return 'KTC theo ảnh chứa 0'
def mdjoin(lines):return '\n'.join(lines)+'\n'

out=['# Mục 3 và 4 - số mốc và thành phần bộ giải','',
     'Dùng độ sâu đã lưu. Quy tắc khóa từ trước trong [QUY_TAC.md](QUY_TAC.md). '
     'Colab chạy CPU một luồng. [Kết quả từng ảnh và từng ca](KET_QUA.json).','',
     '## Cổng tái lập','',
     '| Tập | Đề xuất / hằng số (m) | Mốc đối chiếu (m) | Lệch lớn nhất từng ảnh so với số lưu (m) |',
     '|---|---:|---:|---:|']
for key,title in [('bang2','Bảng 2'),('A','Bộ theo ảnh A'),('B','Bộ tối ưu B')]:
    if key in j['replay']:
        a,b=[j['replay'][key][s] for s in ('p24_late','hang')]
        out.append(f"| {title} | {meters(a['mean'],3)} / {meters(b['mean'],3)} | {meters(a['target'],3)} / {meters(b['target'],3)} | {meters(max(v['max_abs_vs_stored'] or 0 for v in (a,b)),7)} |")
if j['status']!='complete':
    out+=['','Dừng tại cổng tái lập hoặc không hoàn thành phép chạy.']+[f'- {x}' for x in j.get('failures',[])]
    (Q/'KET_QUA.md').write_text(mdjoin(out),encoding='utf8')
    raise SystemExit(2)

out+=['','Đạt ngưỡng 0,01 m trên cả ba tập. Bản sao bật đủ hai thành phần tái lập nghiệm của mã gốc. '
      'Tập B đã chọn mốc bằng vị trí tham chiếu, chỉ dùng để mô tả.','',
      '## Mục 3 - Đổi số mốc trên cùng ảnh','',
      '| Tập và cách dùng mốc | Đề xuất TB | Hằng số TB | PnP-H0 TB | Đề xuất − hằng số, KTC 95% | Đề xuất − PnP-H0, KTC 95% |',
      '|---|---:|---:|---:|---:|---:|']
modes={'full':'đủ 4–5 mốc','max_area':'3 mốc, diện tích pixel lớn nhất','all':'mọi bộ ba, TB trong ảnh'}
for key,name in [('bang2','Bảng 2 (15 ảnh)'),('lap_A','Tập A, phần giao đủ dữ liệu (11 ảnh)')]:
    table=j['muc3'][key]
    for mode,label in modes.items():
        rec=table['modes'][mode]
        mt=rec['metrics']
        values=[meters(mt[s]['image']['mean']) for s in ('p24_late','hang','pnp')]
        out.append(f"| {name}, {label} | "+" | ".join(values)+f" | {delta(rec['paired']['hang'])} | {delta(rec['paired']['pnp'])} |")
for key,title in [('bang2','Trên cùng 15 ảnh Bảng 2'),('lap_A','Trên 11 ảnh đủ dữ liệu của tập A')]:
    group=j['muc3'][key]
    x=group['changes']['max_area']
    y=group['changes']['all']
    out+=['',f'- **{title}**, khi từ đủ mốc xuống ba mốc, hiệu đề xuất − hằng số thay đổi **{delta(x)}** với quy tắc diện tích lớn nhất ({marks(x)}) và **{delta(y)}** khi lấy mọi bộ ba ({marks(y)}). Hiệu thay đổi âm nghĩa là đề xuất tương đối có lợi hơn so với hằng số.']
out+=['','- Trên Bảng 2, khi lấy mọi bộ ba, sai số tuyệt đối của cả đề xuất và hằng số đều tăng so với dùng đủ mốc. Hằng số tăng nhiều hơn. Mọi bộ ba được tính trung bình trong từng ảnh trước. Các phép chạy ba mốc dùng lại độ sâu đã lưu với đầu vào đầy đủ mốc, nên đối chiếu này đo ảnh hưởng của số mốc **ở bước giải hình học khi giữ độ sâu đầu vào**, chưa đo ảnh hưởng nếu suy luận Depth Pro lại cho từng bộ ba.',
      '- Tập A, B có ba vị trí đặt máy. Trên phần lặp lại, 11 ảnh đều là cùng ảnh chụp đã dùng ở Bảng 2 và chỉ có D6 cùng D9-a. D9-b không đủ độ sâu đã lưu để lặp lại. Trong Bảng 2, ba ảnh D9 có một tọa độ tham chiếu lân cận D9-a, được ghi riêng trong bảng vị trí vì khác tọa độ lưu. Các nhóm này không bổ sung kiểm chứng độc lập.',
      '- Ba quy tắc khám phá cho TB của đề xuất 3,74 m (góc trong nhỏ nhất lớn nhất), 4,89 m (cạnh ENU ngang ngắn nhất lớn nhất) và 6,49 m (diện tích ENU ngang lớn nhất) trên Bảng 2. Cần ảnh mới để kiểm chứng cách chọn mốc.']
for key,entry in j['coverage'].items():
    if not entry['included']:
        out.append(f"  - {key}: {entry['reason']}.")
out+=['','## Mục 4 - Bật/tắt thành phần của bộ giải','',
      'Mỗi số dưới đây là hiệu sai số ngang TB của cấu hình 24 muộn so với khi bật cả hai. '
      'Dấu dương nghĩa là sai số tăng sau khi tắt. KTC theo ảnh mang tính mô tả.','',
      '| Tập | Tắt nửa mặt phẳng | Tắt năm vòng bổ sung | Tắt cả hai |',
      '|---|---:|---:|---:|']
names={'bang2':'Bảng 2','A':'A, theo ảnh','B':'B, chọn bằng vị trí tham chiếu'}
for key,title in names.items():
    a=j['muc4'][key]['p24_late']
    out.append(f"| {title} | "+' | '.join(delta(a[f]['delta'])+f" ({len(a[f]['shifted'])} ảnh dịch >1 m)" for f in ('01','10','00'))+' |')
out+=['','- **Đọc riêng từng thành phần với 24 muộn.**']
for flag,title in [('01','Tắt nửa mặt phẳng'),('10','Tắt năm vòng bổ sung')]:
    parts=[]
    for key in names:
        row=j['muc4'][key]['p24_late'][flag]
        if row['delta']['n'] and row['same']==row['delta']['n']:
            parts.append(f"{names[key]} trùng nghiệm trên {row['same']}/{row['delta']['n']} ảnh có cặp hợp lệ")
        else:
            parts.append(f"{names[key]}: {marks(row['delta'])}")
    out.append(f"  - {title}. "+'. '.join(parts)+'.')
out+=['- Hiệu ứng lớn tập trung ở một số ảnh. Khi tắt nửa mặt phẳng với 24 muộn, IMG_3924 và IMG_3925 ở cùng D9-b tăng từ 1,27/0,27 m lên 44,64/43,43 m, xuất hiện ở cả A và B. Khi tắt năm vòng trên A, d6 (4), (6), (9) tăng từ 2,87/0,99/0,99 m lên 87,55/87,29/86,62 m. Trên Bảng 2, cả bốn nguồn giữ nghiệm trong ngưỡng 10⁻⁶ m cho mọi cặp có dữ liệu. Bảng chi tiết liệt kê từng ảnh và mọi tổ hợp. Depth Pro đầy đủ có dữ liệu đúng ảnh và nội tại ở 11/15 ảnh Bảng 2. Thiếu trên d9_8k_fullhd, d9_newest, d9_tang_3 và d9_xa_2. Kết quả đầy đủ ở Bảng 2 chỉ tính trên 11 ảnh có độ sâu.',
      '- Cờ nửa mặt phẳng điều khiển lọc điểm khởi tạo, giảm bước và điều kiện ưu tiên nghiệm ở cả đường chính và nhánh bỏ một mốc. '
      'Mã kiểm tra tại [dòng 2994](bo_giai_bat_tat.py#L2994), [3126](bo_giai_bat_tat.py#L3126), [3135](bo_giai_bat_tat.py#L3135), '
      '[3506](bo_giai_bat_tat.py#L3506), [3641](bo_giai_bat_tat.py#L3641), [3653](bo_giai_bat_tat.py#L3653). '
      'Năm vòng bổ sung được điều khiển tại [dòng 2992](bo_giai_bat_tat.py#L2992) và [3501](bo_giai_bat_tat.py#L3501).',
      '', '## Điểm chấm và giới hạn',
      '', '- Người dùng cho biết 15 ảnh đã được agent chấm lại và người dùng kiểm. Dấu vết trong QUY_TAC của nhãn xanh và KET_QUA.json.doi_diem xác nhận đợt xanh đổi điểm ở bảy ảnh D6. Bảng 2 dùng đợt xanh cho bảy ảnh đó và nhãn v2 cho tám ảnh còn lại. Hồ sơ hiện có không ghi một bộ điểm mới riêng cho cả 15 ảnh.',
      '- Số liệu đến từ tập phát triển và ít vị trí. Các khoảng theo ảnh không chứng minh khả năng tổng quát hóa. Tập B chọn mốc bằng vị trí tham chiếu. Cấu hình đề xuất vẫn dùng đúng ba mốc.', 
      '', '## Có nên đưa vào bài',
      '', 'Chỉ là bản nháp, chưa chèn.',
      '', '### Mục 3',
      '', 'Nên cân nhắc một bảng gồm ba chế độ số mốc trên cùng 15 ảnh Bảng 2, báo TB của đề xuất và hằng số, hiệu theo cặp và KTC của thay đổi. Các quy tắc khám phá có thể để ở phụ lục.',
      '', '“Trên cùng 15 ảnh, hiệu sai số giữa cấu hình đề xuất và độ sâu hằng số thay đổi −0,08 m khi chọn tam giác pixel lớn nhất (KTC 95% [−0,90; +0,89]) và −2,47 m khi tính trên mọi bộ ba (KTC 95% [−3,93; −1,22]). Khi dùng mọi bộ ba, sai số tuyệt đối tăng ở cả hai nguồn. Phép thử giữ độ sâu đã lưu và chỉ đổi tập mốc của bộ giải.”',
      '', '### Mục 4',
      '', 'Cân nhắc một bảng 2 × 2 cho cấu hình 24 muộn trên bộ A, kèm số ảnh có nghiệm dịch >1 m. Hai tập còn lại và các nguồn độ sâu khác giúp kiểm phạm vi kết luận, có thể để ở phụ lục.',
      '', '“Với bộ mốc theo ảnh và cấu hình 24 muộn, tắt nửa mặt phẳng làm nghiệm dịch hơn 1 m trên hai ảnh ở D9-b. Tắt các vòng bổ sung làm nghiệm dịch hơn 1 m trên ba ảnh ở D6. Các ca này làm tăng sai số trung bình của tập, và dữ liệu hiện có chưa cho biết mức ảnh hưởng ở vị trí mới.”',
      '', '## Câu trong bài hiện tại cần rà khi bổ sung',
      '', '- Mục 4.3, câu “Một cách giải thích có thể là các ràng buộc hình học đã chi phối bài toán khi có nhiều mốc, nhưng bài báo chưa có thí nghiệm riêng để khẳng định điều này.” Nếu đưa mục 3 vào, thay bằng kết quả hiệu theo cặp trên cùng ảnh, giới hạn ở độ sâu đã lưu; thí nghiệm chưa cô lập cơ chế hình học bên trong.',
      '- Mục 5, câu “đóng góp riêng của [ràng buộc nửa mặt phẳng] chưa được đánh giá bằng thực nghiệm” và mục hạn chế có câu tương tự. Khi đưa mục 4 vào, cập nhật bằng kết quả tắt riêng, nêu số ảnh đổi nghiệm và KTC theo ảnh.',
      '- Mục 4.4 phần hạn chế mô tả vai trò của năm vòng bổ sung. Cập nhật theo kết quả tắt vòng, nêu rõ tập và cấu hình có thay đổi. Các số trong Bảng 2–6 và Hình 5–7 thuộc giao thức hiện tại.',
      '', '## Bảng chi tiết',
      '', '<details><summary>Mục 3: thống kê đầy đủ, bộ ba khám phá và vị trí</summary>', '', muc3_details(j).strip(), '', '</details>',
      '', '<details><summary>Mục 4: mọi tổ hợp và từng ảnh có nghiệm dịch trên 1 m</summary>', '', muc4_details(j).strip(), '', '</details>',
      '', '## Tái lập',
      '', 'Chạy chuan_bi.py, sao_bo_giai.py trong thư mục này để dựng đầu vào và bản sao bộ giải. Gói Colab gồm đầu vào JSON, quy tắc và mã chạy. Giải nén rồi gọi python -B -u chay.py. Có thể dựng lại báo cáo bằng viet_bao_cao.py trên kết quả đã tải về.']
(Q/'KET_QUA.md').write_text(mdjoin(out),encoding='utf8')
print('Wrote',Q/'KET_QUA.md')



