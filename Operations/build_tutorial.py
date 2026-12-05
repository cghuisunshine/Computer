"""Build the Chinese, offline tutorial using the chapter-tutorial-html skill."""
from pathlib import Path
import base64
import binascii
import html
import json
import re
import struct
import subprocess
import sys
import zlib

ROOT = Path(__file__).resolve().parent
GENERATOR = Path('/Users/chenguagnghui/.agents/skills/chapter-tutorial-html/scripts/generate_chapter_html.py')
OUTPUT = ROOT / 'basic-tutorial.html'
subprocess.run([sys.executable, str(GENERATOR), '--input', str(ROOT / 'basic-tutorial.md'),
                '--output', str(OUTPUT)], check=True)


def table(headings, rows):
    cell = lambda s: html.escape(s)
    return '<div class="table-scroll"><table><thead><tr>' + ''.join(
        '<th scope="col">' + cell(s) + '</th>' for s in headings
    ) + '</tr></thead><tbody>' + ''.join(
        '<tr>' + ''.join('<td>' + cell(s) + '</td>' for s in row) + '</tr>'
        for row in rows
    ) + '</tbody></table></div>'


shortcuts = table(['操作', 'Windows', 'Mac'], [
    ('复制所选内容／文件', 'Ctrl + C', '⌘ + C'),
    ('粘贴', 'Ctrl + V', '⌘ + V'),
    ('全选当前区域', 'Ctrl + A', '⌘ + A'),
    ('撤销上一步（支持时）', 'Ctrl + Z', '⌘ + Z'),
    ('在编辑器中保存', 'Ctrl + S', '⌘ + S'),
    ('查找当前网页／文档文字', 'Ctrl + F', '⌘ + F'),
    ('在文件管理器中新建文件夹', 'Ctrl + Shift + N', '⇧ + ⌘ + N'),
    ('重命名选中的文件', 'F2，或右键菜单', 'Return，或右键菜单'),
    ('移动文件到另一文件夹', 'Ctrl + X，然后 Ctrl + V', '⌘ + C，然后 ⌥ + ⌘ + V'),
]) + '<p>Mac：⌘ = Command，⇧ = Shift，⌥ = Option。某些键盘的 F2 需要配合 Fn；也可以使用右键菜单。</p>'

formats = table(['格式', '常见用途', '打开方式／注意事项'], [
    ('.docx（Word）', '作文、作业、带排版的文档', 'Word 或兼容编辑器；不同应用排版可能有差异'),
    ('.pdf', '讲义、表格、固定版式的资料', '浏览器或 PDF 阅读器；编辑通常需要额外工具'),
    ('.jpg / .jpeg', '照片', '图片查看器；反复压缩保存可能降低画质'),
    ('.png', '截图、图表、支持透明背景的图片', '图片查看器；本课的示例图片使用此格式'),
    ('.txt', '只有文字的简单笔记', '记事本／文本编辑；不保存字体、图片等复杂排版'),
    ('.zip', '打包或压缩多个文件', '通常先解压，再打开里面的文件'),
])


def make_png():
    # A small programmatic practice card: a blue panel with three white bars.
    width, height = 320, 200
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            bar = 40 <= x < (250 if y < 90 else 200) and any(a <= y < a + 12 for a in (52, 92, 132))
            raw.extend((235, 245, 255) if bar else (28, 70 + y // 5, 120 + x // 8))
    def chunk(kind, data):
        return struct.pack('!I', len(data)) + kind + data + struct.pack('!I', binascii.crc32(kind + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('!2I5B', width, height, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')


note = '\ufeff电脑入门练习笔记\n\n学习主题：文件保存与整理\n我的学习记录：\n'
download_data = [
    ('电脑入门_练习笔记.txt', 'text/plain;charset=utf-8', note.encode('utf-8'), '下载练习笔记（TXT）'),
    ('学习卡片.png', 'image/png', make_png(), '下载示例图片（PNG）'),
]
downloads = '<div class="practice-panel"><p><strong>练习材料</strong> · 两个文件已内置在本页，断网也可下载。</p>' + ''.join(
    '<a class="action-link" download="' + filename + '" href="data:' + mime + ';base64,' + base64.b64encode(data).decode() + '">' + label + '</a>'
    for filename, mime, data, label in download_data
) + '<p>若链接在预览窗口中不可用，请先把 HTML 保存到电脑，用浏览器打开。</p></div>'

tasks = [
    '我能找到“我的学习资料”，并说明它在哪里。',
    '四个分类文件夹都在同一层级。',
    '我能重新打开正式笔记，看到自己保存的内容。',
    '我能在“图片”里打开学习卡片。',
    '我能说明复制与移动的区别，并恢复练习中删除的副本。',
    '我能通过搜索找到笔记，并确认它的实际位置。',
]
checklist = '<div class="task-list">' + ''.join(
    '<label><input type="checkbox"> <span>' + t + '</span></label>' for t in tasks
) + '<p class="task-progress" role="status">已完成 0 / 6 项</p><small>勾选仅保留在当前页面、当前模式中；重新打开页面会重置。</small></div>'

questions = [
    ('想保留原文件，同时在另一文件夹放一份，应该用什么？', ['复制与粘贴', '移动', '重命名'], 0, '复制会保留原文件，并在目标位置增加一份。'),
    ('文件下载完成后，最应该确认什么？', ['桌面图标的颜色', '文件名、保存位置和是否下载完成', '鼠标的移动速度'], 1, '知道名称和实际位置，才方便再次找到它。'),
    ('把“作业.docx”直接改名为“作业.pdf”，会怎样？', ['自动转成 PDF', '文件内容没有转换，还可能打不开', '原来的文件夹会被删除'], 1, '应使用编辑器的导出／另存为 PDF 功能转换格式。'),
    ('怎样确认笔记的最新内容真的保存好了？', ['只看窗口还开着', '按一次复制', '保存后关闭，再从目标文件夹重新打开核对'], 2, '重新打开可以检查位置、文件名和保存的内容。'),
    ('在浏览器里按 Ctrl + F／⌘ + F，通常查找什么？', ['当前网页中的文字', '整台电脑的文件', '回收站中的全部文件'], 0, '找电脑文件应使用文件管理器搜索，并检查搜索范围。'),
    ('文件管理器里搜索不到笔记，下一步应该怎么做？', ['立即重新下载所有资料', '清空搜索词，检查搜索范围，再到常用保存位置查找', '把所有文件改成同一个名字'], 1, '范围或关键词不合适都可能影响结果；也要考虑文件是否改过名。'),
]
quiz = '<form class="quiz-panel">'
for index, (question, choices, answer, explanation) in enumerate(questions):
    quiz += f'<fieldset data-answer="{answer}"><legend>{index + 1}. {question}</legend>'
    quiz += ''.join(f'<label><input type="radio" name="q{index}" value="{j}"> {text}</label>' for j, text in enumerate(choices))
    quiz += '<p class="answer-feedback" hidden></p><template>' + explanation + '</template></fieldset>'
quiz += '<button type="submit" class="action-link">检查答案</button> <button type="reset" class="action-link">重新作答</button><p class="quiz-score" role="status" aria-live="polite"></p></form>'

extra_css = '''
<style>
body{font-family:system-ui,-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
p,li,td{line-height:1.85} pre{overflow-x:auto;max-width:100%;font-size:.92rem}
.table-scroll{overflow-x:auto;margin:14px 0} table{border-collapse:collapse;width:100%;font-size:.93rem}
th,td{padding:12px;text-align:left;border:1px solid #8193ab60;vertical-align:top}th{background:#5387ae24}
.practice-panel,.task-list,.quiz-panel{padding:16px;border:1px solid #7d96b366;border-radius:12px;margin:14px 0}
.action-link{display:inline-block;padding:10px 16px;margin:8px 8px 8px 0;border:1px solid #648cad;border-radius:8px;background:#dff0ff;color:#123552;cursor:pointer;text-decoration:none;font:inherit}
.action-link:focus-visible,input:focus-visible,[role=button]:focus-visible{outline:3px solid #1988d9;outline-offset:3px}
fieldset{border:1px solid #8193ab60;border-radius:8px;margin:18px 0;padding:14px;min-width:0}legend{font-weight:650;padding:0 6px}
.quiz-panel label,.task-list label{display:flex;align-items:baseline;gap:8px;padding:8px 0;cursor:pointer}
input[type=radio],input[type=checkbox]{flex-shrink:0;width:18px;height:18px;accent-color:#2079ac}
.answer-feedback,.quiz-score,.task-progress{font-weight:650}.answer-feedback{padding:10px;border-left:3px solid #459cc9;background:#5799c51c}
small{opacity:.8} .print-control{margin-bottom:16px}
@media(max-width:600px){.hero-title-block h1{font-size:1.35rem}.page{padding:6px}.content{padding:12px 8px}td,th{padding:8px}pre{white-space:pre;word-break:normal}.practice-panel,.task-list,.quiz-panel{padding:10px}}
@media print{.print-control,.action-link{display:none!important} .quiz-panel label,.task-list label{break-inside:avoid}}
</style>'''

daylight_css = '''<style id="daylight-theme">
:root {
 color-scheme: light;
 --bg: #f8fafc; --bg-elevated: #ffffff; --card: #ffffff; --card-soft: #f1f5f9;
 --panel: #ffffff; --border: #cbd5e1; --panel-border: #cbd5e1; --border-subtle: #cbd5e1;
 --text: #0f172a; --text-main: #0f172a; --muted: #475569; --text-muted: #475569;
 --accent: #0369a1; --accent-soft: #e0f2fe; --accent-strong: #0284c7;
 --code-bg: #eaf0f6;
 --shadow: 0 10px 24px rgba(15,23,42,.08);
 --shadow-soft: 0 16px 40px rgba(15,23,42,.08);
}
body { background: var(--bg); color: var(--text); }
.page-inner, .section-card, .node, .node-content, .deck > section, .viewport {
 background: #ffffff; border-color: var(--border);
}
header.hero { background: linear-gradient(120deg, #f0f9ff, #f5f3ff); }
header, .sidebar { background: #f1f5f9; border-color: var(--border); }
.hero-pill, .section-badge, .section-header h2 span.label, .node-kind-pill {
 background: #f0f9ff; border-color: #b8d6e8; color: #075985;
}
.nav-toggle, .section-link, .btn, .search-box input {
 background: #ffffff; border-color: #94a3b8; color: var(--text);
}
.nav-toggle:hover, .section-link:hover, .btn:hover, .copyable:hover {
 background: #e0f2fe; border-color: #0284c7; color: #0c4a6e;
}
.section-link.active { background: #e0f2fe; border-color: #0369a1; color: #075985; }
.node-header { background: linear-gradient(110deg, #eaf5ff, #f8fafc); }
.node-kind-pill.roots { color: #047857; border-color: #6ee7b7; background: #ecfdf5; }
.node-kind-pill.leaves { color: #854d0e; border-color: #facc15; background: #fefce8; }
.chevron { color: #64748b; }
.section-card:hover { border-color: #7dd3fc; box-shadow: 0 12px 28px rgba(15,23,42,.10); }
.copyable:hover { box-shadow: 0 0 0 1px #7dd3fc; }
code, pre { background: var(--code-bg); border-color: var(--border); color: var(--text); }
pre code { background: transparent; color: inherit; }
.copy-toast { background: #ffffff; color: var(--text); box-shadow: var(--shadow); }
.progress { background: #e2e8f0; }
.progress > div { background: linear-gradient(90deg, #0284c7, #6366f1); }
.switcher { background: rgba(255,255,255,.95); box-shadow: var(--shadow); }
.pill { background: #ffffff; border-color: #94a3b8; color: var(--text); }
.pill:hover { background: #f0f9ff; border-color: #0284c7; }
.pill[aria-pressed="true"] { background: #e0f2fe; border-color: #0369a1; color: #075985; }
@media print { body, pre { background: #ffffff; color: #000000; } }
</style>'''

extra_js = '''<script>
document.querySelectorAll('.quiz-panel').forEach(form=>{
 form.addEventListener('submit',e=>{
  e.preventDefault();let score=0,answered=0;
  const fields=[...form.querySelectorAll('fieldset')];
  fields.forEach(field=>{
   const selected=field.querySelector('input:checked'),out=field.querySelector('.answer-feedback');
   const correct=selected&&selected.value===field.dataset.answer;
   if(selected)answered++;if(correct)score++;
   out.hidden=false;out.textContent=(selected?(correct?'回答正确。':'再想一想。'):'尚未作答。')+' '+field.querySelector('template').content.textContent;
  });
  form.querySelector('.quiz-score').textContent=`答对 ${score} / ${fields.length} 题；已作答 ${answered} 题。可以修改选项后再次检查。`;
 });
 form.addEventListener('reset',()=>{form.querySelectorAll('.answer-feedback').forEach(x=>{x.hidden=true;x.textContent=''});form.querySelector('.quiz-score').textContent=''});
});
document.querySelectorAll('.task-list').forEach(list=>list.addEventListener('change',()=>{
 list.querySelector('.task-progress').textContent=`已完成 ${list.querySelectorAll('input:checked').length} / ${list.querySelectorAll('input').length} 项`;
}));
document.querySelectorAll('.node-header').forEach(header=>{
 const sync=()=>header.setAttribute('aria-expanded',String(header.closest('.node').classList.contains('open')));
 sync();new MutationObserver(sync).observe(header.closest('.node'),{attributes:true,attributeFilter:['class']});
});
</script>'''

page = OUTPUT.read_text()
pattern = r'(<script type="application/json" id="tutorialPayload">)(.*?)(</script>)'
match = re.search(pattern, page, re.S)
payload = json.loads(match[2])
for style, encoded in payload.items():
    inner = base64.b64decode(encoded).decode()
    for marker, fragment in {'SHORTCUT_TABLE': shortcuts, 'FORMAT_TABLE': formats,
                             'PRACTICE_DOWNLOADS': downloads, 'TASK_CHECKLIST': checklist,
                             'QUIZ_PANEL': quiz}.items():
        inner = re.sub(r'<p(?: class="copyable")?>' + marker + r'</p>', lambda _: fragment, inner)
        assert marker not in inner, f'Unreplaced content marker: {marker} ({style})'
    for before, after in {
        'lang="en"': 'lang="zh-CN"', 'Hide navigation': '收起目录', 'Show navigation': '显示目录',
        'Filter sections by keyword': '输入关键词，例如：保存', 'Navigate': '学习目录',
        'Focus:': '学习主线：', '>Roots<': '>认识<', '>Trunk<': '>操作<', '>Leaves<': '>示例<',
        '>Notes<': '>动手实践<', '>Copied<': '>已复制<', 'Text copied': '文字已复制',
        'Copy failed': '未能复制，请选中文字后手动复制',
        'Swipe left/right • Arrow keys • Space': '左右滑动／方向键切换 · 每页内容可上下滚动',
        'Previous slide': '上一节', 'Next slide': '下一节', 'Slide counter': '章节进度',
        'Toggle fullscreen': '切换全屏', '>Prev<': '>上一节<', '>Next<': '>下一节<', '>Full<': '>全屏<',
        'history.replaceState(null, "", `#${current + 1}`);': 'try { history.replaceState(null, "", `#${current + 1}`); } catch {}',
        'const key = event.key;': 'if (event.target.closest("input,button,textarea,select,a")) return;\n        const key = event.key;',
    }.items():
        inner = inner.replace(before, after)
    inner = inner.replace('id="searchBox" type="text"', 'id="searchBox" aria-label="按关键词筛选章节" type="search"')
    # Search collapsed nodes as well as currently visible content.
    inner = inner.replace('const text = card.innerText.toLowerCase();', 'const text = card.textContent.toLowerCase();')
    inner = inner.replace('</head>', extra_css + daylight_css + '</head>').replace('</body>', extra_js + '</body>')
    if style == 'simple':
        inner = inner.replace('<main>', '<main><button class="action-link print-control" onclick="window.print()">打印／保存为 PDF</button>', 1)
    payload[style] = base64.b64encode(inner.encode()).decode()
page = page[:match.start(2)] + json.dumps(payload) + page[match.end(2):]
for before, after in {'lang="en"':'lang="zh-CN"', '>\n        Interactive':' >\n        互动学习',
                      '>\n        Slides':'>\n        幻灯片', '>\n        Simple':'>\n        简洁阅读',
                      'Tutorial style switcher':'教程显示模式', 'Interactive view':'互动学习视图',
                      'Slides view':'幻灯片视图', 'Simple view':'简洁阅读视图'}.items():
    page = page.replace(before, after)
page = page.replace('<iframe ', '<iframe allowfullscreen ')
page = page.replace('</head>', '<style>iframe{top:64px;height:calc(100% - 64px)}.switcher{top:8px;max-width:calc(100% - 24px);box-sizing:border-box}.switcher .title{max-width:230px}.pill{white-space:nowrap}</style></head>')
page = page.replace('<body>', '<body><noscript>本教程需要启用 JavaScript。也可以直接阅读同目录的 basic-tutorial.md。</noscript>', 1)
page = page.replace('</head>', daylight_css + '</head>')
OUTPUT.write_text(page)
print(f'Created {OUTPUT.name} ({OUTPUT.stat().st_size:,} bytes), with three offline views.')
