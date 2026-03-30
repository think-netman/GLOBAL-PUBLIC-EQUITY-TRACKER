const state = {
  dashboard: null,
  selectedRank: null,
  people: [],
  filteredPeople: []
};

const PERSON_ZH = {
  "Elon Musk": "埃隆·马斯克",
  "Larry Page": "拉里·佩奇",
  "Larry Ellison": "拉里·埃里森",
  "Sergey Brin": "谢尔盖·布林",
  "Jeff Bezos": "杰夫·贝索斯",
  "Mark Zuckerberg": "马克·扎克伯格",
  "Bernard Arnault": "伯纳德·阿尔诺",
  "Steve Ballmer": "史蒂夫·鲍尔默",
  "Warren Buffett": "沃伦·巴菲特",
  "Jensen Huang": "黄仁勋",
  "Michael Dell": "迈克尔·戴尔",
  "Jim Walton": "吉姆·沃尔顿",
  "Rob Walton": "罗布·沃尔顿",
  "Alice Walton": "艾丽斯·沃尔顿",
  "Bill Gates": "比尔·盖茨",
  "Amancio Ortega": "阿曼西奥·奥特加",
  "Carlos Slim": "卡洛斯·斯利姆",
  "Mukesh Ambani": "穆克什·安巴尼",
  "Francoise Bettencourt Meyers": "弗朗索瓦丝·贝当古·迈耶斯",
  "Gautam Adani": "高塔姆·阿达尼",
  "Thomas Peterffy": "托马斯·彼得菲",
  "Ma Huateng": "马化腾",
  "Tadashi Yanai": "柳井正",
  "Zeng Yuqun": "曾毓群",
  "Stephen Schwarzman": "史蒂芬·施瓦茨曼",
  "Lei Jun": "雷军",
  "William Ding": "丁磊",
  "Jack Ma": "马云",
  "Colin Huang": "黄峥",
  "Lukas Walton": "卢卡斯·沃尔顿",
  "Miriam Adelson": "米丽娅姆·阿德尔森",
  "Eduardo Saverin": "爱德华多·萨维林",
  "Klaus-Michael Kuehne": "克劳斯-迈克尔·屈内",
  "Eric Schmidt": "埃里克·施密特",
  "Li Ka-shing": "李嘉诚",
  "Thomas Frist": "托马斯·弗里斯特",
  "He Xiangjian": "何享健",
  "Shiv Nadar": "希夫·纳达尔",
  "Phil Knight & family": "菲尔·奈特家族",
  "Masayoshi Son": "孙正义",
  "Susanne Klatten": "苏珊娜·克拉滕",
  "Robert Pera": "罗伯特·佩拉",
  "Henry Samueli": "亨利·萨缪利",
  "Sunil Mittal": "苏尼尔·米塔尔",
  "Stefan Quandt": "斯特凡·匡特",
  "Wang Chuan-Fu": "王传福",
  "Azim Premji": "阿齐姆·普莱姆基",
  "Andrew Forrest": "安德鲁·福雷斯特",
  "Takemitsu Takizaki": "泷崎武光",
  "Dilip Shanghvi": "迪利普·尚维",
  "Peter Thiel": "彼得·蒂尔"
};

const COUNTRY_ZH = {
  "United States": "美国",
  "France": "法国",
  "Spain": "西班牙",
  "Mexico": "墨西哥",
  "India": "印度",
  "China": "中国",
  "Japan": "日本",
  "Singapore": "新加坡",
  "Switzerland": "瑞士",
  "Hong Kong": "中国香港",
  "Germany": "德国",
  "Australia": "澳大利亚"
};

const QUOTE_ZH = {
  "TSLA:NASDAQ": { company: "特斯拉", focus: "电动车与自动驾驶", themes: ["电动车平台", "自动驾驶", "储能"], projects: ["特斯拉整车业务", "FSD 自动驾驶", "Megapack 储能系统"] },
  "GOOGL:NASDAQ": { company: "谷歌", focus: "搜索、云与人工智能基础设施", themes: ["搜索广告", "云计算", "生成式 AI"], projects: ["Google 搜索", "Google Cloud", "Gemini 人工智能"] },
  "ORCL:NYSE": { company: "甲骨文", focus: "数据库与云基础设施", themes: ["数据库", "企业云", "AI 基础设施"], projects: ["Oracle 数据库", "OCI 云平台", "企业应用软件"] },
  "AMZN:NASDAQ": { company: "亚马逊", focus: "电商与云计算", themes: ["电商平台", "AWS 云服务", "物流"], projects: ["亚马逊零售平台", "AWS", "履约物流网络"] },
  "META:NASDAQ": { company: "Meta", focus: "社交平台与 AI 广告", themes: ["社交平台", "数字广告", "AI 模型"], projects: ["Facebook 与 Instagram", "WhatsApp", "Meta AI"] },
  "MC:EPA": { company: "路威酩轩", focus: "全球奢侈品牌", themes: ["奢侈品牌", "皮具", "高端零售"], projects: ["路易威登", "迪奥", "LVMH 品牌矩阵"] },
  "MSFT:NASDAQ": { company: "微软", focus: "生产力软件与 AI 云", themes: ["企业软件", "云平台", "AI 助手"], projects: ["Microsoft 365", "Azure", "Copilot"] },
  "BRK.B:NYSE": { company: "伯克希尔·哈撒韦", focus: "保险与资本配置", themes: ["保险浮存金", "产业资产", "公开股票配置"], projects: ["伯克希尔保险体系", "BNSF 铁路", "伯克希尔投资组合"] },
  "NVDA:NASDAQ": { company: "英伟达", focus: "AI 加速计算平台", themes: ["GPU", "AI 数据中心", "开发者生态"], projects: ["数据中心 GPU", "CUDA 生态", "AI 网络产品"] },
  "DELL:NYSE": { company: "戴尔科技", focus: "服务器、PC 与企业基础设施", themes: ["服务器", "PC", "企业基础设施"], projects: ["戴尔终端设备", "PowerEdge 服务器", "基础设施解决方案"] },
  "WMT:NYSE": { company: "沃尔玛", focus: "折扣零售与消费分销", themes: ["大卖场", "商超", "全渠道物流"], projects: ["沃尔玛门店", "山姆会员店", "沃尔玛电商"] },
  "ITX:BME": { company: "Inditex", focus: "快时尚与全球服饰零售", themes: ["快时尚", "门店网络", "服饰供应链"], projects: ["Zara", "Inditex 品牌矩阵", "全球零售网络"] },
  "AMX:NYSE": { company: "美洲电信", focus: "无线通信与宽带基础设施", themes: ["移动通信", "光纤", "拉美电信"], projects: ["移动业务", "固定宽带", "区域通信资产"] },
  "RELIANCE:NSE": { company: "信实工业", focus: "能源、零售与数字平台", themes: ["能源", "通信", "零售"], projects: ["信实零售", "Jio 平台", "能源与新材料"] },
  "OR:EPA": { company: "欧莱雅", focus: "美妆与化妆品", themes: ["美妆品牌", "高端化妆品", "全球消费渠道"], projects: ["欧莱雅品牌矩阵", "护肤与彩妆", "全球美妆渠道"] },
  "ADANIENT:NSE": { company: "阿达尼企业", focus: "基础设施平台与产业孵化", themes: ["基础设施建设", "能源转型", "产业平台"], projects: ["阿达尼企业平台", "数据中心", "综合基础设施"] },
  "ADANIPORTS:NSE": { company: "阿达尼港口", focus: "港口与物流", themes: ["港口", "物流走廊", "贸易基础设施"], projects: ["港口码头", "物流园区", "海运基础设施"] },
  "ADANIGREEN:NSE": { company: "阿达尼绿色能源", focus: "新能源发电", themes: ["光伏", "风电", "公用事业级清洁能源"], projects: ["可再生能源项目储备", "光伏发电", "风力发电"] },
  "ADANIPOWER:NSE": { company: "阿达尼电力", focus: "电力生产与公用事业", themes: ["电力生产", "电网容量", "公用事业"], projects: ["火电资产", "配电协同", "工业供电"] },
  "IBKR:NASDAQ": { company: "盈透证券", focus: "经纪与电子交易基础设施", themes: ["经纪业务", "交易系统", "全球市场接入"], projects: ["盈透交易平台", "执行技术", "全球清算"] },
  "0700:HKG": { company: "腾讯控股", focus: "游戏、社交与数字服务", themes: ["游戏", "社交网络", "金融科技"], projects: ["微信生态", "腾讯游戏", "云与金融科技服务"] },
  "9983:TYO": { company: "迅销", focus: "全球服饰品牌与零售", themes: ["服饰", "零售运营", "全球扩张"], projects: ["优衣库", "迅销品牌矩阵", "国际门店网络"] },
  "300750:SHE": { company: "宁德时代", focus: "动力电池与储能", themes: ["动力电池", "储能", "材料规模化"], projects: ["动力电池系统", "电动车供应链", "储能产品"] },
  "BX:NYSE": { company: "黑石集团", focus: "私募股权与信用投资", themes: ["私募股权", "信用投资", "实物资产"], projects: ["黑石基金体系", "私募信贷平台", "房地产投资工具"] },
  "1810:HKG": { company: "小米集团", focus: "智能手机与 IoT 生态", themes: ["智能手机", "IoT 硬件", "互联网服务"], projects: ["小米手机", "智能家居生态", "设备服务"] },
  "NTES:NASDAQ": { company: "网易", focus: "游戏与在线服务", themes: ["网络游戏", "数字服务", "内容平台"], projects: ["网易游戏", "音乐与内容服务", "在线业务"] },
  "9988:HKG": { company: "阿里巴巴", focus: "电商与云平台", themes: ["电商", "云", "数字化交易平台"], projects: ["淘宝与天猫", "阿里云", "商家服务"] },
  "PDD:NASDAQ": { company: "拼多多", focus: "高性价比电商平台", themes: ["电商平台", "农业供应链", "跨境零售"], projects: ["拼多多", "Temu", "商家增长系统"] },
  "LVS:NYSE": { company: "拉斯维加斯金沙", focus: "综合度假村与博彩", themes: ["赌场", "综合度假村", "会展酒店"], projects: ["澳门度假村资产", "新加坡综合度假项目", "博彩运营"] },
  "KNIN:SWX": { company: "德迅", focus: "货运代理与供应链", themes: ["货运代理", "合同物流", "全球航运"], projects: ["德迅全球网络", "海运业务", "空运业务"] },
  "0001:HKG": { company: "长和", focus: "电信、零售与基础设施控股", themes: ["基础设施", "电信", "零售资产"], projects: ["长和控股资产", "全球基础设施项目", "零售业务组合"] },
  "1113:HKG": { company: "长实集团", focus: "地产开发与资产运营", themes: ["地产", "资产管理", "土地储备"], projects: ["长实项目", "物业资产组合", "综合开发"] },
  "HCA:NYSE": { company: "HCA 医疗", focus: "医院网络与医疗服务", themes: ["医院", "临床服务", "医疗系统"], projects: ["HCA 医院网络", "门诊系统", "临床服务体系"] },
  "000333:SHE": { company: "美的集团", focus: "家电与工业自动化", themes: ["家电", "暖通空调", "自动化"], projects: ["美的家电", "暖通系统", "工业自动化"] },
  "HCLTECH:NSE": { company: "HCL 科技", focus: "IT 服务与数字工程", themes: ["IT 外包", "数字工程", "企业转型"], projects: ["HCL 企业服务", "工程研发", "云转型"] },
  "NKE:NYSE": { company: "耐克", focus: "运动鞋服与消费品牌", themes: ["运动鞋", "运动服饰", "全球品牌零售"], projects: ["Nike 主品牌", "Jordan", "直营渠道"] },
  "9984:TYO": { company: "软银集团", focus: "科技控股与资本配置", themes: ["科技控股", "电信资产", "风险投资"], projects: ["软银集团", "电信与科技持股", "投资平台"] },
  "BMW:ETR": { company: "宝马", focus: "高端汽车与智能出行", themes: ["豪华车", "电动化", "出行平台"], projects: ["宝马品牌", "MINI", "高端汽车制造"] },
  "UI:NYSE": { company: "Ubiquiti", focus: "网络设备与无线连接", themes: ["网络硬件", "无线接入", "企业连接"], projects: ["Ubiquiti 产品线", "UniFi 生态", "网络管理平台"] },
  "AVGO:NASDAQ": { company: "博通", focus: "连接芯片与基础设施软件", themes: ["连接芯片", "企业软件", "数据中心基础设施"], projects: ["博通半导体", "基础设施软件", "数据中心平台"] },
  "BHARTIARTL:NSE": { company: "Bharti Airtel", focus: "无线网络与数字连接", themes: ["移动网络", "光纤", "数字服务"], projects: ["Airtel 网络", "企业连接", "消费宽带"] },
  "1211:HKG": { company: "比亚迪", focus: "电动车与电池", themes: ["整车制造", "电池系统", "新能源交通"], projects: ["比亚迪乘用车", "电池业务", "商用新能源车"] },
  "WIPRO:NSE": { company: "维布络", focus: "咨询与企业技术服务", themes: ["IT 咨询", "托管服务", "企业现代化"], projects: ["Wipro 服务体系", "咨询业务", "数字化转型"] },
  "FMG:ASX": { company: "福蒂斯丘", focus: "铁矿石与绿色工业材料", themes: ["铁矿石", "大宗商品", "绿色工业"], projects: ["矿山资产", "铁矿石出口", "绿色能源项目"] },
  "6861:TYO": { company: "基恩士", focus: "工厂传感器与自动化", themes: ["传感器", "工厂自动化", "机器视觉"], projects: ["基恩士传感器", "工业自动化工具", "工厂检测系统"] },
  "SUNPHARMA:NSE": { company: "太阳制药", focus: "制药与专科药", themes: ["仿制药", "专科药", "全球制药"], projects: ["太阳制药产品线", "专科药物", "全球制药业务"] },
  "PLTR:NASDAQ": { company: "Palantir", focus: "数据平台与国防分析", themes: ["数据平台", "政府分析", "企业 AI"], projects: ["Gotham", "Foundry", "AI 平台部署"] }
};

const summaryCards = document.getElementById("summaryCards");
const topHoldingsStrip = document.getElementById("topHoldingsStrip");
const refreshStatus = document.getElementById("refreshStatus");
const searchInput = document.getElementById("searchInput");
const peopleTbody = document.querySelector("#peopleTable tbody");
const coverageBadge = document.getElementById("coverageBadge");
const detailBody = document.getElementById("detailBody");
const detailHint = document.getElementById("detailHint");

function personZh(name) {
  return PERSON_ZH[name] || name;
}

function countryText(name) {
  if (!name) return "未知地区";
  return COUNTRY_ZH[name] ? `${COUNTRY_ZH[name]} / ${name}` : name;
}

function quoteMeta(quote) {
  return QUOTE_ZH[quote] || null;
}

function formatCompactUsd(value) {
  const number = Number(value || 0);
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    notation: "compact",
    maximumFractionDigits: 2
  }).format(number);
}

function formatChineseUsd(value) {
  const number = Number(value || 0);
  const yi = number / 1e8;
  const formatted = Number.isInteger(yi) ? yi.toFixed(0) : yi.toFixed(1);
  return `${formatted}亿美元`;
}

function formatNumber(value, digits = 2) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) {
    return "N/A";
  }
  return new Intl.NumberFormat("en-US", {
    maximumFractionDigits: digits
  }).format(Number(value));
}

function formatTime(value) {
  if (!value) return "未刷新";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("zh-CN", { hour12: false });
}

function bilingualBlock(zh, en, extraClass = "") {
  if (!en || zh === en) {
    return `<div class="${extraClass}">${zh}</div>`;
  }
  return `
    <div class="bilingual ${extraClass}">
      <span class="zh-line">${zh}</span>
      <span class="en-line">${en}</span>
    </div>
  `;
}

function renderChips(values) {
  if (!values || !values.length) return "";
  return `
    <div class="chips">
      ${values.map((value) => `<span class="chip">${value}</span>`).join("")}
    </div>
  `;
}

function localizedFocus(person) {
  const firstQuote = person.primary_quote || person.top_quote;
  const meta = firstQuote ? quoteMeta(firstQuote) : null;
  return meta?.focus || person.focus_summary || person.category || "公开持仓映射";
}

function renderSummary() {
  if (!state.dashboard) return;
  const { summary, refresh, meta } = state.dashboard;
  const cards = [
    ["已映射人物 / Tracked Billionaires", `${summary.mapped_people_count} 位`],
    ["已追踪持仓条目 / Tracked Holdings", `${summary.holdings_count} 条`],
    ["已追踪公开持仓总市值 / Tracked Value", formatChineseUsd(summary.tracked_value_usd)],
    ["行情刷新周期 / Refresh Cycle", `${Math.round(meta.holdings_interval_seconds / 60)} 分钟`]
  ];
  summaryCards.innerHTML = cards.map(([label, value]) => `
    <article class="summary-card">
      <p>${label}</p>
      <strong>${value}</strong>
    </article>
  `).join("");
  coverageBadge.textContent = `已映射 ${summary.mapped_people_count} 人`;
  refreshStatus.innerHTML = `
    <span>榜单更新时间: ${formatTime(refresh.rankings?.last_completed_at)}</span>
    <span>行情更新时间: ${formatTime(refresh.holdings?.last_completed_at)}</span>
  `;
}

function renderTopHoldings() {
  const list = state.dashboard?.top_holdings || [];
  topHoldingsStrip.innerHTML = list.map((holding) => {
    const meta = quoteMeta(holding.quote);
    const companyZh = meta?.company || holding.company;
    const focusZh = meta?.focus || holding.subsector || holding.sector || "公开持仓";
    return `
      <article class="ticker-card">
        <div class="ticker-top">
          ${bilingualBlock(companyZh, holding.company, "ticker-company")}
          <span>${holding.quote}</span>
        </div>
        ${bilingualBlock(personZh(holding.person_name), holding.person_name, "ticker-person")}
        <div class="ticker-meta">
          <span>${focusZh}</span>
          <span>${formatChineseUsd(holding.value_usd)}</span>
        </div>
      </article>
    `;
  }).join("");
}

function renderPeopleTable() {
  peopleTbody.innerHTML = state.filteredPeople.map((person) => {
    const active = person.rank === state.selectedRank ? "active-row" : "";
    return `
      <tr data-rank="${person.rank}" class="${active}">
        <td class="rank-col">#${person.rank}</td>
        <td>
          ${bilingualBlock(personZh(person.name), person.name, "person-name")}
          <div class="person-meta">${countryText(person.country)}</div>
        </td>
        <td>${formatChineseUsd(person.net_worth_usd)}</td>
        <td>
          <div class="focus-summary">${localizedFocus(person)}</div>
          ${renderChips((person.focus_chips || []).slice(0, 3))}
        </td>
        <td>${person.live_holding_rows}</td>
        <td>${formatChineseUsd(person.tracked_value_usd)}</td>
      </tr>
    `;
  }).join("");

  document.querySelectorAll("#peopleTable tbody tr").forEach((row) => {
    row.addEventListener("click", () => {
      state.selectedRank = Number(row.dataset.rank);
      renderPeopleTable();
      loadPerson(state.selectedRank);
    });
  });
}

function renderDetail(payload) {
  const { person, holdings } = payload;
  detailHint.textContent = `排名 #${person.rank}`;
  detailBody.className = "detail-body";
  detailBody.innerHTML = `
    <section class="profile-card">
      <div class="profile-top">
        <div>
          ${bilingualBlock(personZh(person.name), person.name, "detail-person-name")}
          <p>${formatChineseUsd(person.net_worth_usd)} · ${countryText(person.country)}</p>
        </div>
        <div class="profile-tag">${localizedFocus(person)}</div>
      </div>
      ${renderChips(person.focus_chips)}
      <div class="profile-projects">
        <span class="micro-label">重点项目 / Key Projects</span>
        <ul>
          ${(person.projects || []).map((project) => `<li>${project}</li>`).join("")}
        </ul>
      </div>
    </section>
    <section class="holding-grid">
      ${holdings.map((holding) => {
        const meta = quoteMeta(holding.quote);
        const companyZh = meta?.company || holding.company;
        const focusZh = meta?.focus || holding.subsector || holding.sector || "公开持仓";
        const themes = meta?.themes || holding.themes || [];
        const projects = meta?.projects || holding.projects || [];
        return `
          <article class="holding-card">
            <div class="holding-head">
              <div>
                ${bilingualBlock(companyZh, holding.company, "holding-company")}
                <p>${holding.quote}</p>
              </div>
              <span class="holding-price">${holding.currency || ""} ${formatNumber(holding.price_local, 2)}</span>
            </div>
            <div class="holding-focus">${focusZh}</div>
            ${renderChips(themes)}
            <dl class="holding-stats">
              <div><dt>估算仓位</dt><dd>${formatNumber(holding.weight_pct, 1)}%</dd></div>
              <div><dt>估算股数</dt><dd>${formatNumber(holding.shares_estimated, 0)}</dd></div>
              <div><dt>估算市值</dt><dd>${formatChineseUsd(holding.value_usd)}</dd></div>
              <div><dt>更新时间</dt><dd>${formatTime(holding.last_refreshed_at)}</dd></div>
            </dl>
            <div class="project-box">
              <span class="micro-label">具体项目 / 项目方向</span>
              <ul>
                ${projects.map((project) => `<li>${project}</li>`).join("")}
              </ul>
            </div>
            ${holding.notes ? `<p class="note">${holding.notes}</p>` : ""}
            ${holding.error ? `<p class="error">${holding.error}</p>` : ""}
          </article>
        `;
      }).join("")}
    </section>
  `;
}

function filterPeople() {
  const query = searchInput.value.trim().toLowerCase();
  if (!query) {
    state.filteredPeople = [...state.people];
  } else {
    state.filteredPeople = state.people.filter((person) => {
      const text = [
        person.name,
        personZh(person.name),
        person.country,
        COUNTRY_ZH[person.country] || "",
        person.category,
        person.focus_summary,
        localizedFocus(person),
        ...(person.focus_chips || [])
      ].join(" ").toLowerCase();
      return text.includes(query);
    });
  }
  renderPeopleTable();
}

async function loadDashboard() {
  const response = await fetch("/api/dashboard", { cache: "no-store" });
  state.dashboard = await response.json();
  state.people = state.dashboard.people
    .filter((person) => person.coverage_status === "mapped")
    .map((person) => {
      const topHolding = (state.dashboard.top_holdings || []).find((item) => item.person_rank === person.rank);
      return { ...person, top_quote: topHolding?.quote || null };
    });
  state.filteredPeople = [...state.people];
  renderSummary();
  renderTopHoldings();
  filterPeople();

  if (!state.people.some((person) => person.rank === state.selectedRank)) {
    state.selectedRank = state.people.length ? state.people[0].rank : null;
  }

  if (state.selectedRank) {
    renderPeopleTable();
    await loadPerson(state.selectedRank);
  } else {
    detailHint.textContent = "暂无可展示人物";
    detailBody.className = "detail-body empty";
    detailBody.textContent = "当前还没有已映射的人物可展示。";
  }
}

async function loadPerson(rank) {
  const response = await fetch(`/api/person?rank=${rank}`, { cache: "no-store" });
  const payload = await response.json();
  payload.person.primary_quote = payload.holdings[0]?.quote || null;
  renderDetail(payload);
}

async function triggerRefresh(kind) {
  await fetch(`/api/refresh?kind=${kind}`, { method: "POST" });
  refreshStatus.textContent = "刷新任务已加入后台队列，页面会自动更新。";
  setTimeout(loadDashboard, 4000);
}

document.getElementById("refreshHoldingsBtn").addEventListener("click", () => triggerRefresh("holdings"));
document.getElementById("refreshAllBtn").addEventListener("click", () => triggerRefresh("all"));
searchInput.addEventListener("input", filterPeople);

loadDashboard();
setInterval(loadDashboard, 60000);
