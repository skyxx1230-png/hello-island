// Builds the reference kit in assets/_template/ straight from the game code in index.html,
// so the word list, item ids and avatar coordinates can never drift from what the app really uses.
//   node tools/make_templates.mjs          (PNG copies are rendered with Edge/Chrome headless when found)
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const OUT = path.join(ROOT, 'assets', '_template');
const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const between = (a, b) => { const i = html.indexOf(a), j = html.indexOf(b, i); if (i < 0 || j < 0) throw new Error('marker not found: ' + a); return html.slice(i, j); };

/* ---------- pull the data and the avatar painter out of the app ---------- */
const data = vm.runInNewContext(between('const CATS = {', '/* ================= PICTURES') +
  between('const PREP_OBJ', 'const PREP_CONT') + ';({CATS, READ_GROUPS, COUNT_THINGS, PREP_OBJ})', { pick: a => a[0] });
const AV = vm.runInNewContext(between('/* ================= AVATAR: data', '/* ================= COINS & WARDROBE') +
  ';({avatarSVG, ITEMS, ITEM, SLOTS, HAIRS, AV_VB, AV_SKIN, AV_HAIRC})', { store: { get: (k, d) => d } });

fs.mkdirSync(path.join(OUT, 'examples'), { recursive: true });
const write = (rel, s) => { fs.writeFileSync(path.join(OUT, rel), s); return path.join(OUT, rel); };

/* ---------- 1. word picture checklist ---------- */
const slug = w => w.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
const ZH_EXTRA = { juice: '果汁', kite: '風箏', queen: '女王', sun: '太陽', umbrella: '雨傘', violin: '小提琴', box: '箱子', 'yo-yo': '溜溜球',
  zebra: '斑馬', bat: '蝙蝠', rat: '大老鼠', pin: '圖釘', pen: '原子筆', hen: '母雞', cap: '棒球帽', can: '罐頭', bug: '小蟲', cup: '杯子',
  fox: '狐狸', ox: '公牛', goat: '山羊', pear: '西洋梨', mouse: '小老鼠', house: '房子', dish: '盤子', ship: '大輪船', king: '國王',
  ring: '戒指', bee: '蜜蜂', tree: '樹', key: '鑰匙', bed: '床', star: '星星', balloon: '氣球', flower: '花', ladybug: '瓢蟲', ball: '球',
  'teddy bear': '泰迪熊' };
const NOTE = {
  cat: '橘色小貓，全身坐姿', dog: '米色或咖啡色小狗，全身', cow: '黑白花乳牛，全身', duck: '黃色小鴨，全身側面', rabbit: '白色兔子，長耳朵',
  lion: '有大鬃毛的公獅', elephant: '灰藍色大象，長鼻子要明顯', fish: '橘色小魚，側面', bird: '藍色小鳥', bear: '咖啡色真的熊（不要像玩偶，玩偶是 teddy bear）',
  tiger: '橘色黑條紋', horse: '咖啡色馬，全身側面', chicken: '白色雞、紅雞冠（跟 hen 不同張）',
  banana: '一根香蕉', grapes: '一串紫葡萄', orange: '整顆柳橙＋一片葉（是水果，不是顏色）', watermelon: '一片三角形西瓜', egg: '一顆完整白色雞蛋（不要煎蛋）',
  milk: '一杯牛奶（不要紙盒，避免盒上有字）', cake: '一塊草莓奶油蛋糕', 'ice cream': '甜筒冰淇淋', bread: '一片吐司', cookie: '一片巧克力豆餅乾',
  car: '紅色小汽車，側面', bus: '黃色公車，側面，車身不能有字', train: '火車頭＋一節車廂', boat: '小帆船（跟 ship 大輪船要明顯不同）', bike: '腳踏車，沒有人騎',
  truck: '卡車，側面', 'fire truck': '紅色消防車，有梯子', 'police car': '白藍警車，車頂警示燈；車身不能寫 POLICE', taxi: '黃色計程車；車頂不能寫 TAXI',
  eye: '一隻大眼睛＋睫毛，可愛化', ear: '一隻耳朵', nose: '一個鼻子，可愛化', mouth: '微笑的嘴唇', hand: '張開的手掌', foot: '一隻腳掌，腳趾清楚（跟 leg 區分）',
  leg: '一整條腿，大腿到腳', tooth: '一顆白色牙齒，可加小笑臉',
  happy: '主角小孩：大笑', sad: '主角小孩：流眼淚', angry: '主角小孩：皺眉、嘟嘴、臉紅', scared: '主角小孩：發抖、張嘴、抱著自己', sleepy: '主角小孩：打哈欠、半閉眼（不要畫 Zzz 字母）',
  surprised: '主角小孩：圓眼睛、O 形嘴', silly: '主角小孩：吐舌頭做鬼臉', sick: '主角小孩：發燒，含溫度計、額頭冰袋',
  sunny: '笑臉太陽＋一小朵白雲', rainy: '雲＋雨滴', cloudy: '兩朵灰白雲', snowy: '雲＋雪花', windy: '風的漩渦線＋被吹起的葉子', stormy: '深灰雲＋閃電＋雨',
  hot: '主角小孩滿頭大汗、拿扇子，旁邊大太陽', cold: '主角小孩發抖、戴圍巾，旁邊雪花', rainbow: '彩虹，兩端各一朵雲',
  hat: '有一圈帽沿的遮陽帽（跟 cap 棒球帽不同）', shirt: 'T 恤，平放', pants: '一件長褲，平放', dress: '一件洋裝，平放', shoes: '一雙球鞋', socks: '一雙襪子',
  coat: '一件冬天外套', glasses: '一副眼鏡（不是墨鏡）', gloves: '一雙手套（五根手指）', scarf: '一條圍巾',
  mom: '家人角色：媽媽，半身', dad: '家人角色：爸爸，半身', baby: '家人角色：小寶寶，包尿布', grandma: '家人角色：奶奶，灰白頭髮', grandpa: '家人角色：爺爺，灰白頭髮',
  brother: '家人角色：哥哥，約 8 歲男孩（長得跟主角小孩不一樣）', sister: '家人角色：姊姊，約 8 歲女孩（長得跟主角小孩不一樣）',
  run: '主角小孩：跑步＋速度線', swim: '主角小孩：在水裡游泳，水花', dance: '主角小孩：跳舞＋音符', sing: '主角小孩：拿麥克風唱歌＋音符',
  read: '主角小孩：坐著看書', 'ride a bike': '主角小孩：騎腳踏車', cook: '主角小孩：拿鍋子和鍋鏟煮飯', write: '主角小孩：拿鉛筆寫字，紙上只畫波浪線不能有字',
  sleep: '主角小孩：蓋被子睡覺，閉眼，旁邊月亮星星', clap: '主角小孩：拍手＋動作線',
  juice: '果汁盒＋吸管，盒子上不能有字', kite: '菱形風箏＋飄帶尾巴', queen: '戴皇冠的女王，半身', sun: '太陽（可以和 sunny 很像，但要另存一張）',
  umbrella: '打開的雨傘', violin: '小提琴＋琴弓', box: '一個咖啡色紙箱', 'yo-yo': '溜溜球＋線', zebra: '斑馬，全身',
  bat: '可愛的蝙蝠（動物，不是球棒）', rat: '大老鼠：灰褐色、長尾巴，比 mouse 大', pin: '紅色圖釘', pen: '原子筆', hen: '咖啡色母雞，坐在窩上', cap: '棒球帽',
  can: '罐頭，標籤上不能有字', bug: '綠色毛毛蟲', cup: '馬克杯', fox: '橘色狐狸', ox: '有角的咖啡色公牛', goat: '有小鬍子和小角的山羊', pear: '綠色西洋梨',
  mouse: '灰色小老鼠，大圓耳朵', house: '紅屋頂小房子', dish: '一個空盤子', ship: '大輪船（跟 boat 小帆船要明顯不同）', king: '戴皇冠的國王，半身',
  ring: '鑽石戒指', bee: '蜜蜂', tree: '一棵綠色大樹', key: '一把鑰匙', bed: '一張床（沒有人）',
  star: '黃色星星（會很小、重複出現，線條要粗、形狀簡單）', balloon: '紅色氣球（會很小、重複出現）', flower: '粉紅五瓣花（會很小、重複出現）',
  ladybug: '紅底黑點瓢蟲（會很小、重複出現）', ball: '彩色海灘球', 'teddy bear': '泰迪熊玩偶，脖子有蝴蝶結（跟 bear 真熊區分）'
};
const GROUP_ZH = { animals: '動物', food: '食物', vehicles: '交通工具', body: '身體', feelings: '心情', weather: '天氣', clothes: '衣服', family: '家人',
  actions: '動作', abc: 'ABC', read: 'Read it', count: 'Count', prep: 'Where is it' };
const words = new Map();
const add = (en, zh, group, prio) => {
  const k = slug(en);
  if (!words.has(k)) words.set(k, { slug: k, en, zh: zh || ZH_EXTRA[en] || '', groups: new Set(), prio, note: NOTE[en] || '' });
  const w = words.get(k); w.groups.add(GROUP_ZH[group]); if (!w.zh && zh) w.zh = zh; w.prio = Math.min(w.prio, prio);
};
for (const [key, c] of Object.entries(data.CATS)) if (!c.kind) c.items.forEach(it => add(it[0], it[2], key, 1));
data.CATS.abc.items.forEach(it => add(it[1], null, 'abc', 2));
data.COUNT_THINGS.forEach(t => add(t[1], t[3], 'count', 2));
data.PREP_OBJ.forEach(t => add(t[1], t[2], 'prep', 2));
data.READ_GROUPS.flat().forEach(([w]) => add(w, null, 'read', 2));
const csvCell = v => /[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v;
const rows = [...words.values()].sort((a, b) => a.prio - b.prio || a.slug.localeCompare(b.slug));
const missingZh = rows.filter(r => !r.zh).map(r => r.en);
if (missingZh.length) throw new Error('no Chinese for: ' + missingZh.join(', '));
write('words-checklist.csv', '\uFEFF' + ['slug,en,zh,priority,used_in,notes',
  ...rows.map(r => [r.slug, r.en, r.zh, 'P' + r.prio, [...r.groups].join(' / '), r.note].map(csvCell).join(','))].join('\r\n') + '\r\n');

/* ---------- 2. items that already exist (new ids must not clash) ---------- */
write('existing-items.json', JSON.stringify(AV.ITEMS.filter(i => !i.file).map(i => ({ id: i.id, slot: i.slot, en: i.en, zh: i.zh, price: i.price })), null, 1) + '\n');

/* ---------- 3. avatar reference pictures ---------- */
const [VX, VY, VW, VH] = AV.AV_VB.split(' ').map(Number);          // -10 -22 220 312
const SCALE = 4, PW = VW * SCALE, PH = VH * SCALE;                  // 880 × 1248 px
const inner = svg => svg.replace(/^<svg[^>]*>/, '').replace(/<\/svg>$/, '');
const frame = (body, vb = AV.AV_VB, w = PW, h = PH) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}" width="${w}" height="${h}">${body}</svg>\n`;
const DEFAULT_AV = { skin: 'light', hairColor: 'black', hair: 'bob', eyes: 'dark brown' };
const DEFAULT_WEAR = { top: 't-yellow', bottom: 'b-blue', shoes: 's-red' };
const toRender = [];
toRender.push(write('avatar-default.svg', frame(inner(AV.avatarSVG(DEFAULT_AV, DEFAULT_WEAR)))));

const LINEUP = [
  [DEFAULT_AV, DEFAULT_WEAR],
  [{ skin: 'medium', hairColor: 'brown', hair: 'long', eyes: 'brown' }, { dress: 'd-princess', shoes: 's-pink', hat: 'h-crown', back: 'k-wings', held: 'o-wand' }],
  [{ skin: 'tan', hairColor: 'dark brown', hair: 'short', eyes: 'dark brown' }, { top: 't-stripe', bottom: 'b-jeans', shoes: 's-boots', hat: 'h-cap', back: 'k-pack' }],
  [{ skin: 'dark', hairColor: 'black', hair: 'curly', eyes: 'black' }, { top: 'sw-orange', bottom: 'b-skirt', shoes: 's-pink', face: 'f-glasses', held: 'o-balloon' }],
  [{ skin: 'very light', hairColor: 'blonde', hair: 'pigtails', eyes: 'blue' }, { dress: 'd-blue', shoes: 's-rain', hat: 'h-bow', back: 'k-cape' }],
  [{ skin: 'light', hairColor: 'red', hair: 'ponytail', eyes: 'green' }, { top: 't-green', bottom: 'b-red', shoes: 's-blue', hat: 'h-cat', face: 'f-sun' }]
];
toRender.push(write('lineup.svg', frame(LINEUP.map(([a, w], i) =>
  `<svg x="${i * VW}" y="0" width="${VW}" height="${VH}" viewBox="${AV.AV_VB}">${inner(AV.avatarSVG(a, w))}</svg>`).join(''),
  `0 0 ${VW * LINEUP.length} ${VH + 16}`, VW * LINEUP.length * 2, (VH + 16) * 2)));

/* ---------- 4. one placement guide per slot ---------- */
const TORSO = 'M64,158 Q100,149 136,158 L139,220 Q100,226 61,220 Z';
const ghostTop = { id: 'ghost', slot: 'top', svg: `<path d="${TORSO}" fill="#E4E9EF" stroke="#C2CCD6" stroke-width="2"/>` };
AV.ITEM.ghost = ghostTop;
AV.ITEM.bald = { id: 'bald', slot: 'hair', svg: ' ', svgFront: '' };   // hair guide: no hair at all
const grid = () => {
  let g = `<rect x="${VX}" y="${VY}" width="${VW}" height="${VH}" fill="#fff"/>`;
  for (let x = -10; x <= 210; x += 10) g += `<line x1="${x}" y1="${VY}" x2="${x}" y2="${VY + VH}" stroke="${x % 50 ? '#EEF2F6' : '#C9D3DD'}" stroke-width="${x % 50 ? 0.4 : 0.7}"/>`;
  for (let y = -20; y <= 290; y += 10) g += `<line x1="${VX}" y1="${y}" x2="${VX + VW}" y2="${y}" stroke="${y % 50 ? '#EEF2F6' : '#C9D3DD'}" stroke-width="${y % 50 ? 0.4 : 0.7}"/>`;
  for (let x = 0; x <= 200; x += 50) g += `<text x="${x + 1}" y="${VY + 5}" font-size="4.5" fill="#8C9AAA" font-family="sans-serif">${x}</text>`;
  for (let y = 0; y <= 250; y += 50) g += `<text x="${VX + 1}" y="${y - 1}" font-size="4.5" fill="#8C9AAA" font-family="sans-serif">${y}</text>`;
  return g;
};
const label = (x, y, t, c, anchor = 'start') => `<text x="${x}" y="${y}" font-size="6" font-weight="700" fill="${c}" font-family="sans-serif" text-anchor="${anchor}" paint-order="stroke" stroke="#fff" stroke-width="2">${t}</text>`;
const dot = (x, y, t, c) => `<circle cx="${x}" cy="${y}" r="1.8" fill="${c}"/>` + label(x + 3, y - 2, t, c);
const zone = (shape, c) => `<g fill="${c}" fill-opacity=".14" stroke="${c}" stroke-width="1.2" stroke-dasharray="3 2">${shape}</g>`;
const KEEP_CLEAR = `<g><rect x="62" y="96" width="76" height="44" rx="14" fill="url(#hatch)" stroke="#E8382F" stroke-width=".8"/>${label(100, 146, '五官保留區：除了眼鏡，什麼都不能蓋到', '#E8382F', 'middle')}</g>`;
const HATCH = '<defs><pattern id="hatch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="4" fill="#E8382F" fill-opacity=".06"/><line x1="0" y1="0" x2="0" y2="4" stroke="#E8382F" stroke-opacity=".35" stroke-width="1"/></pattern></defs>';
const SLEEVE_L = h => `<rect x="48" y="156" width="19" height="${h}" rx="8" transform="rotate(14 57 162)"/>`;
const SLEEVE_R = h => `<rect x="133" y="156" width="19" height="${h}" rx="8" transform="rotate(-14 143 162)"/>`;
const GUIDES = {
  top: { c: '#2F7BE8', wear: { top: 'ghost' }, title: 'TOP 上衣層',
    zone: `<path d="${TORSO}"/>${SLEEVE_L(50)}${SLEEVE_R(50)}`,
    notes: [[100, 258, '軀幹虛線範圍要「完全蓋滿」；短袖長 24、長袖長 50'], [100, 265, '畫在手臂上面、手掌和頭的下面']],
    dots: [[64, 158, '肩 (64,158)'], [139, 220, '下襬 (139,220)'], [100, 154, '領口 (100,154)']] },
  dress: { c: '#8B57D6', wear: { top: 'ghost' }, title: 'DRESS 洋裝層（穿洋裝時不畫上衣和褲子）',
    zone: '<path d="M66,158 Q100,149 134,158 L137,196 L158,252 Q100,264 42,252 L63,196 Z"/><circle cx="63" cy="166" r="12"/><circle cx="137" cy="166" r="12"/>',
    notes: [[100, 282, '上半身同樣要蓋滿軀幹；裙長最多到 y=262']], dots: [[63, 196, '腰 (63,196)'], [42, 252, '裙襬 (42,252)']] },
  bottom: { c: '#3DB350', wear: { top: 't-yellow' }, title: 'BOTTOM 褲子／裙子層',
    zone: '<path d="M62,210 L138,210 L135,266 L103,266 L100,230 L97,266 L65,266 Z"/><path d="M64,208 L136,208 L150,246 Q100,256 50,246 Z" fill="none"/>',
    notes: [[100, 284, '腰頭從 y=208–210 開始（會被上衣下襬蓋住一點）']], dots: [[62, 210, '腰 (62,210)'], [100, 230, '胯下 (100,230)'], [135, 266, '長褲口 (135,266)']] },
  shoes: { c: '#FF8A1F', wear: { top: 't-yellow', bottom: 'b-blue' }, title: 'SHOES 鞋子層（一雙，兩隻腳都要畫）',
    zone: '<ellipse cx="86" cy="271" rx="14" ry="8"/><ellipse cx="114" cy="271" rx="14" ry="8"/><rect x="77" y="242" width="21" height="30" rx="5"/><rect x="102" y="242" width="21" height="30" rx="5"/>',
    notes: [[100, 286, '球鞋 = 兩個橢圓；靴子可往上到 y=242']], dots: [[86, 271, '左腳 (86,271)'], [114, 271, '右腳 (114,271)']] },
  hat: { c: '#E8382F', wear: { top: 't-yellow', bottom: 'b-blue', shoes: 's-red' }, title: 'HAT 帽子／頭飾層（最上層）',
    zone: '<rect x="12" y="-14" width="176" height="98" rx="8"/>',
    notes: [[100, -3, '頭頂 y=46、瀏海頂 y=40；帽沿大約在 y=60–84']], dots: [[100, 46, '頭頂 (100,46)'], [42, 106, '鬢角 (42,106)'], [158, 106, '(158,106)']] },
  back: { c: '#8B5A2B', wear: { top: 't-yellow', bottom: 'b-blue', shoes: 's-red' }, title: 'BACK 背包／披風／翅膀層（在身體後面）',
    zone: '<rect x="6" y="118" width="188" height="168" rx="10"/>',
    notes: [[100, 112, '主檔畫在身體後面；揹帶另存 .front.svg 畫在上衣上面']], dots: [[76, 158, '揹帶 (76,158)'], [124, 158, '(124,158)']] },
  face: { c: '#22A9BA', wear: { top: 't-yellow', bottom: 'b-blue', shoes: 's-red' }, title: 'FACE 眼鏡層（可以蓋住眼睛）',
    zone: '<circle cx="78" cy="112" r="13"/><circle cx="122" cy="112" r="13"/><path d="M91,110 Q100,104 109,110" fill="none"/>',
    notes: [[100, 160, '鏡片中心 = 眼睛 (78,112)、(122,112)；半徑 13 左右']], dots: [[78, 112, '左眼'], [122, 112, '右眼']], noKeepClear: true },
  held: { c: '#E8559A', wear: { top: 't-yellow', bottom: 'b-blue', shoes: 's-red' }, title: 'HELD 手上拿的東西（右手邊）',
    zone: '<rect x="140" y="86" width="66" height="150" rx="8"/>',
    notes: [[172, 244, '握把要對到手 (155,212)'], [172, 251, '手會畫在物品上面，看起來像握住']], dots: [[155, 212, '手 (155,212)']] },
  hair: { c: '#6B4428', wear: { top: 't-yellow', bottom: 'b-blue', shoes: 's-red', hair: 'bald' }, title: 'HAIR 髮型（後髮 + 前髮兩個檔，用 currentColor）',
    zone: '<path d="M40,104 Q36,42 100,40 Q164,42 160,104 Q166,170 162,214 Q100,226 38,214 Q34,170 40,104 Z"/>',
    notes: [[100, 236, '後髮.svg 在頭後面；.front.svg 在臉上面'], [100, 243, '瀏海下緣在眉毛上方：中間不能低於 y=90']], dots: [[100, 40, '頭髮頂 (100,40)'], [70, 97, '眉毛 y≈94']] }
};
for (const [slot, G] of Object.entries(GUIDES)) {
  const sl = AV.SLOTS.find(s => s.id === slot);
  const [cx, cy, cw, ch] = sl.vb.split(' ').map(Number);
  const body = HATCH + grid() +
    `<g opacity=".95">${inner(AV.avatarSVG(DEFAULT_AV, G.wear))}</g>` +
    zone(G.zone, G.c) +
    (G.noKeepClear ? '' : KEEP_CLEAR) +
    `<rect x="${cx}" y="${cy}" width="${cw}" height="${ch}" fill="none" stroke="#22354A" stroke-width=".8" stroke-dasharray="1.5 1.5"/>` +
    label(cx + 2, cy + ch - 2, '商店縮圖範圍', '#22354A') +
    G.dots.map(([x, y, t]) => dot(x, y, t, G.c)).join('') +
    label(100, VY + 9, G.title, G.c, 'middle') +
    G.notes.map(([x, y, t]) => label(x, y, t, G.c, 'middle')).join('');
  toRender.push(write(`guide-${slot}.svg`, frame(body)));
}

/* ---------- 5. format examples: existing items rewritten as asset files ---------- */
const ex = [];
const svgFile = (name, body, note) => {
  fs.writeFileSync(path.join(OUT, 'examples', name),
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${AV.AV_VB}" width="${VW * 2}" height="${VH * 2}">\n<!-- ${note} -->\n${body}\n</svg>\n`);
  return name;
};
const exItem = (o) => ex.push(o);
exItem({ id: 'top-tee-yellow-example', slot: 'top', en: 'yellow T-shirt', zh: '黃色 T 恤（範例）', price: 10, plural: false,
  file: svgFile('top-tee-yellow-example.svg', `<g fill="#FFD21F" stroke="#D1AC19" stroke-width="2">${SLEEVE_L(24)}${SLEEVE_R(24)}</g>\n<path d="${TORSO}" fill="#FFD21F" stroke="#D1AC19" stroke-width="2" stroke-linejoin="round"/>\n<path d="M88,154 Q100,165 112,154" fill="none" stroke="#D1AC19" stroke-width="2"/>`, 'TOP: two sleeves + torso + neckline') });
exItem({ id: 'top-stripe-example', slot: 'top', en: 'striped T-shirt', zh: '條紋 T 恤（範例，用 clipPath）', price: 15, plural: false,
  file: svgFile('top-stripe-example.svg', `<defs><clipPath id="body"><path d="${TORSO}"/></clipPath></defs>\n<g fill="#FFFFFF" stroke="#B1B6BB" stroke-width="2">${SLEEVE_L(24)}${SLEEVE_R(24)}</g>\n<path d="${TORSO}" fill="#FFFFFF" stroke="#B1B6BB" stroke-width="2" stroke-linejoin="round"/>\n<g clip-path="url(#body)" fill="#2F7BE8">${[168, 182, 196, 210].map(y => `<rect x="55" y="${y}" width="90" height="6"/>`).join('')}</g>\n<path d="M88,154 Q100,165 112,154" fill="none" stroke="#B1B6BB" stroke-width="2"/>`, 'TOP with a pattern: ids are allowed, the app makes them unique') });
exItem({ id: 'dress-pink-example', slot: 'dress', en: 'pink dress', zh: '粉紅洋裝（範例）', price: 20, plural: false,
  file: svgFile('dress-pink-example.svg', `<circle cx="63" cy="166" r="12" fill="#FF7EB6" stroke="#D16795" stroke-width="2"/><circle cx="137" cy="166" r="12" fill="#FF7EB6" stroke="#D16795" stroke-width="2"/>\n<path d="M66,158 Q100,149 134,158 L137,196 L158,252 Q100,264 42,252 L63,196 Z" fill="#FF7EB6" stroke="#D16795" stroke-width="2" stroke-linejoin="round"/>\n<rect x="63" y="192" width="74" height="8" rx="4" fill="#D16795"/>\n<path d="M88,154 Q100,164 112,154" fill="none" stroke="#D16795" stroke-width="2"/>`, 'DRESS: puff sleeves + dress body') });
exItem({ id: 'bottom-skirt-example', slot: 'bottom', en: 'purple skirt', zh: '紫色裙子（範例）', price: 15, plural: false,
  file: svgFile('bottom-skirt-example.svg', '<path d="M64,208 L136,208 L150,246 Q100,256 50,246 Z" fill="#8B57D6" stroke="#7247AF" stroke-width="2" stroke-linejoin="round"/>', 'BOTTOM') });
exItem({ id: 'shoes-sneakers-example', slot: 'shoes', en: 'green sneakers', zh: '綠色球鞋（範例）', price: 10, plural: true,
  file: svgFile('shoes-sneakers-example.svg', '<g fill="#3DB350" stroke="#2E863C" stroke-width="2"><ellipse cx="86" cy="271" rx="14" ry="8"/><ellipse cx="114" cy="271" rx="14" ry="8"/></g>\n<rect x="72" y="274" width="28" height="5" rx="2.5" fill="#fff"/><rect x="100" y="274" width="28" height="5" rx="2.5" fill="#fff"/>', 'SHOES: always a pair') });
exItem({ id: 'hat-crown-example', slot: 'hat', en: 'crown', zh: '皇冠（範例）', price: 50, plural: false,
  file: svgFile('hat-crown-example.svg', '<path d="M62,54 L68,18 L86,38 L100,10 L114,38 L132,18 L138,54 Z" fill="#FFC42E" stroke="#CC9D25" stroke-width="2" stroke-linejoin="round"/>\n<circle cx="100" cy="42" r="5" fill="#E8382F"/><circle cx="80" cy="46" r="3.5" fill="#2F7BE8"/><circle cx="120" cy="46" r="3.5" fill="#3DB350"/>', 'HAT') });
exItem({ id: 'back-backpack-example', slot: 'back', en: 'green backpack', zh: '綠色書包（範例，有 .front.svg 揹帶）', price: 20, plural: false,
  file: svgFile('back-backpack-example.svg', '<rect x="52" y="156" width="96" height="66" rx="16" fill="#3DB350" stroke="#30903F" stroke-width="2"/>', 'BACK: drawn behind the body'),
  front: svgFile('back-backpack-example.front.svg', '<path d="M76,158 Q71,186 74,212 M124,158 Q129,186 126,212" stroke="#2F8B3E" stroke-width="7" fill="none" stroke-linecap="round"/>', 'BACK front part: straps over the top') });
exItem({ id: 'face-glasses-example', slot: 'face', en: 'red glasses', zh: '紅色眼鏡（範例）', price: 15, plural: true,
  file: svgFile('face-glasses-example.svg', '<g fill="none" stroke="#E8382F" stroke-width="3"><circle cx="78" cy="112" r="13"/><circle cx="122" cy="112" r="13"/><path d="M91,110 Q100,104 109,110"/></g>', 'FACE') });
exItem({ id: 'held-balloon-example', slot: 'held', en: 'blue balloon', zh: '藍色氣球（範例）', price: 10, plural: false,
  file: svgFile('held-balloon-example.svg', '<path d="M156,208 Q172,170 174,142" stroke="#666" stroke-width="1.5" fill="none"/><ellipse cx="176" cy="118" rx="20" ry="24" fill="#2F7BE8"/><path d="M172,141 L180,141 L176,135 Z" fill="#2F7BE8"/><ellipse cx="169" cy="110" rx="5" ry="8" fill="#fff" opacity=".45"/>', 'HELD: the hand is painted on top afterwards') });
exItem({ id: 'hair-bob-example', slot: 'hair', en: 'bob', zh: '鮑伯頭（範例，後髮＋前髮）', price: 15, plural: false, mass: false,
  file: svgFile('hair-bob-example.svg', '<path fill="currentColor" d="M40,104 Q36,42 100,40 Q164,42 160,104 Q164,138 156,152 L44,152 Q36,138 40,104 Z"/>', 'HAIR back part: behind the head, paint with currentColor'),
  front: svgFile('hair-bob-example.front.svg', '<path fill="currentColor" d="M42,106 Q40,42 100,40 Q160,42 158,106 Q150,82 136,72 Q120,88 98,82 Q76,90 60,78 Q48,88 42,106 Z"/>\n<path fill="currentColor" d="M42,100 Q38,132 48,152 L60,152 Q52,126 56,96 Z"/><path fill="currentColor" d="M158,100 Q162,132 152,152 L140,152 Q148,126 144,96 Z"/>\n<path d="M64,60 Q80,48 98,47" stroke="#fff" stroke-opacity=".28" stroke-width="5" fill="none" stroke-linecap="round"/>', 'HAIR front part: over the face, keep eyebrows visible') });
fs.writeFileSync(path.join(OUT, 'examples', 'clothes.json'), JSON.stringify({ items: ex }, null, 2) + '\n');

/* ---------- 6. PNG copies for image tools that cannot read SVG ---------- */
const browser = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  '/usr/bin/chromium', '/usr/bin/google-chrome'].find(p => fs.existsSync(p));
if (browser) {
  for (const f of toRender) {
    const s = fs.readFileSync(f, 'utf8').match(/width="(\d+)" height="(\d+)"/);
    const r = spawnSync(browser, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1',
      `--window-size=${s[1]},${s[2]}`, `--screenshot=${f.replace(/\.svg$/, '.png')}`, pathToFileURL(f).href], { encoding: 'utf8' });
    if (r.status !== 0) console.warn('render failed', f, r.stderr);
  }
} else console.warn('no Edge/Chrome found: PNG copies skipped');
console.log(`words: ${rows.length} (P1 ${rows.filter(r => r.prio === 1).length}, P2 ${rows.filter(r => r.prio === 2).length}); guides: ${Object.keys(GUIDES).length}; examples: ${ex.length}`);
