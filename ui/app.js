'use strict';

// Demo data is local to this preview, not the result of a device scan.
const sample = [
  { name: '小黑 · Windows 安装版', path: '小黑的神秘U盘-v2.2.0-Setup.exe', type: 'Windows', icon: 'windows', bytes: 58752935 },
  { name: '小黑 · macOS 应用', path: 'build/小黑的神秘U盘.app', type: 'macOS', icon: 'mac', bytes: null },
  { name: '小黑 · Windows 便携版', path: '小黑的神秘U盘-v2.2.0.exe', type: 'Windows', icon: 'windows', bytes: 57477006 },
  { name: '技能资源包', path: 'skills-pack.zip', type: '资源包', icon: 'archive', bytes: 48582906 }
];
const $ = sel => document.querySelector(sel);
const $$ = sel => [...document.querySelectorAll(sel)];
const pages = ['home','files','stars','drive','help','settings'];
const categories = ['全部','Windows','macOS','资源包'];
const trail = ['home'];
let position = 0;
let searchTerm = '';
let category = '全部';
let directory = '';
let entries = sample;
let starred = new Set();
const picker = $('#pick');
const dialog = $('dialog');
const list = $('#rows');
const search = $('#file-search');

function size(n) {
  if (n === null) return '—';
  if (n < 1024) return n + ' B';
  const unit = Math.min(3, Math.floor(Math.log(n) / Math.log(1024)));
  return (n / 1024 ** unit).toFixed(1) + ' ' + ['B','KB','MB','GB'][unit];
}
function metadata(path, bytes) {
  const name = path.split('/').pop();
  const extension = name.split('.').pop().toLowerCase();
  const types = {
    exe: ['Windows','windows'], msi: ['Windows','windows'],
    app: ['macOS','mac'], dmg: ['macOS','mac'], pkg: ['macOS','mac'],
    zip: ['资源包','archive'], gz: ['资源包','archive'], rar: ['资源包','archive'], '7z': ['资源包','archive'],
    ps1: ['脚本','script'], sh: ['脚本','script'], py: ['脚本','script']
  };
  const [type, icon] = Object.hasOwn(types, extension) ? types[extension] : ['其他文件','file'];
  return { name, path, bytes, type, icon };
}
function catalogForDirectory(files) {
  const results = new Map();
  for (const file of files) {
    const path = file.webkitRelativePath.split('/').slice(1).join('/') || file.name;
    // A macOS application is a directory. Group its entries, without reading any bytes.
    const app = path.match(/^(.+?\.app)\//i);
    const key = app ? app[1] : path;
    if (results.has(key)) results.get(key).bytes += file.size;
    else results.set(key, metadata(key,file.size));
  }
  return [...results.values()].sort((a,b) => a.path.localeCompare(b.path,'zh-CN',{numeric:true}));
}
function facts(el, pairs) {
  const dl = document.createElement('dl');
  for (const [key,value] of pairs) {
    const dt = document.createElement('dt'), dd = document.createElement('dd');
    dt.textContent = key;
    dd.textContent = value;
    dl.append(dt,dd);
  }
  el.replaceChildren(dl);
}
function details(entry) {
  facts($('#detail'), [
    ['名称',entry.name],['类型',entry.type],['相对路径',entry.path],
    ['大小',entry.bytes === null ? '未提供' : size(entry.bytes)], ['来源',directory || '示例目录']
  ]);
  dialog.showModal();
}
function renderRows() {
  const page = trail[position];
  const query = searchTerm.toLowerCase().trim();
  const filtered = entries.filter(e =>
    (page !== 'home' || e.type !== '其他文件') &&
    (page !== 'stars' || starred.has(e.path)) &&
    (page !== 'home' || category === '全部' || category === e.type) &&
    (e.name + ' ' + e.path + ' ' + e.type).toLowerCase().includes(query)
  );
  const frag = document.createDocumentFragment();
  for (const entry of filtered) {
    const row = $('#rowTemplate').content.cloneNode(true);
    const find = sel => row.querySelector(sel);
    const star = find('.star');
    find('.tile use').setAttribute('href','#'+entry.icon);
    find('strong').textContent = entry.name;
    find('small').textContent = directory ? (entry.path.includes('/') ? entry.path : entry.type) :
      (entry.type === 'Windows' ? 'v2.2.0 · EXE' : entry.type === 'macOS' ? 'APP · 应用程序' : 'ZIP · 压缩文件');
    find('.size').textContent = entry.bytes === null ? '应用包' : size(entry.bytes);
    find('.item').onclick = find('.details').onclick = () => details(entry);
    find('.details').setAttribute('aria-label', '查看 ' + entry.name + ' 的详情');
    const refreshStar = () => {
      const saved = starred.has(entry.path);
      star.setAttribute('aria-pressed',String(saved));
      star.title = saved ? '取消收藏' : '收藏';
      star.setAttribute('aria-label',star.title+' '+entry.name);
    };
    refreshStar();
    star.onclick = () => {
      if (starred.has(entry.path)) starred.delete(entry.path);
      else starred.add(entry.path);
      refreshStar();
      if (page === 'stars') renderRows();
    };
    frag.append(row);
  }
  if (!filtered.length) {
    const empty = document.createElement('p');
    empty.className = 'empty';
    empty.textContent = query ? '没有找到匹配的文件。' :
      page === 'stars' ? '还没有收藏。点一下文件右边的星标，把它放到这里。' : category === '全部' ? '没有可分类的工具，去「全部文件」查看目录。' : '这个目录下没有此类型的文件。';
    frag.append(empty);
  }
  list.replaceChildren(frag);
  $$('#filters button').forEach(b => b.setAttribute('aria-pressed',String(category === b.textContent)));
}
function showPanel(page) {
  const panel = $('#panel');
  if (page === 'drive') {
    panel.innerHTML = '<h1>U 盘信息</h1><section class="box"><div id="info"></div><button class="primary" data-choose>选择 U 盘</button></section>';
    facts($('#info'),[
      ['当前目录',directory || '未选择 · 正在展示示例'],['项目数',directory ? entries.length + ' 个' : '—'],
      ['文件总大小',directory ? size(entries.reduce((sum, e) => sum + e.bytes, 0)) : '—'],
      ['访问范围','仅查看你选中的目录及子目录']
    ]);
    panel.querySelector('button').onclick = () => picker.click();
  } else if (page === 'help') {
    panel.innerHTML = '<h1>使用帮助</h1><section class="box"><h2>选择 U 盘目录</h2><p>插入 U 盘后，在首页点击「选择 U 盘」，再从系统窗口里选中 U 盘或它的某个文件夹。没有选择时，工具箱展示的是示例。</p></section><section class="box"><h2>浏览与收藏</h2><p>点击文件名可查看类型、大小和相对路径。点星标就能收藏。切换目录或关闭页面后，本次收藏会清空。</p></section><section class="box"><h2>本地预览</h2><p>这个界面只使用文件名、相对路径与文件大小，不读取文件正文，不上传，也不启动程序。</p></section>';
  } else if (page === 'settings') {
    panel.innerHTML = '<h1>外观设置</h1><section class="box"><h2>小黑的眼睛</h2><p>切换小黑的眼睛颜色，首页和尾注会一起变化。</p><div class="options"><button data-color="red"><img src="emoji.svg" alt="">红眼</button><button data-color="green"><img src="emoji.svg" alt="">绿眼</button></div></section>';
    const options = $$('.options button');
    const update = color => {
      document.documentElement.dataset.eye = color;
      options.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.color === color)));
      $('footer img').alt = (color === 'red' ? '红眼' : '绿眼') + '小黑眨眼';
    };
    options.forEach(b => b.onclick = () => update(b.dataset.color));
    update(document.documentElement.dataset.eye || 'red');
  }
}
function render() {
  const page = trail[position];
  const isList = ['home','files','stars'].includes(page);
  $$('[data-page]').forEach(b => {
    if (b.dataset.page === page) b.setAttribute('aria-current','page');
    else b.removeAttribute('aria-current');
  });
  $('[data-step="-1"]').disabled = position === 0;
  $('[data-step="1"]').disabled = position === trail.length - 1;
  $('#hero').hidden = page !== 'home';
  $('#filters').hidden = page !== 'home';
  $('#catalog').hidden = !isList;
  $('#panel').hidden = isList;
  if (isList) {
    $('#listTitle').textContent = page === 'home' ? '工具箱' : page === 'files' ? '全部文件' : '我的收藏';
    $('#heroStatus').textContent = directory ? '已选择目录' : '等待选择目录';
    $('#heroTitle').textContent = directory || '小黑的神秘 U 盘';
    $('#heroTitle').title = directory;
    $('#heroHint').textContent = directory ? entries.length + ' 项 · ' + size(entries.reduce((sum,e) => sum + e.bytes, 0)) : '选择 U 盘目录，查看工具和文件。';
    $('#hero [data-choose] span').textContent = directory ? '切换目录' : '选择 U 盘';
    search.placeholder = page === 'home' ? '搜索工具' : '搜索文件';
    search.value = searchTerm = '';
    category = '全部';
    renderRows();
  } else showPanel(page);
  $('main').scrollTop = 0;
}
function navigate(page) {
  if (!pages.includes(page)) return;
  if (trail[position] !== page) {
    trail.splice(position + 1);
    trail.push(page);
    position++;
  }
  render();
}
$$('[data-page]').forEach(b => b.onclick = () => navigate(b.dataset.page));
$$('[data-step]').forEach(b => b.onclick = () => {
  position += Number(b.dataset.step);
  render();
});
categories.forEach(text => {
  const button = document.createElement('button');
  button.textContent = text;
  button.onclick = () => {
    category = text;
    renderRows();
  };
  $('#filters').append(button);
});
search.oninput = () => { searchTerm = search.value; renderRows(); };
$('#hero [data-choose]').onclick = () => picker.click();
picker.onchange = () => {
  if (!picker.files.length) return;
  const files = Array.from(picker.files);
  directory = files[0].webkitRelativePath.split('/')[0] || '所选目录';
  entries = catalogForDirectory(files);
  picker.value = '';
  starred = new Set();
  $('#status').textContent = '本地目录';
  $('#status').classList.add('local');
  navigate('home');
};
$('.dialogTitle button').onclick = () => dialog.close();
dialog.onclick = event => {
  if (event.target !== dialog) return;
  const rect = dialog.getBoundingClientRect();
  if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
};
render();
