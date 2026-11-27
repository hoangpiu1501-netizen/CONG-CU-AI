"""Local browser QA; optional real-time screen recording with burnt-in captions.

Developer dependency: pip install playwright; use installed Chrome.
For recording: PLAYWRIGHT_BROWSERS_PATH=runtime/pw; playwright install ffmpeg.
"""
import argparse
import json
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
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
                p.evaluate('''text=>{let e=document.getElementById('demo-caption');if(!e){e=document.createElement('div');e.id='demo-caption';document.body.append(e)}e.textContent=text;Object.assign(e.style,{position:'fixed',bottom:'12px',left:'12%',right:'4%',padding:'13px 22px',background:'#102b24f5',color:'#fff',font:'18px Segoe UI',textAlign:'center',zIndex:9999,borderRadius:'8px',pointerEvents:'none',border:'1px solid #9bb39a'})}''',text)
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
        p.screenshot(path=str(evidence/'ui-registry.png'),full_page=True)
        cue('Bước 5: văn thư cấp số văn bản đi sau chấp thuận. Giao dịch và UNIQUE chống trùng, kể cả yêu cầu đồng thời.')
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
