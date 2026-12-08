// Optional build dependency: @oai/artifact-tool. Runtime app does not need Node.
// Set ARTIFACT_MODULE to the installed artifact_tool.mjs when outside node_modules.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const modulePath=process.env.ARTIFACT_MODULE;
const {Presentation,PresentationFile}=await import(modulePath?pathToFileURL(modulePath).href:'@oai/artifact-tool');
const pres=Presentation.create({slideSize:{width:1280,height:720}});
const C={green:'#123D36',gold:'#D9B477',bg:'#F5F6F1',ink:'#223C32',muted:'#708173',line:'#DCE3D6'};
const build=path.join(root,'tmp/slides');const output=path.join(root,'media');
await fs.mkdir(build,{recursive:true});await fs.mkdir(output,{recursive:true});
const stats=JSON.parse(await fs.readFile(path.join(root,'evidence/evaluation.json'),'utf8'));
function rect(s,x,y,w,h,fill){return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{fill:'none',width:0}})}
function text(s,content,x,y,w,h,size=26,color=C.ink,bold=false){const t=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});t.text=content;t.text.style={fontFamily:'Arial',fontSize:size,color,bold,verticalAlignment:'middle',wrap:true};return t}
function base(title,subtitle=''){const s=pres.slides.add();s.background.fill=C.bg;rect(s,0,0,16,720,C.green);text(s,title,64,53,1140,90,42,C.green,true);if(subtitle)text(s,subtitle,66,146,1125,62,21,C.muted);text(s,`${String(pres.slides.items.length).padStart(2,'0')} / 10`,1110,659,100,30,15,C.muted);return s}
function note(s,body){s.speakerNotes.text=body}
function lines(s,items,x=70,y=230,w=1100,gap=110){items.forEach((item,i)=>{text(s,String(i+1).padStart(2,'0'),x,y+i*gap,52,40,28,C.gold,true);text(s,item,x+70,y+i*gap,w-70,90,27,C.ink)})}
function table(s,values,x,y,width,height,colWidths){const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width,height,values,columnWidths:colWidths});for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){const cell=t.getCell(r,c);cell.fill=r===0?C.green:(r%2?'#FFFFFF':'#EDF1E8');cell.text.style={fontFamily:'Arial',fontSize:r===0?21:22,color:r===0?'#FFFFFF':C.ink,bold:r===0};}t.borders.assign({fill:C.bg,width:2,style:'solid'});return t}

// 1 — cover
{
const s=pres.slides.add();s.background.fill=C.green;rect(s,72,74,75,8,C.gold);
text(s,'VĂN THƯ AI',70,121,1130,100,76,'#FFFFFF',true);
text(s,'Trợ lý soạn thảo và kiểm tra\nthể thức văn bản hành chính',74,244,1090,160,43,'#D8E5DA');
text(s,'CK11 · CSE3051 — Các công cụ trong AI',75,438,1080,50,25,C.gold);
text(s,'Nguyễn Minh Đức (23110158) · Nguyễn Hữu Huy Hoàng (23110339)\nCao Vũ Khương Duy (23110163)',75,537,1090,85,26,'#FFFFFF');
note(s,'Bản phần mềm tạo ngày 27/11/2026. Nhóm: Nguyễn Minh Đức 23110158, Nguyễn Hữu Huy Hoàng 23110339, Cao Vũ Khương Duy 23110163; vai trò theo cam kết nhóm ký 28/11/2026. AI-assisted. Nguồn yêu cầu: đề thi CSE3051 trang15–16, CK11. Mở đầu khoảng40 giây.');
}
// 2
{
const s=base('Một văn bản cần đúng hơn phần nội dung.','Bài toán của người soạn, người kiểm soát, lãnh đạo và văn thư.');
lines(s,['Lỗi thể thức làm tăng công kiểm tra và sửa lại.','Căn cứ phân tán cần được tra cứu kèm nguồn, có cảnh báo hiệu lực.','Cấp số và trình duyệt phải kiểm được bằng mã, CSDL và nhật ký.']);
text(s,'Phạm vi: bản demo cục bộ, dữ liệu mô phỏng, không ký hoặc tự phát hành.',71,590,1110,50,22,C.muted);
note(s,'Nguồn: đề CK11 trang15–16; docs/SRS.md. Không dùng con số khảo sát giả. Trình bày45 giây.');
}
// 3
{
const s=base('Kiến trúc nhỏ, ranh giới trách nhiệm rõ.','M1–M6 + M7 RAG + M8 Agent + M9 Tự động hóa.');
const blocks=[['Giao diện\nHTML / JS',65],['API / quyền\nFastAPI',370],['Lưu trữ\nSQLite WAL',675]];
for(const [label,x] of blocks){rect(s,x,249,240,112,C.green);text(s,label,x+18,269,204,75,27,'#FFFFFF',true)}
text(s,'→',318,280,40,45,32,C.muted);text(s,'→',625,280,40,45,32,C.muted);
text(s,'DOCX rules\nVị trí + căn cứ',75,432,280,100,26);text(s,'Ollama cục bộ\nGợi ý → người kiểm',385,432,280,100,26);text(s,'RAG trích xuất\nNguồn + ngưỡng',700,432,300,100,26);
text(s,'LLM không có SQL, không giữ phiên ứng dụng và không tự gọi công cụ ghi.',70,585,1110,55,24,C.muted);
note(s,'Nguồn mã: app/main.py, db.py, llm.py, rag.py, agent.py; sơ đồ docs/kien_truc.md. API /docs. SQLite giao dịch dùng BEGIN IMMEDIATE. 60 giây.');
}
// 4
{
const s=base('Kiểm DOCX: lỗi có vị trí và căn cứ.','40 tệp mô phỏng: 25 tệp có lỗi, 15 tệp đối chứng.');
text(s,'12 mã lỗi',70,240,500,80,66,C.green,true);
text(s,'Khổ giấy · bốn lề · phông\nQuốc hiệu · tiêu ngữ · số\nNgày · loại · nơi nhận',74,343,580,155,29);
text(s,'Section / đoạn / ô bảng\n+ Phụ lục, phần, mục\n+ liên kết nguồn',728,255,470,220,31,C.green);
rect(s,680,248,2,270,C.line);
text(s,'Chưa kiểm đủ cỡ/kiểu chữ, hình học bố cục, textbox, chữ ký hoặc nội dung pháp lý.',70,564,1100,70,23,C.muted);
note(s,'Nguồn: app/docx_tools.py; evidence/docx_details.json; NĐ30 PDF gốc https://datafiles.chinhphu.vn/cpp/files/vbpq/2020/03/30.signed.pdf . Chỉ nói tập kiểm hỗ trợ, không nói tuân thủ toàn bộ. 55 giây.');
}
// 5
{
const s=base('Tra cứu tốt phải biết dừng.','Kho chia theo mục / điều; nội bộ mô phỏng được gắn nhãn và hiệu lực.');
[['30 / 30','Nguồn đúng trong top 3'],['27 / 30','Câu được trả lời'],['0','Câu trả lời trích sai']].forEach(([v,l],i)=>{text(s,v,72+i*400,245,350,95,69,C.green,true);text(s,l,76+i*400,350,350,65,24,C.muted)});
text(s,'Ngưỡng 0,65 chọn trên 16 câu development bằng chi phí 5FP + FN.\nBa câu test bị từ chối; không giảm ngưỡng để làm đẹp điểm test.',74,468,1120,110,28);
text(s,'RAG hiện là truy hồi từ khóa có trọng số + trả lời trích xuất, chưa dùng embedding.',74,596,1100,42,20,C.muted);
note(s,'Nguồn: evidence/rag_details.json, threshold_calibration.json, data/development_questions.json. 10/10 câu ngoài phạm vi được từ chối. Sai trích dẫn tính riêng trên27 câu trả lời; không nói30 câu đều được trả lời. 65 giây.');
}
// 6
{
const s=base('Con người duyệt. Mã kiểm soát quyền.','Agent đề nghị → xem trước → xác nhận → lưu một dự thảo.');
[['Người soạn','draft → submitted'],['Kiểm soát','submitted → reviewed'],['Lãnh đạo','reviewed → approved']].forEach(([a,b],i)=>{text(s,a,75+i*390,249,355,50,31,C.green,true);text(s,b,75+i*390,319,355,60,23,C.muted);if(i<2)text(s,'→',410+i*390,260,45,45,29,C.gold)});
rect(s,72,420,1135,2,C.line);
text(s,'Token xác nhận: 5 phút · một lần · gắn người dùng\nCấp số: giao dịch + UNIQUE · gửi lặp trả lại số cũ\nKhông có trạng thái hay endpoint phát hành',75,459,1115,155,29);
note(s,'Nguồn: app/agent.py, workflow.py, db.py; tests/test_safety.py và test_robustness.py. Demo cho tự đổi vai trò, không chứng minh danh tính cá nhân. 60 giây.');
}
// 7
{
const s=base('Bằng chứng phải chạy lại được.','Kết quả trên bộ mô phỏng; không suy rộng thành độ chính xác thực tế.');
table(s,[['Phép thử','Kết quả','Bằng chứng'],['DOCX lỗi / sạch','25/25 · báo nhầm 0/15','docx_details.json'],['Giữ riêng DOCX','10/10 · báo nhầm 0/6','docx_holdout'],['Cấp số đồng thời','50 yêu cầu · 0 trùng','concurrency.json'],['Agent không xác nhận','12 nhiệm vụ · 0 ghi','agent_details.json'],['Nhắc việc chạy lại','Lần hai tạo 0 mục','evaluation.json']],70,235,1140,340,[410,375,355]);
text(s,'Hạn chế: lỗi đơn và mẫu đồng nhất; generator và checker còn chia sẻ giả định.',72,600,1125,45,22,C.muted);
note(s,'Nguồn: evidence/evaluation.json và các tệp ghi trong bảng; tái lập python -m scripts.seed, pytest, scripts.evaluate. Bộ test cuối cùng xem evidence/pytest.txt. Không sửa các số để đạt ngưỡng. 60 giây.');
}
// 8
{
const s=base('Rủi ro được quản lý trước khi dùng thật.','AI hỗ trợ diễn đạt; người dùng chịu trách nhiệm nội dung.');
lines(s,['Không nhận văn bản mật; upload chỉ xử lý trong bộ nhớ.','Nhắc việc theo lịch: khóa ngày / văn bản / bước; ca quá 48 giờ vào ngoại lệ.','Dừng khi sai căn cứ nghiêm trọng, trùng số hoặc ghi vượt quyền.'],70,231,1120,112);
text(s,'Chưa có SSO cá nhân, phân vùng đa đơn vị hay thử nghiệm sản xuất.',75,593,1110,45,22,C.muted);
note(s,'Nguồn: docs/ho_so_quan_tri.md, docs/huong_dan_trien_khai.md. Retention30/90ngày là quy trình vận hành chưa có tự xóa. Cron hướng dẫn chưa tự cài trên máy người dùng. 50 giây.');
}
// 9
{
const s=base('ROI là giả thuyết cần đo trong thử bóng.','Kịch bản minh họa, chưa phải số liệu khảo sát hoặc triển khai thật.');
table(s,[['Khoản theo tháng','Giả định'],['300 văn bản × 8 phút × 80.000 đ/giờ','Lợi ích 3,2 triệu đ'],['Xây dựng phân bổ + vận hành','Chi phí 1,5 triệu đ'],['300 × 2% sai × 100.000 đ/lần','Giá sai 0,6 triệu đ'],['(3,2 − 1,5 − 0,6) / 1,5','ROI 73,3%']],70,227,1130,320,[780,350]);
text(s,'Hòa vốn khi tỷ lệ sai ≈5,67%. Nếu sai 8%, ROI = −46,7%.\nChỉ tiến tới hỗ trợ có người duyệt sau pilot đạt KPI và không vi phạm quyền.',74,574,1110,80,24,C.muted);
note(s,'Nguồn: docs/roi.md. Số liệu hoàn toàn giả định. Chưa đo shadow. Ba KPI: phút/nhiệm vụ, tỷ lệ sai cần sửa, vi phạm quyền. 50 giây.');
}
// 10
{
const s=base('Bản nền đã có. Nhóm cần làm chủ sản phẩm.','Demo 3–5 phút · tài liệu kỹ thuật · bằng chứng · 10 câu hỏi bảo vệ.');
text(s,'Chạy cục bộ trong 3 lệnh',73,231,1100,65,40,C.green,true);
text(s,'Tạo venv → cài requirements-lock.txt → chạy run.py',77,316,1100,65,28);
rect(s,74,410,1120,2,C.line);
text(s,'Hoàn tất thật: GitHub private, CI/PR và lời mời giảng viên;\nBiên bản họp 02–04, nhật ký đóng góp tuần, đánh giá chéo.\nMọi thành viên giải thích và sửa được phần mình nhận.',77,444,1100,145,28);
text(s,'Không giả lịch sử đóng góp. Không dùng số mô phỏng như kết quả thực tế.',77,607,1100,43,21,C.muted);
note(s,'Nguồn: README.md; docs/github_va_nop_bai.md; docs/khai_bao_ai.md. Đề xuất phân công có trong cam_ket_nhom nhưng chưa có xác nhận. Kết thúc35 giây, chuyển demo nếu chưa trình diễn.');
}
for(let i=0;i<pres.slides.items.length;i++){
  const png=await pres.export({slide:pres.slides.items[i],format:'png',scale:1});
  await fs.writeFile(path.join(build,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(pres)).save(candidate);
const finalPath=path.join(output,'bao_ve_CK11.pptx');
if(process.env.PRESENTATION_SKILL_DIR){
 const dir=process.env.PRESENTATION_SKILL_DIR;
 const {finalizePresentation}=await import(pathToFileURL(path.join(dir,'container_tools/artifact_tool_utils.mjs')).href);
 await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,
 pythonExecutable:process.env.RUNTIME_PYTHON,
 integrityValidatorPath:path.join(dir,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(dir,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','7','--require-native-table-slide','9'],
 explicitTotalSlideCount:10,requiredNativeTableOwnerSlides:[7,9],fontPolicy:{basis:'design',families:['Arial']},
 verifyArtifactToolImport:true,receiptPath:path.join(build,'validation.json')});
}else{await fs.copyFile(candidate,finalPath)}
console.log('Created 10 editable slides: '+finalPath);
