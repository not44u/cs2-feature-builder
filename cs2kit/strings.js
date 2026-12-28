// Each entry has the same order as the language switch: English, 简体中文.
export const labels = {
  navigation: ['Toolkit sections', '工具导航'],
  language: ['Language', '界面语言'],
  economy: ['Round economy', '回合经济'],
  builder: ['Feature builder', '特征构建器'],
  demo: ['Demo export', 'Demo 导出'],
  round: ['Round {n}', '第 {n} 回合'],
  done: ['Map complete', '本图结束'],
  start: ['Starting scenario', '初始局面'],
  mid: ['7–9 · Low CT funds', '7 比 9 · 劣装防守'],
  pistol: ['0–0 · Pistol round', '0 比 0 · 手枪局'],
  undo: ['Undo round', '撤销回合'],
  reset: ['Reset', '重置'],
  edit: ['Edit each player’s starting cash before the first round.', '首回合可编辑每人现金，单位为游戏内美元。'],
  cash: ['Starting cash for {player}', '{player} 初始现金'],
  gear: ['Starting gear', '基础装备'],
  ctBuy: ['CT buy plan', 'CT 购买方案'],
  tBuy: ['T buy plan', 'T 购买方案'],
  '放掉': ['Eco', '放掉'],
  '半起': ['Half buy', '半起'],
  '强起': ['Force buy', '强起'],
  '全起': ['Full buy', '全起'],
  outcome: ['Round outcome', '回合结果'],
  ct: ['CT win by elimination', 'CT 歼灭'],
  t: ['T win by elimination', 'T 歼灭'],
  defuse: ['CT defuse', 'CT 拆包'],
  bomb: ['T detonate the bomb', 'T 引爆'],
  time: ['CT win on time', 'CT 守时'],
  settle: ['Settle round →', '结算回合 →'],
  plans: ['Compare buy plans', '购买方案对比'],
  compare: ['Compare', '比较'],
  hint: ['Team totals for the same opponent buy and round outcome. Select a plan to use it.', '固定对方购买和回合结果，比较全队 5 人合计。点击方案可选用。'],
  selected: ['Selected', '已选'],
  nextCash: ['Next-round cash', '下回合现金'],
  spent: ['Spent', '本回合花费'],
  kept: ['Gear kept', '保留装备价值'],
  swap: ['Side switch · Gear resets and each player starts with {cash}.', '换边 · 清空装备，每人 {cash}'],
  overtime: ['Overtime · Gear resets and each player starts with {cash}.', '新加时 · 清空装备，每人 {cash}'],
  end: ['{winner} win the map.', '{winner} 赢下本图'],
  log: ['R{n} · {winner} · {result}', '第 {n} 回合 · {winner} · {result}'],
  ledger: ['Last round ledger', '上一回合收支'],
  player: ['Player', '选手'],
  opening: ['Start', '开局'],
  purchases: ['Spent', '购买'],
  income: ['Income', '收入'],
  capped: ['Over cap', '超上限'],
  next: ['Next round', '下回合'],
  finalCash: ['Final cash', '结束现金'],
  footer: [
    'You choose the outcome. The winning team survives by default. Both sides keep their gear on timeout. Use the Python API to add kill rewards, drop weapons or choose survivors. Refreshing clears the session.',
    '网页按指定结果结算，默认胜方全员存活，超时双方全员保枪，不自动添加击杀奖励。逐人发枪、击杀与自选存活者可使用 Python 接口。刷新即清空局面。'
  ],
  export: ['Export events from local demos', '从本地录像导出事件'],
  instructions: [
    'Run these commands from the project root. Replace matches with a .dem file or a directory. Your recordings stay on this computer.',
    '在项目根目录运行以下命令，把 matches 替换成你的 .dem 文件或目录。原始录像保留在本机。'
  ],
  sample: ['Synthetic example', '合成示例'],
  format: [
    'Events are sorted by tick. Player IDs apply to one file only. The first line of each .jsonl.gz file contains the file digest and event count.',
    '导出文件按 tick 排序，选手编号只在单个文件内有效。每个 .jsonl.gz 文件的第一行含文件摘要和事件数。'
  ],
  cashError: ['Enter a whole number from 0 to 16,000 for each player.', '每人的现金须为 0 到 16,000 之间的整数。'],
  limit: ['This session supports up to 120 rounds. Undo a round or reset to continue.', '最多可演练 120 个回合，请撤销一局或重置后再试。'],
  invalid: ['Check the starting cash and round settings, then try again.', '请检查初始现金和回合设置后重试。'],
  offline: ['Cannot reach the local simulator. Check that the server is running.', '无法连接本地模拟器，请检查服务是否正在运行。'],
  'kevlar': ['Kevlar', '防弹衣'],
  'helmet': ['Helmet', '头盔'],
  'defuse kit': ['Defuse kit', '拆弹器'],
  'flashbang': ['Flashbang', '闪光弹'],
  'smoke grenade': ['Smoke', '烟雾弹'],
  'he grenade': ['HE grenade', '高爆手雷'],
  'incendiary grenade': ['Incendiary', '燃烧弹'],
  'molotov': ['Molotov', '燃烧瓶'],
  'deagle': ['Desert Eagle', '沙漠之鹰'],
};

export const preferenceKey = 'cs2kit.language';

export function initialLanguage() {
  try {
    const saved = localStorage.getItem(preferenceKey);
    if (saved === 'en' || saved === 'zh-CN') return saved;
  } catch {
    // Local storage may be unavailable in a private window.
  }
  return /^zh(?:-|$)/i.test(navigator.language) ? 'zh-CN' : 'en';
}

export function translate(language, key, values = {}) {
  return labels[key][language === 'en' ? 0 : 1].replace(/\{(\w+)\}/g, (_, name) => values[name]);
}
