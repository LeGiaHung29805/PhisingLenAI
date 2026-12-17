// Readable presentation copy. Keep the original Workbench as the source of behavior.
const fs = require('node:fs');
const path = require('node:path');
const folder = path.resolve(__dirname, '../docs/specs/v4.1');
let html = fs.readFileSync(path.join(folder, 'ENG02_Workbench_v4.1.html'), 'utf8');
html = html.replace('<title>ENG02 / Kiểm chứng website</title>', '<title>PhisingLenAI — Bản thử mới dễ đọc</title>');
html = html.replace("${nav(1,'Lịch sử','history')}", "${nav(1,'Lịch sử','history')}${B('Các phần mới','showChanges()')}");
html = html.replace("${P('Dữ liệu mô phỏng','blue')}", "${B('Các phần mới','showChanges()')}${P('Dữ liệu mô phỏng','blue')}");
// Quotes from a supplied page must remain verbatim, even in the presentation copy.
html = html.replace("+'</small><div>'+esc(x)+'</div></div>'", "+'</small><div data-verbatim>'+esc(x)+'</div></div>'");
const additions = `
function showChanges(){modal('Các phần vừa sửa',
 '<p>Đây là bản dùng để xem thử. Không dùng để kết luận một website thật có an toàn hay không.</p>'+
 '<ol><li><b>Tùy chọn riêng:</b> ghi nhớ cách trình bày và đóng góp mẫu là hai lựa chọn độc lập.</li>'+
 '<li><b>Kiểm tra lại trước khi xong:</b> sửa được cả câu trả lời cuối; khi đã kết thúc thì không sửa thêm.</li>'+
 '<li><b>Góp ý rõ chỗ:</b> chọn góp ý về câu hỏi, lời khuyên hoặc một căn cứ cụ thể; không gửi lặp.</li>'+
 '<li><b>Duyệt có người phụ trách:</b> người soạn, người duyệt và người phát hành có vai trò khác nhau.</li>'+
 '<li><b>Thu hồi hướng dẫn:</b> lời khuyên đã bị thu hồi không được dùng tiếp khi xem lại.</li>'+
 '<li><b>Không tự đổi đánh giá:</b> trả lời thêm chỉ giúp chọn lời khuyên; điểm ban đầu giữ nguyên.</li></ol>'+
 '<p>Dữ liệu thử chỉ nằm trong trang đang mở. Tải lại sẽ bắt đầu lại từ đầu.</p>')}
function plainWords(){
 if(!document.createTreeWalker)return;
 const words=[
 ['Truy xuất tri thức','Tìm hướng dẫn đã duyệt'],['Độ trễ p95','Thời gian chờ thường gặp'],
 ['Phân vị 95','Thời gian chờ thường gặp'],['Độ trễ TB','Thời gian chờ trung bình'],
 ['Logistic Regression','Cách đánh giá cơ bản'],['Character CNN','đọc ký tự trong đường dẫn'],
 ['XLM-R','đọc nội dung bằng nhiều ngôn ngữ'],['Late Fusion','kết hợp các kết quả kiểm tra'],
 ['Document Understanding','đọc nội dung và bố cục tài liệu'],['Vision Model','đọc hình ảnh'],
 ['XGBoost','Cách đánh giá dựa trên dấu hiệu'],['XAI','giải thích kết quả'],['OCR','đọc chữ trong ảnh'],
 ['FPR','tỷ lệ cảnh báo nhầm'],['hiệu chuẩn','kiểm tra độ tin cậy của điểm'],
 ['Đặc trưng','Dấu hiệu được xem xét'],['timeout','chờ quá lâu'],['Timeout','Hết thời gian chờ'],
 ['Mô hình phục vụ','Cách đánh giá đang dùng'],['Quản lý mô hình','Quản lý cách đánh giá'],
 ['KB và câu hỏi','Hướng dẫn và câu hỏi'],['E-ID','mã căn cứ'],
 ['AgentOps và LLMOps','Theo dõi phần hỏi đáp'],['AgentOps','Theo dõi phần hỏi đáp'],['LLMOps','Theo dõi việc soạn lời khuyên'],
 ['MLOps','Theo dõi phần đánh giá'],['Machine Learning','Phần đánh giá tự động'],['Orchestrator','Bộ điều phối công việc'],
 ['EXPLAIN_ONLY','Chỉ đưa hướng dẫn'],['EARLY_STOP','Dừng hỏi sớm'],['CONTEXT_ONLY','Chỉ xem thông tin đã cung cấp'],
 ['FAIL_CLOSED','Chưa thể đánh giá'],['SELF_DECLARED','Người dùng tự cho biết'],['PUBLISHED','Đã phát hành'],
 ['APPROVED','Đã duyệt'],['REJECTED','Đã từ chối'],['REVOKED','Đã thu hồi'],['PENDING','Chờ duyệt'],
 ['RESERVED','Đã giữ lượt'],['SUCCESS','Đã xong'],['TIMEOUT','Hết thời gian chờ'],['ERROR','Có lỗi'],
 ['VERIFY','Hỏi thêm'],['EXPLAIN','Soạn lời khuyên'],['MATCH','Có mẫu phù hợp'],['HINT','Có mẫu gần giống'],['MISS','Chưa có mẫu phù hợp'],
 ['SKIP','Bỏ qua hỏi thêm'],['TreeSHAP','Phân tích yếu tố ảnh hưởng'],['SHAP','Yếu tố ảnh hưởng'],
 ['LLM','phần soạn lời khuyên'],['RAG','tìm hướng dẫn đã duyệt'],['Engine','phần xử lý'],
 ['Snapshot','Bản sao trang'],['snapshot','bản sao trang'],['Admin','quản trị viên'],['production','bản dùng thật'],['tab','trang đang mở'],['ML','phần đánh giá tự động'],['P1','điểm ban đầu'],['P2','điểm tham khảo'],
 ['p95','thời gian chờ của phần lớn lượt'],['Token','Lượng chữ đã xử lý'],['token','lượng chữ đã xử lý'],
 ['Vai tri thức','Vai phụ trách hướng dẫn'],['Tri thức','Hướng dẫn'],['tri thức','hướng dẫn'],
 ['Truy xuất','Tìm hướng dẫn'],['truy xuất','tìm hướng dẫn'],['Hạ cấp','Dùng cách kiểm tra đơn giản hơn'],
 ['FIN-19 V3','quy trình kiểm tra mẫu'],['18 nguyên tắc HAX','18 điều cần kiểm tra về trải nghiệm']
 ];
 for(const id of ['root','pop']){let host=document.getElementById(id);if(!host)continue;
  let walk=document.createTreeWalker(host,4),node;while((node=walk.nextNode())){
   if(node.parentElement?.closest('script,style,[data-verbatim]'))continue;
   if(node.parentElement?.tagName==='OPTION'&&!node.parentElement.hasAttribute('value'))node.parentElement.setAttribute('value',node.parentElement.value);
   let text=node.nodeValue;for(const [from,to] of words){if(from==='ML')text=text.replace(/\\bML\\b/g,to);else text=text.split(from).join(to)}node.nodeValue=text;
  }
 }
}
const originalRender=render;render=function(){originalRender();plainWords()};
const originalModal=modal;modal=function(...args){originalModal(...args);plainWords()};
`;
const last = html.lastIndexOf('render()');
if (last < 0) throw Error('Missing Workbench entry point');
html = html.slice(0, last) + additions + html.slice(last);
const output = path.join(folder, 'ENG02_Workbench_Demo_2026-12-17.html');
fs.writeFileSync(output, html);
console.log(output);
