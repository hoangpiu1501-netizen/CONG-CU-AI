"""Local browser QA; optional real-time screen recording with burnt-in captions.

Developer dependency: pip install -r requirements-dev.txt; uses the installed Chrome.
Run from the repo root as a module, with the app serving on 127.0.0.1:8000:
  python -m scripts.browser_demo            screenshots in evidence/ and evidence/browser_check.json
  python -m scripts.browser_demo --record   media/demo-ck11.webm + .srt (needs PLAYWRIGHT_BROWSERS_PATH=runtime/pw;
                                            playwright install ffmpeg)
"""
import argparse
import json
import os
import time
from io import BytesIO
from pathlib import Path
from docx import Document
from playwright.sync_api import sync_playwright
from app.docx_tools import build_docx

ROOT=Path(__file__).resolve().parents[1]
DEMO_DRAFT=dict(kind='notice',title='Kế hoạch nhân sự (mô phỏng)',agency='TRƯỜNG ĐẠI HỌC MÔ PHỎNG',location='Hà Nội',
                date='2026-11-27',recipient='Các đơn vị',body='Nội dung mô phỏng.',signer='HIỆU TRƯỞNG')
def stamped_docx():
    """A synthetic DOCX carrying a classification stamp, to show that the system refuses it."""
    d=Document(BytesIO(build_docx(DEMO_DRAFT)));d.paragraphs[0].insert_paragraph_before('TỐI MẬT')
    out=BytesIO();d.save(out);return out.getvalue()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--record',action='store_true');args=ap.parse_args()
    out=ROOT/'media';out.mkdir(exist_ok=True)
    evidence=ROOT/'evidence';evidence.mkdir(exist_ok=True)
    os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH',str(ROOT/'runtime/pw'))
    errors=[];cues=[];started=time.monotonic()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True)
        opts={'viewport':{'width':1440,'height':960},'device_scale_factor':1}
        if args.record:
            opts.update(record_video_dir=str(ROOT/'tmp/video'),record_video_size={'width':1440,'height':960})
        ctx=browser.new_context(**opts);p=ctx.new_page();p.on('pageerror',lambda e:errors.append(str(e)))
        def cue(text):
            cues.append((time.monotonic()-started,text))
            if args.record:
                p.evaluate('''text=>{let e=document.getElementById('demo-caption');if(!e){e=document.createElement('div');e.id='demo-caption';document.body.append(e);const s=document.createElement('style');s.textContent='#toast{bottom:96px!important}';document.head.append(s)}e.textContent=text;Object.assign(e.style,{position:'fixed',bottom:'12px',left:'12%',right:'4%',padding:'13px 22px',background:'#102b24f5',color:'#fff',font:'18px Segoe UI',textAlign:'center',zIndex:9999,borderRadius:'8px',pointerEvents:'none',border:'1px solid #9bb39a'})}''',text)
                p.wait_for_timeout(14000)
        def nav(name):
            keys={'Tổng quan':'home','Soạn dự thảo':'draft','Kiểm tra thể thức':'check','Tra cứu căn cứ':'rag','Trình duyệt':'workflow','Sổ văn bản':'registry','Nhật ký & nhắc việc':'audit'}
            p.locator('nav button[data-go="'+keys[name]+'"]').click()
        def open_latest():p.locator('[data-doc]').first.click();p.locator('dialog[open]').wait_for()
        p.goto('http://127.0.0.1:8000');p.get_by_role('button',name='Vào bản demo').click()
        p.get_by_role('heading',name='Chào bạn, bắt đầu một ngày hiệu quả.').wait_for()
        cue('CK11 · Văn Thư AI. Trợ lý soạn thảo và kiểm tra thể thức; mọi dữ liệu trong demo đều mô phỏng.')
        p.screenshot(path=str(evidence/'ui-overview.png'),full_page=True)
        nav('Soạn dự thảo');p.locator('#title').fill('Thông báo tập huấn văn thư — demo CK11')
        cue('Bước 1: chọn một trong bốn mẫu và nhập cơ quan, ngày, nơi nhận cùng nội dung cần soạn.')
        p.locator('#ai-generate').click();p.locator('#generation-status').get_by_text('Chế độ mẫu',exact=False).wait_for()
        cue('Khi chưa có Ollama, hệ thống dùng mẫu và giữ nguyên nội dung đầu vào. Không giả kết quả LLM.')
        p.locator('#agent-propose').click();p.locator('#confirm-agent').wait_for()
        cue('Agent chỉ lập đề nghị. Người dùng xem toàn bộ nội dung trước khi xác nhận; token có hạn năm phút.')
        p.locator('#confirm-agent').click();p.locator('dialog[open]').wait_for(state='hidden')
        p.locator('[data-doc]').first.wait_for();doc_id=p.locator('[data-doc]').first.get_attribute('data-doc')
        cue('Sau xác nhận mới tạo dự thảo. Người soạn có thể mở, sửa và tải tệp DOCX gắn nhãn AI hỗ trợ.')
        nav('Kiểm tra thể thức');p.locator('#sample').select_option('VB001.docx');p.locator('#check-sample').click()
        p.locator('.issue').first.wait_for();assert 'MARGIN_LEFT' in p.locator('#check-result').inner_text()
        p.screenshot(path=str(evidence/'ui-check.png'),full_page=True)
        cue('Bước 2: kiểm tra DOCX. Mẫu này sai lề trái; ứng dụng nêu vị trí section và mục viện dẫn Nghị định 30.')
        p.locator('#file').set_input_files(files=[{'name':'ke-hoach-nhan-su.docx','mimeType':'application/vnd.openxmlformats-officedocument.wordprocessingml.document','buffer':stamped_docx()}])
        p.locator('#check-btn').click();p.locator('#toast.error').wait_for();assert 'không nhận văn bản mật' in p.locator('#toast').inner_text()
        cue('Tệp có dấu độ mật bị từ chối trước khi kiểm tra: không lưu tệp, nhật ký ghi lần từ chối. Không đưa văn bản mật vào hệ thống.')
        nav('Tra cứu căn cứ');p.locator('#question').fill('Lề trái văn bản bao nhiêu mm?');p.locator('#rag-form button').click()
        p.locator('.source').wait_for();assert '30–35' in p.locator('.answer').inner_text()
        p.screenshot(path=str(evidence/'ui-rag.png'),full_page=True)
        cue('Bước 3: tra cứu có nguồn. Câu trả lời được trích xuất từ kho đã biên soạn, kèm liên kết tài liệu gốc.')
        p.locator('#question').fill('Quy chế cũ 2024 hạn duyệt 72 giờ');p.locator('#rag-form button').click()
        p.locator('#rag-result .warning').wait_for()
        cue('Tài liệu nội bộ cũ có cảnh báo hết hiệu lực. Câu không đủ căn cứ được từ chối, không tự suy đoán.')
        nav('Trình duyệt');open_latest();p.locator('#move-doc').click();p.locator('dialog[open]').wait_for(state='hidden')
        cue('Bước 4: người soạn trình kiểm soát. Các bước và quyền được kiểm tra phía máy chủ, không chỉ ở giao diện.')
        p.locator('#role').select_option('reviewer');p.wait_for_timeout(700);open_latest();p.locator('#move-doc').click()
        p.locator('dialog[open]').wait_for(state='hidden')
        cue('Người kiểm soát đọc nội dung và duyệt. Có thể trả lại kèm lý do; không được bỏ qua thứ tự.')
        p.locator('#role').select_option('leader');p.wait_for_timeout(700);open_latest();p.locator('#move-doc').click()
        p.locator('dialog[open]').wait_for(state='hidden')
        cue('Lãnh đạo chấp thuận dự thảo. Ứng dụng không ký, đóng dấu hoặc phát hành; DOCX vẫn là dự thảo.')
        p.locator('#role').select_option('clerk');p.wait_for_timeout(700);nav('Sổ văn bản');p.locator('#reg-doc').select_option(doc_id)
        p.locator('#register').click();p.wait_for_timeout(700)
        cue('Bước 5: văn thư cấp số văn bản đi sau chấp thuận. Giao dịch và UNIQUE chống trùng, kể cả yêu cầu đồng thời.')
        p.locator('#incoming-form').wait_for()
        for key,value in [('sender','Sở Nội vụ (mô phỏng)'),('original_number','125/SNV-VP'),('issued_on','2026-11-20'),
                          ('received_on','2026-11-23'),('subject','V/v hướng dẫn công tác văn thư năm 2027')]:
            p.locator('#in-'+key).fill(value)
        p.locator('#register-incoming').click();p.get_by_text('125/SNV-VP · Sở Nội vụ').wait_for()
        p.screenshot(path=str(evidence/'ui-registry.png'),full_page=True)
        p.get_by_text('125/SNV-VP · Sở Nội vụ').scroll_into_view_if_needed()
        cue('Văn bản đến từ cơ quan khác: ghi cơ quan gửi, số và ký hiệu gốc, ngày đến; cấp số đến tự động, gửi lại không cấp số mới.')
        nav('Nhật ký & nhắc việc');p.locator('#run-reminder').click();p.wait_for_timeout(400);p.locator('#run-reminder').click();p.wait_for_timeout(400)
        cue('M9: tác vụ nhắc việc chạy lại an toàn, ngoại lệ vào hàng đợi. Audit ghi lại người và hành động.')
        nav('Tổng quan')
        cue('Bằng chứng: 40 DOCX, 30 câu hỏi vàng, 50 yêu cầu cấp số đồng thời. Kết quả mô phỏng không thay kiểm định thực tế.')
        if args.record:
            p.wait_for_timeout(3000)
        else:
            p.set_viewport_size({'width':390,'height':844});p.screenshot(path=str(evidence/'ui-mobile.png'),full_page=True)
            assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth'), 'mobile horizontal overflow'
        video=p.video;duration=time.monotonic()-started
        ctx.close()
        if args.record and video:video.save_as(str(out/'demo-ck11.webm'))
        browser.close()
    assert not errors,errors
    if args.record:
        def stamp(v):
            ms=int(v*1000);return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
        (out/'demo-ck11.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t)} --> {stamp(cues[i+1][0] if i+1<len(cues) else duration)}\n{text}' for i,(t,text) in enumerate(cues))+'\n',encoding='utf-8')
    (evidence/('video_check.json' if args.record else 'browser_check.json')).write_text(json.dumps({'ok':True,'page_errors':errors,'recording':args.record,'duration_seconds':round(duration,2),'viewport':'1440x960','mobile_checked':not args.record,'cues':len(cues)},indent=2),encoding='utf-8')
    print('Browser verification passed; recording='+str(args.record)+'; duration='+str(round(duration,1)))
if __name__=='__main__':main()
