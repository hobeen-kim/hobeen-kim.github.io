// 공부하기 목록에 쓰는 스터디 그림. 그 스터디가 실제로 다루는 것을 그린다.
// 320 x 180 자리에 그리고, 색은 클래스로만 준다(분야 색과 라이트, 다크를 StudyFigure.vue가 맡는다).
//   s  선            sm  옅은 선
//   f  진한 면       m   옅은 면       p  바탕색 면(뒤 선을 가릴 때)
//   r  흐름을 나타내는 굵은 선. 카드에 마우스를 올리면 처음부터 다시 그려진다. pathLength="100"을 꼭 붙인다
//   h  강조 면
// 없는 스터디는 장 수만큼 칸을 그린 기본 그림이 나온다.

// CAN의 비트열을 CAN_H, CAN_L 파형으로 바꾼다(0은 dominant라 두 선이 벌어진다)
const wave = (bits, idle, active, x0 = 26, w = 24, slope = 5) => {
  let d = `M${x0 - 14} ${idle}`
  let y = idle
  ;[...bits].forEach((b, i) => {
    const next = b === '0' ? active : idle
    const x = x0 + i * w
    if (next !== y) d += ` L${x} ${y} L${x + slope} ${next}`
    y = next
  })
  return `${d} L${x0 + bits.length * w + 14} ${y}`
}
const BITS = '10010110100'

const range = (n) => [...Array(n).keys()]

// 처방 맵: 밭의 칸마다 뿌릴 양이 다르다
const DOSE = [
  [1, 1, 2, 2, 3, 3, 2, 1],
  [1, 2, 3, 3, 3, 2, 2, 1],
  [2, 3, 3, 2, 2, 1, 1, 1],
  [2, 2, 1, 1, 1, 1, 2, 2],
]

export const figures = {
  isobus: `
    <path class="s" d="M36 116 V92 q0 -8 8 -8 H86 L93 44 H140 V104"/>
    <path class="m" d="M36 116 V92 q0 -8 8 -8 H142 V116 Z"/>
    <path class="s" d="M36 116 V92 q0 -8 8 -8 H142"/>
    <path class="s" d="M150 118 H196"/>
    <rect class="m" x="196" y="62" width="70" height="50" rx="8"/>
    <rect class="s" x="196" y="62" width="70" height="50" rx="8"/>
    <path class="s" d="M266 98 H304 M274 98 V112 M288 98 V112 M302 98 V112"/>
    <path class="sm" d="M274 122 V134 M288 122 V134 M302 122 V134"/>
    <circle class="p s" cx="58" cy="130" r="17"/><circle class="f" cx="58" cy="130" r="5"/>
    <circle class="p s" cx="124" cy="119" r="28"/><circle class="f" cx="124" cy="119" r="8"/>
    <circle class="p s" cx="231" cy="130" r="17"/><circle class="f" cx="231" cy="130" r="5"/>
    <path class="r" pathLength="100" d="M117 62 V24 H231 V80"/>
    <rect class="h" x="108" y="58" width="18" height="14" rx="3"/>
    <rect class="h" x="222" y="78" width="18" height="14" rx="3"/>`,

  'smart-agriculture': `
    ${DOSE.map((row, y) => row.map((v, x) =>
      `<rect class="m" x="${41 + x * 30}" y="${31 + y * 30}" width="28" height="28" rx="3" opacity="${v / 3}"/>`).join('')).join('')}
    <path class="r" pathLength="100" d="M55 150 V45 H115 V135 H175 V45 H235 V135 H266"/>
    <circle class="p" cx="266" cy="135" r="11"/><circle class="h" cx="266" cy="135" r="7"/>`,

  can: `
    <path class="sm" d="M12 90 H308" stroke-dasharray="2 8"/>
    <path class="s" d="${wave(BITS, 98, 140)}"/>
    <path class="r" pathLength="100" d="${wave(BITS, 82, 40)}"/>`,

  agisostack: `
    <path class="s" d="M84 30 q-20 0 -20 20 v20 q0 20 -18 20 q18 0 18 20 v20 q0 20 20 20"/>
    <path class="s" d="M236 30 q20 0 20 20 v20 q0 20 18 20 q-18 0 -18 20 v20 q0 20 -20 20"/>
    <path class="r" pathLength="100" d="M92 90 H228"/>
    <path class="s" d="M116 90 V66 M160 90 V114 M204 90 V66"/>
    <rect class="m" x="100" y="38" width="32" height="28" rx="5"/><rect class="s" x="100" y="38" width="32" height="28" rx="5"/>
    <rect class="m" x="144" y="114" width="32" height="28" rx="5"/><rect class="s" x="144" y="114" width="32" height="28" rx="5"/>
    <rect class="m" x="188" y="38" width="32" height="28" rx="5"/><rect class="s" x="188" y="38" width="32" height="28" rx="5"/>`,

  ardupilot: `
    <path class="s" d="M104 44 L216 136 M216 44 L104 136"/>
    ${[[104, 44], [216, 44], [104, 136], [216, 136]].map(([x, y]) => `
      <circle class="m" cx="${x}" cy="${y}" r="27"/>
      <path class="r" pathLength="100" d="M${x} ${y - 27} a27 27 0 1 1 -27 27"/>
      <circle class="f" cx="${x}" cy="${y}" r="5"/>`).join('')}
    <rect class="p s" x="138" y="62" width="44" height="56" rx="14"/>
    <path class="f" d="M160 74 l9 16 h-18 Z"/>`,

  database: `
    <rect class="p s" x="34" y="36" width="104" height="108" rx="8"/>
    <path class="m" d="M34 62 V44 q0 -8 8 -8 H130 q8 0 8 8 V62 Z"/>
    <path class="s" d="M34 62 H138 M34 89 H138 M34 116 H138 M70 62 V144"/>
    <rect class="p s" x="204" y="50" width="84" height="80" rx="8"/>
    <path class="m" d="M204 76 V58 q0 -8 8 -8 H280 q8 0 8 8 V76 Z"/>
    <path class="s" d="M204 76 H288 M204 103 H288 M236 76 V130"/>
    <rect class="h" x="80" y="96" width="46" height="13" rx="4"/>
    <rect class="h" x="212" y="83" width="16" height="13" rx="4"/>
    <path class="r" pathLength="100" d="M138 102 H171 V89 H204"/>`,

  'db-optimization': `
    <path class="sm" d="M160 44 L78 76 M160 44 V76 M78 98 L56 130 M78 98 L100 130 M160 98 L138 130 M160 98 L182 130 M242 98 L264 130 M56 141 H264"/>
    <rect class="m" x="134" y="22" width="52" height="22" rx="5"/>
    ${[78, 160, 242].map((x) => `<rect class="m" x="${x - 26}" y="76" width="52" height="22" rx="5"/>`).join('')}
    ${[56, 100, 138, 182, 264].map((x) => `<rect class="p s" x="${x - 16}" y="130" width="32" height="24" rx="5"/>`).join('')}
    <path class="r" pathLength="100" d="M160 33 L242 87 L220 142"/>
    <rect class="h" x="204" y="130" width="32" height="24" rx="5"/>`,

  kubernetes: `
    <rect class="f" x="36" y="22" width="248" height="16" rx="5"/>
    <path class="sm" d="M71 38 V60 M160 38 V60 M249 38 V60"/>
    ${[36, 125, 214].map((x) => `<rect class="p s" x="${x}" y="60" width="70" height="94" rx="9"/>`).join('')}
    ${[[48, 74], [74, 74], [48, 100], [137, 74], [163, 74], [137, 100], [163, 100], [137, 126], [226, 74], [252, 74], [226, 100]]
      .map(([x, y]) => `<rect class="m" x="${x}" y="${y}" width="20" height="20" rx="4"/>`).join('')}
    <rect class="s" x="75" y="101" width="18" height="18" rx="4" stroke-dasharray="4 5"/>
    <path class="r" pathLength="100" d="M84 110 C104 168 226 168 262 118"/>
    <rect class="h" x="252" y="100" width="20" height="20" rx="4"/>`,

  observability: `
    <path class="s" d="M36 24 V150 H292"/>
    <path class="sm" d="M36 66 H292" stroke-dasharray="3 8"/>
    ${[18, 24, 16, 28, 22, 44, 62, 54, 30, 20, 24, 18].map((h, i) => `<rect class="m" x="${48 + i * 20}" y="${150 - h}" width="12" height="${h - 2}" rx="2"/>`).join('')}
    <path class="r" pathLength="100" d="M44 118 C74 104 90 126 116 112 S150 104 164 66 S188 34 204 58 S238 116 286 104"/>
    <circle class="p" cx="184" cy="44" r="11"/><circle class="h" cx="184" cy="44" r="7"/>`,

  webrtc: `
    <rect class="m" x="134" y="18" width="52" height="30" rx="6"/><rect class="s" x="134" y="18" width="52" height="30" rx="6"/>
    <path class="s" d="M144 33 h2 M154 33 h20"/>
    <path class="sm" d="M134 34 H64 V72 M186 34 H256 V78" stroke-dasharray="3 8"/>
    <rect class="p s" x="42" y="74" width="44" height="76" rx="8"/><path class="s" d="M58 140 h12"/>
    <rect class="p s" x="212" y="80" width="84" height="54" rx="7"/><path class="s" d="M200 148 H308"/>
    <circle class="m" cx="254" cy="101" r="8"/><path class="m" d="M238 126 q0 -14 16 -14 t16 14 Z"/>
    <path class="r" pathLength="100" d="M88 112 H210"/>`,

  'android-internals': `
    ${[0, 1, 2, 3].map((i) => `<rect class="${i % 2 ? 'p s' : 'm'}" x="52" y="${22 + i * 36}" width="216" height="28" rx="7"/>`).join('')}
    <rect class="s" x="52" y="22" width="216" height="28" rx="7"/><rect class="s" x="52" y="94" width="216" height="28" rx="7"/>
    <path class="r" pathLength="100" d="M100 36 V72 H160 V108 H220 V144"/>
    ${[[100, 36], [160, 72], [220, 108], [220, 144]].map(([x, y]) => `<circle class="h" cx="${x}" cy="${y}" r="7"/>`).join('')}`,

  security: `
    <path class="sm" d="M262 90 H312" stroke-dasharray="3 8"/>
    <rect class="p s" x="16" y="58" width="84" height="64" rx="32"/>
    <rect class="m" x="78" y="80" width="62" height="20" rx="10"/><rect class="s" x="78" y="80" width="62" height="20" rx="10"/>
    <path class="s" d="M146 58 h-6 a32 32 0 0 0 0 64 h6"/>
    <path class="s" d="M174 58 h6 a32 32 0 0 1 0 64 h-6"/>
    <rect class="m" x="180" y="80" width="62" height="20" rx="10"/><rect class="s" x="180" y="80" width="62" height="20" rx="10"/>
    <rect class="s" x="220" y="58" width="84" height="64" rx="32"/>
    <path class="r" pathLength="100" d="M8 90 H150"/>
    <path class="s" d="M160 22 V42 M142 28 l7 16 M178 28 l-7 16 M160 158 V138 M142 152 l7 -16 M178 152 l-7 -16"/>`,

  'infosec-engineer': `
    <rect class="sm" x="96" y="14" width="140" height="146" rx="10"/>
    <rect class="p s" x="84" y="24" width="140" height="136" rx="10"/>
    <path class="sm" d="M100 50 H118"/><circle class="s" cx="134" cy="50" r="8"/><circle class="s" cx="158" cy="50" r="8"/><circle class="f" cx="182" cy="50" r="8"/><circle class="s" cx="206" cy="50" r="8"/><path class="sm" d="M100 78 H118"/><circle class="f" cx="134" cy="78" r="8"/><circle class="s" cx="158" cy="78" r="8"/><circle class="s" cx="182" cy="78" r="8"/><circle class="s" cx="206" cy="78" r="8"/><path class="sm" d="M100 106 H118"/><circle class="s" cx="134" cy="106" r="8"/><circle class="s" cx="158" cy="106" r="8"/><circle class="s" cx="182" cy="106" r="8"/><circle class="f" cx="206" cy="106" r="8"/><path class="sm" d="M100 134 H118"/><circle class="s" cx="134" cy="134" r="8"/><circle class="f" cx="158" cy="134" r="8"/><circle class="s" cx="182" cy="134" r="8"/><circle class="s" cx="206" cy="134" r="8"/>
    <path class="r" pathLength="100" d="M232 108 L252 130 L296 66"/>`,

  oauth: `
    <path class="m" d="M160 18 l30 10 v22 q0 22 -30 34 q-30 -12 -30 -34 v-22 Z"/>
    <path class="s" d="M160 18 l30 10 v22 q0 22 -30 34 q-30 -12 -30 -34 v-22 Z M148 50 l9 9 l16 -18"/>
    <circle class="p s" cx="58" cy="112" r="14"/><path class="p s" d="M30 156 q0 -26 28 -26 t28 26 Z"/>
    <rect class="p s" x="228" y="100" width="68" height="56" rx="8"/><path class="s" d="M228 116 H296"/>
    <path class="r" pathLength="100" d="M80 96 C92 66 104 54 126 48 M194 48 C228 54 250 66 262 96"/>
    <path class="sm" d="M100 140 H216" stroke-dasharray="3 8"/>
    <rect class="h" x="244" y="127" width="36" height="16" rx="5"/>`,

  keycloak: `
    <path class="r" pathLength="100" d="M124 72 L78 48 M124 108 L78 132 M196 72 L242 48 M196 108 L242 132"/>
    ${[[34, 28], [34, 116], [242, 28], [242, 116]].map(([x, y]) => `<rect class="p s" x="${x}" y="${y}" width="44" height="36" rx="7"/><path class="s" d="M${x} ${y + 12} h44"/>`).join('')}
    <path class="m" d="M160 38 l45 26 v52 l-45 26 l-45 -26 v-52 Z"/><path class="s" d="M160 38 l45 26 v52 l-45 26 l-45 -26 v-52 Z"/>
    <circle class="f" cx="160" cy="80" r="13"/><path class="f" d="M154 86 h12 l5 28 h-22 Z"/>`,

  zanzibar: `
    <path class="sm" d="M66 40 L154 62 M66 140 L154 118 M66 140 L154 62 M172 118 L250 90"/>
    <path class="r" pathLength="100" d="M56 90 L160 62 L262 90"/>
    ${[40, 140].map((y) => `<circle class="p s" cx="56" cy="${y}" r="14"/>`).join('')}
    <circle class="h" cx="56" cy="90" r="14"/>
    ${[62, 118].map((y) => `<rect class="m" x="142" y="${y - 16}" width="36" height="32" rx="8"/><rect class="s" x="142" y="${y - 16}" width="36" height="32" rx="8"/>`).join('')}
    <path class="p s" d="M244 62 h26 l14 14 v42 h-40 Z M270 62 v14 h14"/>`,

  spicedb: `
    <rect class="p s" x="34" y="30" width="100" height="120" rx="9"/>
    <path class="s" d="M50 54 H94 M62 76 H110 M62 98 H100 M50 120 H70"/>
    <path class="m" d="M206 56 v72 q0 14 40 14 t40 -14 v-72 Z"/>
    <path class="s" d="M206 56 v72 q0 14 40 14 t40 -14 v-72"/><ellipse class="p s" cx="246" cy="56" rx="40" ry="13"/>
    <path class="sm" d="M142 98 H198" stroke-dasharray="3 8"/>
    <path class="r" pathLength="100" d="M228 104 l13 13 l24 -28"/>`,

  'ai-agent-workflow': `
    <path class="s" d="M82 78 H104 M104 40 V116 M104 40 H128 M104 78 H128 M104 116 H128 M192 40 H216 M192 78 H238 M192 116 H216 M216 40 V116"/>
    <rect class="f" x="30" y="60" width="52" height="36" rx="8"/>
    ${[40, 78, 116].map((y) => `<rect class="m" x="128" y="${y - 14}" width="64" height="28" rx="7"/><rect class="s" x="128" y="${y - 14}" width="64" height="28" rx="7"/>`).join('')}
    <path class="p s" d="M264 52 l28 26 l-28 26 l-28 -26 Z"/>
    <path class="r" pathLength="100" d="M264 104 V152 H56 V104 M46 114 L56 103 L66 114"/>`,

  'supervised-learning': `
    <path class="s" d="M36 24 V150 H292"/>
    ${[[66, 48], [92, 74], [70, 96], [112, 44], [128, 80], [58, 124], [100, 112], [150, 46]].map(([x, y]) => `<circle class="p s" cx="${x}" cy="${y}" r="7"/>`).join('')}
    ${[[212, 60], [244, 42], [268, 76], [226, 96], [190, 124], [252, 116], [156, 132], [276, 128]].map(([x, y]) => `<rect class="h" x="${x - 7}" y="${y - 7}" width="14" height="14" rx="3"/>`).join('')}
    <path class="r" pathLength="100" d="M196 22 C186 60 174 74 160 94 S124 118 116 150"/>`,
}

// 그림이 없는 스터디: 장 수만큼 칸을 채운다
export const fallbackFigure = (chapters) => {
  const cols = 12
  const n = Math.min(Math.max(chapters, 1), 60)
  const rows = Math.ceil(n / cols)
  const top = 90 - rows * 11
  return range(n).map((i) =>
    `<rect class="${i === 0 ? 'h' : 'm'}" x="${30 + (i % cols) * 22}" y="${top + Math.floor(i / cols) * 22}" width="17" height="17" rx="4"/>`).join('')
}
