// Canal 2 · motor 3D cartoon determinístico (Three.js, render quadro a quadro)
// Visual: MeshToonMaterial (4 faixas) + contorno inverted hull + bloom HDR + vinheta/granulado + câmera em movimento.
// O roteiro do episódio é carregado de ?roteiro=<caminho relativo a motor3d/> (ver pipeline/render_frames.py).
//
// Parametrização (Passo 2): cada cena 3D do roteiro pode trazer um bloco "motor" com
//   universo.corpo_central / satelite / orbita / camera / setas / rastro,
//   overlay.modo ("legenda" | "banner" | "limpo") e anotacoes[].
// Sem bloco "motor", os shots "A" e "B" usam os valores do piloto ep001 (LEGADO), reproduzindo-o bit a bit.
//
// Tipos de cena (Passo 4, anti-loop): motor.tipo escolhe o cenário em vez da órbita repetida:
//   "orbita" (padrao; comportamento original), "superficie" (chao lunar, astronautas, bandeira,
//   modulo pousado e planeta no ceu) e "descida" (modulo pousando com chama e poeira).
//   cenas longas devem trocar de tipo/cena em vez de repetir a mesma orbita em loop.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { AfterimagePass } from 'three/addons/postprocessing/AfterimagePass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
// Passo 6: módulos cinematográficos reutilizáveis (motor3d/cenas3d/)
import { criarMaterialFresnel, materialPBR, materialOrganico, aplicarDeslocamento, atualizarDeslocamentos } from './cenas3d/materiais.js';
import { aplicarPresetLuz } from './cenas3d/iluminacao.js';
import { PRESETS_ANGULO, movimentarCamera } from './cenas3d/cameras.js';
import { criarFluxoParticulas } from './cenas3d/particulas.js';

const W = 1280, H = 720;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const easeOutCubic = (k) => 1 - Math.pow(1 - clamp(k, 0, 1), 3);
const easeInOut = (k) => { k = clamp(k, 0, 1); return k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; };
const easeOutBack = (k) => { k = clamp(k, 0, 1); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2); };
const suave = (t, a, b, fade = 0.3) => clamp((t - a) / fade, 0, 1) * clamp((b - t) / fade, 0, 1);
function rng(seed) { let s = seed >>> 0; return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }
const fmtBR = (v, casas) => v.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });

const ROTEIRO_PADRAO = '../episodios/ep001_por_que_a_lua_nao_cai/roteiro.json';
const roteiroUrl = new URLSearchParams(location.search).get('roteiro') || ROTEIRO_PADRAO;
const roteiro = await (await fetch(roteiroUrl, { cache: 'no-store' })).json();
const CENAS = {};
for (const c of roteiro.cenas || []) if (c.tipo === '3d' && c.shot) CENAS[c.shot] = c;
const SHOTS = Object.keys(CENAS);
if (!SHOTS.length) throw new Error('roteiro sem cenas 3d');

// ---------- configuração do motor: padrão genérico + legado do piloto ep001 ----------
const BASE_GENERICO = {
  tipo: 'orbita',
  superficie: {
    chao_pos: [0, -4.3, -1], chao_escala: [7, 2.6, 7],
    ceu: { textura: 'terra', pos: [3.4, 2.0, -6], escala: 0.55 },
    astronautas: [
      { pos: [-1.4, -1.62, 0], escala: 1.0, aceno: true },
      { pos: [0.1, -1.62, -0.5], escala: 0.92, aceno: false },
    ],
    bandeira: { pos: [1.7, -1.62, -0.3] },
    modulo: { pos: [-3.1, -1.05, -1.6], escala: 0.85, visivel: true },
    camera: { pos_ini: [-0.3, 0.5, 9.6], pos_fim: [0.6, 0.15, 8.7], look_ini: [-0.2, -0.8, 0], look_fim: [0.1, -0.85, 0] },
  },
  descida: {
    chao_pos: [0, -4.3, -1], chao_escala: [7, 2.6, 7],
    ceu_visivel: false, ceu: { textura: 'terra', pos: [3.8, 2.2, -6], escala: 0.5 },
    modulo_ini: [2.2, 2.4, -0.5], modulo_fim: [0.2, -0.95, -0.5], escala: 1.0, t_pouso: null,
    camera: { pos_ini: [-0.3, 0.6, 10.2], pos_fim: [0.3, 0.3, 9.2], look_ini: [0.8, -0.2, 0], look_fim: [0.4, -0.7, 0] },
  },
  universo: {
    corpo_central: { textura: 'terra', cor: null, escala: 1.35, rot_base: 0.6, rot_vel: 0.11, inclinacao: 0.15, contorno_cor: 0x05060f },
    satelite: { textura: 'lua', cor: null, escala: 0.44, rot_base: -0.4, rot_vel: 0.2, contorno_cor: 0x05060f },
    orbita: { e2: [0, 0.20, 0.42], R: 3.0, centro: [-1.35, -0.35, 0], theta_inicio: 0.5, theta_vel: -0.62, cor: 0x5f86ff, opacidade: 0.42 },
    camera: { pos_ini: [0.05, 0.55, 10.7], pos_fim: [0.45, 0.25, 9.8], look_ini: [-0.35, -0.15, 0], look_fim: [-0.2, -0.15, 0] },
    setas: {
      velocidade: { visivel: true, comp: 1.2, esp: 1.35, cor: [0.18, 1.55, 2.9] },
      gravidade: { visivel: true, comp: 0.9, esp: 1.1, cor: [3.0, 1.05, 0.12] },
      pulso_amp: 0.14, pulso_freq: 5.2,
    },
    rastro: { n: 42, dt: 0.07, cor: [0.25, 1.35, 2.6], opacidade: 0.95 },
  },
  overlay: { modo: null, legenda_janela: [1.65, null, 0.35], banner_t_inicio: null, banner_janela: [0, 0.45] },
  anotacoes: [],
  // padrão visual do Passo 5 (ligado por padrão; o legado A/B do ep001 desliga para continuar pixel-idêntico)
  angulo: null,              // preset de câmera: "aberto" | "close" | "rasante" | "primeira_pessoa" (só orbita)
  fresnel: { visivel: true, intensidade: 1.0, cor: [0.35, 0.75, 1.6] },
  atmosfera: { visivel: true, intensidade: 0.85, cor: [0.25, 0.6, 1.9], escala: 1.14 },
  particulas: { visivel: true, velocidade: 0.35, direcao: [1, 0, 0], fluxo: 'deriva', cor: [0.8, 0.9, 1.0], tamanho: 0.045 },
  camera_organica: true,
  cards_desaparecer: true,
  // Passo 6: arquitetura modular (defaults = comportamento atual; campos novos só agem quando declarados)
  preset_luz: 'cosmico',     // cosmico | microscopio | estudio_tech | laboratorio
  material: null,            // material dos astros: null=toon | "pbr" | "organico_fresnel" (ou por corpo: universo.*.material)
  deslocamento: null,        // {amplitude, frequencia, velocidade} — ruído procedural nos vértices
  movimento_camera: null,    // null | "flythrough" | "orbital_focus" | "cut_zoom"
  pos: { dof: { visivel: false, abertura: 0.0008, maxblur: 0.008 },
         desfoque_movimento: { visivel: false, damp: 0.82 } },
};
const LEGADO_OFF = { fresnel: { visivel: false }, atmosfera: { visivel: false }, particulas: { visivel: false }, camera_organica: false, cards_desaparecer: false };
const LEGADO = {
  A: { ...LEGADO_OFF },
  B: {
    ...LEGADO_OFF,
    universo: {
      corpo_central: { escala: 1.3, rot_vel: 0.16 },
      satelite: { escala: 0.45 },
      orbita: { e2: [0, 0.14, 0.32], R: 3.4, centro: [1.35, -0.65, 0], theta_inicio: 2.95, theta_vel: -0.16 },
      camera: { pos_ini: [-0.50, 0.60, 9.6], pos_fim: [0.05, 0.25, 8.9], look_ini: [-0.05, -0.20, 0], look_fim: [0.05, -0.30, 0] },
      setas: {
        velocidade: { comp: 1.75, esp: 1.0 },
        gravidade: { comp: 1.15, esp: 1.0 },
      },
    },
    overlay: { modo: 'banner' },
    anotacoes: [
      { classe: 'vel', texto: 'velocidade', direcao: 'velocidade', extra: 0.42, extra_vel: 0, extra_grav: 0, dy: -26, t_in: 0.35, fade_in: 0.4, t_out: 6.55, fade_out: 0.35 },
      { classe: 'grav', texto: 'gravidade', direcao: 'gravidade', extra: 0.62, extra_vel: -0.30, extra_grav: 0, dy: -24, t_in: 0.75, fade_in: 0.4, t_out: 6.55, fade_out: 0.35 },
    ],
  },
};

function mesclar(base, extra) {
  if (Array.isArray(base) || Array.isArray(extra) || base === null || extra === null ||
      typeof base !== 'object' || typeof extra !== 'object' || base === undefined || extra === undefined) {
    return extra === undefined ? base : extra;
  }
  const out = { ...base };
  for (const k of Object.keys(extra)) out[k] = mesclar(base[k], extra[k]);
  return out;
}

// presets de ângulo: importados de cenas3d/cameras.js (PRESETS_ANGULO)

function montarConfig(shot) {
  const c = CENAS[shot];
  const base = mesclar(JSON.parse(JSON.stringify(BASE_GENERICO)), JSON.parse(JSON.stringify(LEGADO[shot] || {})));
  const preset = PRESETS_ANGULO[(c.motor || {}).angulo];
  const cfg = mesclar(mesclar(base, preset || {}), c.motor || {});
  if (cfg.overlay.modo == null) {
    const t = c.textos || {};
    cfg.overlay.modo = (t.final != null || t.final_html != null) ? 'banner' : ((c.chamada != null || t.legenda != null) ? 'legenda' : 'limpo');
  }
  if (cfg.overlay.banner_t_inicio == null) cfg.overlay.banner_t_inicio = (c.textos && c.textos.banner_t_inicio != null) ? c.textos.banner_t_inicio : 4.15;
  cfg._e2 = new THREE.Vector3(...cfg.universo.orbita.e2).normalize();
  cfg._centro = new THREE.Vector3(...cfg.universo.orbita.centro);
  return cfg;
}
const CFG = {};
for (const s of SHOTS) CFG[s] = montarConfig(s);
const RASTRO_MAX = Math.max(1, ...SHOTS.map(s => Number(CFG[s].universo.rastro.n) || 1));
// relevo (normal/bump) só quando o episódio tem alguma cena fora do legado A/B sem motor —
// o piloto ep001 continua pixel-idêntico.
const USAR_RELEVO = SHOTS.some(s => !(LEGADO[s] && !CENAS[s].motor));

// ---------- renderer + composer ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.getElementById('app').insertBefore(renderer.domElement, document.getElementById('overlay'));

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x050814);
const camera = new THREE.PerspectiveCamera(38, W / H, 0.1, 300);

// ---------- texturas cartoon ----------
function texturaTerra() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512;
  const g = c.getContext('2d'); const r = rng(7);
  const grad = g.createLinearGradient(0, 0, 0, 512);
  grad.addColorStop(0, '#2f86f5'); grad.addColorStop(0.5, '#1b5fd6'); grad.addColorStop(1, '#123f9e');
  g.fillStyle = grad; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 26; i++) {
    g.fillStyle = `rgba(80,170,255,${0.10 + r() * 0.08})`;
    g.beginPath(); g.ellipse(r() * 1024, 80 + r() * 352, 30 + r() * 70, 14 + r() * 30, r() * 3, 0, 7); g.fill();
  }
  const clusters = [[150, 190], [300, 300], [460, 170], [560, 300], [700, 210], [820, 330], [900, 150], [60, 340], [380, 400]];
  for (const [cx, cy] of clusters) {
    const n = 7 + Math.floor(r() * 6);
    for (let i = 0; i < n; i++) {
      const dx = (r() - 0.5) * 120, dy = (r() - 0.5) * 78;
      const rx = 18 + r() * 36, ry = 14 + r() * 26;
      g.fillStyle = i % 3 === 0 ? '#2f9e4d' : '#4cc35a';
      g.beginPath(); g.ellipse(cx + dx, cy + dy, rx, ry, r() * 3, 0, 7); g.fill();
    }
    g.fillStyle = 'rgba(24,110,60,0.55)';
    g.beginPath(); g.ellipse(cx + 8, cy + 10, 30, 12, 0.4, 0, 7); g.fill();
  }
  g.fillStyle = '#eef6ff';
  g.beginPath(); g.ellipse(512, -18, 620, 88, 0, 0, 7); g.fill();
  g.beginPath(); g.ellipse(512, 530, 660, 82, 0, 0, 7); g.fill();
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.wrapS = THREE.RepeatWrapping; tex.anisotropy = 4;
  return tex;
}
function texturaLua() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512;
  const g = c.getContext('2d'); const r = rng(21);
  const grad = g.createLinearGradient(0, 0, 0, 512);
  grad.addColorStop(0, '#e2e4ee'); grad.addColorStop(1, '#a9adc0');
  g.fillStyle = grad; g.fillRect(0, 0, 1024, 512);
  for (let i = 0; i < 9; i++) {
    g.fillStyle = `rgba(96,100,128,${0.16 + r() * 0.12})`;
    g.beginPath(); g.ellipse(r() * 1024, 90 + r() * 330, 50 + r() * 90, 30 + r() * 50, r() * 3, 0, 7); g.fill();
  }
  for (let i = 0; i < 48; i++) {
    const x = r() * 1024, y = 40 + r() * 432, rad = 7 + r() * 30;
    g.fillStyle = 'rgba(92,96,122,0.42)'; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 2.2; g.beginPath(); g.arc(x, y, rad, Math.PI * 0.95, Math.PI * 1.75); g.stroke();
    g.fillStyle = 'rgba(60,64,88,0.30)'; g.beginPath(); g.arc(x + rad * 0.15, y + rad * 0.12, rad * 0.55, 0, 7); g.fill();
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return tex;
}
function texturaSolida(hex) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256;
  const g = c.getContext('2d'); const r = rng(99);
  const grad = g.createLinearGradient(0, 0, 0, 256);
  grad.addColorStop(0, '#ffffff'); grad.addColorStop(0.35, hex); grad.addColorStop(1, '#000000');
  g.fillStyle = grad; g.fillRect(0, 0, 512, 256);
  g.globalAlpha = 0.16;
  for (let i = 0; i < 28; i++) {
    g.fillStyle = r() < 0.5 ? '#ffffff' : '#000000';
    g.beginPath(); g.ellipse(r() * 512, r() * 256, 12 + r() * 46, 8 + r() * 24, r() * 3, 0, 7); g.fill();
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return tex;
}

// Passo 5: relevo procedural — deriva normalMap (e roughnessMap) da luminância das texturas cartoon,
// para a luz do Sol revelar crateras/continentes em vez de esferas lisas.
function mapaDeCanvas(origem, fn) {
  const w = origem.width, h = origem.height;
  const src = origem.getContext('2d').getImageData(0, 0, w, h).data;
  const altura = (x, y) => {
    const i = (((y + h) % h) * w + ((x + w) % w)) * 4;
    return (src[i] * 0.299 + src[i + 1] * 0.587 + src[i + 2] * 0.114) / 255;
  };
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); const img = g.createImageData(w, h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = (altura(x + 1, y) - altura(x - 1, y)) * 2.2;
    const dy = (altura(x, y + 1) - altura(x, y - 1)) * 2.2;
    const [r, gg, b] = fn(altura(x, y), dx, dy);
    const i = (y * w + x) * 4;
    img.data[i] = r; img.data[i + 1] = gg; img.data[i + 2] = b; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.NoColorSpace; tex.wrapS = THREE.RepeatWrapping; tex.anisotropy = 4;
  return tex;
}
const MAPAS_RELEVO = {};
function mapasRelevo(tipo, canvas) {
  const chave = tipo + '|' + canvas.width;
  if (!MAPAS_RELEVO[chave]) {
    MAPAS_RELEVO[chave] = {
      normal: mapaDeCanvas(canvas, (_h, dx, dy) => {
        const inv = 1 / Math.hypot(dx, dy, 1);
        return [(-dx * inv * 0.5 + 0.5) * 255, (dy * inv * 0.5 + 0.5) * 255, (inv * 0.5 + 0.5) * 255];
      }),
      rugosidade: mapaDeCanvas(canvas, (h) => { const v = 150 + h * 90; return [v, v, v]; }),
    };
  }
  return MAPAS_RELEVO[chave];
}

// toon em 4 faixas
const gradMap = new THREE.DataTexture(new Uint8Array([70, 140, 210, 255]), 4, 1, THREE.RedFormat);
gradMap.minFilter = THREE.NearestFilter; gradMap.magFilter = THREE.NearestFilter; gradMap.needsUpdate = true;

// ---------- objetos ----------
const MATERIAIS = {};
function materialAstro(cfg) {
  const tipo = cfg.textura || 'cor';
  const cor = cfg.cor || '#7f8fa6';
  const tipoMat = cfg.material || 'toon';
  const chave = `${tipo}|${cor}|${tipoMat}|${cfg.deslocamento ? JSON.stringify(cfg.deslocamento) : ''}`;
  if (!MATERIAIS[chave]) {
    let map = null;
    if (tipo === 'terra') map = texturaTerra();
    else if (tipo === 'lua') map = texturaLua();
    else map = texturaSolida(cor);
    const rel = (USAR_RELEVO && (tipo === 'terra' || tipo === 'lua') && map && map.image) ? mapasRelevo(tipo, map.image) : null;
    let mat;
    if (tipoMat === 'pbr') {
      mat = materialPBR({ map, normalMap: rel ? rel.normal : null, roughnessMap: rel ? rel.rugosidade : null,
                          roughness: cfg.rugosidade ?? 0.85, metalness: cfg.metalidade ?? 0.05 });
    } else if (tipoMat === 'organico' || tipoMat === 'organico_fresnel' || tipoMat === 'sss') {
      mat = materialOrganico({ cor: cfg.cor || '#d98a7a', map: tipo === 'cor' ? null : map,
                               normalMap: rel ? rel.normal : null, roughness: cfg.rugosidade ?? 0.45 });
    } else {
      mat = new THREE.MeshToonMaterial({ map, gradientMap: gradMap });
      if (rel) {
        mat.normalMap = rel.normal;
        if ('roughnessMap' in mat) mat.roughnessMap = rel.rugosidade;
        mat.bumpMap = rel.rugosidade; mat.bumpScale = 0.6;
      }
    }
    if (cfg.deslocamento) aplicarDeslocamento(mat, cfg.deslocamento);
    MATERIAIS[chave] = mat;
  }
  return MATERIAIS[chave];
}
function criarAstro(raioBase, cfg, corContorno = 0x05060f) {
  const grp = new THREE.Group();
  const geo = new THREE.SphereGeometry(1, 64, 48);
  const malha = new THREE.Mesh(geo, materialAstro(cfg));
  const cont = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 36), new THREE.MeshBasicMaterial({ color: corContorno, side: THREE.BackSide }));
  cont.scale.setScalar(1.04);
  // halo Fresnel/atmosfera aditivo (módulo materiais.js; intensidade por cena em aplicarEstiloCena)
  const haloMat = criarMaterialFresnel([0.35, 0.75, 1.6], 0);
  const halo = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 36), haloMat);
  halo.scale.setScalar(1.16);
  grp.add(malha, cont, halo);
  grp.scale.setScalar(raioBase);
  grp.userData.malha = malha;
  grp.userData.contorno = cont;
  grp.userData.halo = halo;
  return grp;
}
const terra = criarAstro(1.55, CFG[SHOTS[0]].universo.corpo_central);
scene.add(terra);
const lua = criarAstro(0.46, CFG[SHOTS[0]].universo.satelite);
scene.add(lua);

// luz (valores iniciais = preset cosmico; aplicarEstiloCena reaplica o preset da cena)
const ambienteLuz = new THREE.AmbientLight(0x8fa8ff, 0.55);
scene.add(ambienteLuz);
const sol = new THREE.DirectionalLight(0xfff0d8, 3.1); sol.position.set(6.5, 4.5, 7.5);
sol.castShadow = true;
sol.shadow.mapSize.set(1024, 1024);
sol.shadow.camera.left = -8; sol.shadow.camera.right = 8;
sol.shadow.camera.top = 8; sol.shadow.camera.bottom = -8;
sol.shadow.camera.near = 1; sol.shadow.camera.far = 30;
sol.shadow.bias = -0.0006;
scene.add(sol); scene.add(sol.target);
const contra = new THREE.DirectionalLight(0x4f6fff, 1.1); contra.position.set(-7, 2, -6); scene.add(contra); scene.add(contra.target);
const praticaLuz = new THREE.PointLight(0xffffff, 0, 14, 2); praticaLuz.position.set(0, 3, 4); scene.add(praticaLuz);
const LUZES = { ambiente: ambienteLuz, sol, contra, pratica: praticaLuz };
// ambiente de reflexões para PBR/orgânico (RoomEnvironment via PMREM; só fora do preset cosmico)
const pmrem = new THREE.PMREMGenerator(renderer);
let ambienteSalaTex = null;
function ambienteSala() {
  if (!ambienteSalaTex) ambienteSalaTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  return ambienteSalaTex;
}

// estrelas
const estrelasGeo = new THREE.BufferGeometry();
{
  const r = rng(42); const N = 1100; const pos = new Float32Array(N * 3); const col = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    const u = r() * 2 - 1, th = r() * Math.PI * 2, rad = 26 + r() * 40, s = Math.sqrt(1 - u * u);
    pos[i * 3] = Math.cos(th) * s * rad; pos[i * 3 + 1] = u * rad; pos[i * 3 + 2] = Math.sin(th) * s * rad - 12;
    const hdr = r() < 0.055;
    const c = new THREE.Color().setRGB(hdr ? 2.6 : 0.65 + r() * 0.55, hdr ? 2.6 : 0.72 + r() * 0.45, hdr ? 3.4 : 0.9 + r() * 0.4);
    col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
  }
  estrelasGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  estrelasGeo.setAttribute('color', new THREE.BufferAttribute(col, 3));
}
const estrelas = new THREE.Points(estrelasGeo, new THREE.PointsMaterial({ size: 0.22, vertexColors: true, sizeAttenuation: true, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending }));
scene.add(estrelas);

// nebulosas suaves
function spriteNebulosa(cor, x, y, z, escala) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 256; const g = c.getContext('2d');
  const gr = g.createRadialGradient(128, 128, 4, 128, 128, 126);
  gr.addColorStop(0, 'rgba(255,255,255,0.9)'); gr.addColorStop(0.35, 'rgba(255,255,255,0.28)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const tex = new THREE.CanvasTexture(c);
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, color: new THREE.Color().setRGB(...cor), transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false }));
  sp.position.set(x, y, z); sp.scale.set(escala, escala, 1); scene.add(sp); return sp;
}
spriteNebulosa([0.16, 0.26, 0.85], -17, 8, -42, 34);
spriteNebulosa([0.5, 0.18, 0.8], 20, -9, -48, 38);
spriteNebulosa([0.12, 0.45, 0.7], 6, 13, -52, 28);

// órbita (elipse inclinada definida por e1, e2) — valores por cena em CFG[shot].universo.orbita
const E1 = new THREE.Vector3(1, 0, 0);
const orbitaLinha = new THREE.Line(
  new THREE.BufferGeometry().setFromPoints(Array.from({ length: 257 }, (_, i) => { const a = i / 256 * Math.PI * 2; return new THREE.Vector3(Math.cos(a), 0, Math.sin(a)); })),
  new THREE.LineBasicMaterial({ color: 0x5f86ff, transparent: true, opacity: 0.42 })
);
scene.add(orbitaLinha);

// rastro luminoso (HDR -> bloom)
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array((RASTRO_MAX + 1) * 3), 3));
const cauda = new THREE.Line(trailGeo, new THREE.LineBasicMaterial({ color: new THREE.Color().setRGB(0.25, 1.35, 2.6), transparent: true, opacity: 0.95 }));
scene.add(cauda);

// setas HDR (unidade: base em y=0, ponta em y=1)
function criarSeta(corRGB) {
  const grp = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(...corRGB) });
  const haste = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.042, 0.80, 14), mat); haste.position.y = 0.40;
  const ponta = new THREE.Mesh(new THREE.ConeGeometry(0.125, 0.20, 18), mat); ponta.position.y = 0.90;
  grp.add(haste, ponta);
  grp.userData.mat = mat;
  scene.add(grp);
  return grp;
}
const setaVel = criarSeta([0.18, 1.55, 2.9]);
const setaGrav = criarSeta([3.0, 1.05, 0.12]);

// ---------- objetos dos tipos "superficie" e "descida" (Passo 4) ----------
// chão lunar (esfera achatada com a textura da Lua), astronautas, bandeira, módulo e poeira.
// Ficam invisíveis nas cenas "orbita" (aplicarEstiloCena), sem afetar o caminho legado.
const chao = new THREE.Group();
{
  const malhaChao = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), materialAstro({ textura: 'lua', cor: null }));
  malhaChao.receiveShadow = true;
  chao.add(malhaChao);
}
scene.add(chao);

const MAT_BRANCO = new THREE.MeshToonMaterial({ color: 0xdbe4f2, gradientMap: gradMap });
const MAT_CINZA = new THREE.MeshToonMaterial({ color: 0x9aa3b5, gradientMap: gradMap });
const MAT_VISOR = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(2.0, 1.15, 0.22) });
function criarAstronauta() {
  const g = new THREE.Group();
  const add = (geo, mat, x, y, z, rz = 0) => {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.rotation.z = rz; g.add(m); return m;
  };
  add(new THREE.CylinderGeometry(0.055, 0.06, 0.36, 10), MAT_BRANCO, -0.10, 0.20, 0, 0.10);
  add(new THREE.CylinderGeometry(0.055, 0.06, 0.36, 10), MAT_BRANCO, 0.10, 0.20, 0, -0.10);
  add(new THREE.BoxGeometry(0.13, 0.07, 0.20), MAT_CINZA, -0.13, 0.035, 0.04);
  add(new THREE.BoxGeometry(0.13, 0.07, 0.20), MAT_CINZA, 0.13, 0.035, 0.04);
  add(new THREE.CylinderGeometry(0.155, 0.175, 0.38, 14), MAT_BRANCO, 0, 0.56, 0);
  add(new THREE.BoxGeometry(0.26, 0.36, 0.13), MAT_CINZA, 0, 0.58, -0.18);
  add(new THREE.SphereGeometry(0.215, 24, 18), MAT_BRANCO, 0, 0.92, 0);
  const visor = add(new THREE.SphereGeometry(0.175, 20, 14), MAT_VISOR, 0, 0.92, 0.125);
  visor.scale.set(1, 0.82, 0.62);
  const mkBraco = (lado) => {
    const ombro = new THREE.Group(); ombro.position.set(0.20 * lado, 0.70, 0);
    const braco = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.065, 0.40, 10), MAT_BRANCO);
    braco.position.y = -0.20; ombro.add(braco); ombro.rotation.z = 0.45 * lado; g.add(ombro); return ombro;
  };
  g.userData.bracoEsq = mkBraco(-1);
  g.userData.bracoDir = mkBraco(1);
  scene.add(g);
  return g;
}
const astronautas = [criarAstronauta(), criarAstronauta(), criarAstronauta()];
for (const g of astronautas) g.traverse((o) => { if (o.isMesh) o.castShadow = true; });

const bandeira = new THREE.Group();
{
  const haste = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 1.15, 8), MAT_CINZA);
  haste.position.y = 0.575; bandeira.add(haste);
  const c = document.createElement('canvas'); c.width = 256; c.height = 144;
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#10245e'; ctx.fillRect(0, 0, 256, 144);
  ctx.fillStyle = '#ffd23f'; ctx.beginPath(); ctx.arc(128, 72, 34, 0, 7); ctx.fill();
  ctx.fillStyle = '#38e1ff'; ctx.fillRect(0, 118, 256, 10);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const pano = new THREE.Mesh(new THREE.PlaneGeometry(0.78, 0.44), new THREE.MeshToonMaterial({ map: tex, gradientMap: gradMap, side: THREE.DoubleSide }));
  pano.position.set(0.41, 0.88, 0); bandeira.add(pano);
  bandeira.userData.pano = pano;
}
scene.add(bandeira);

const modulo = new THREE.Group();
let chamaModulo;
{
  const matOuro = materialAstro({ textura: 'cor', cor: '#c9932b' });
  const corpo = new THREE.Mesh(new THREE.BoxGeometry(0.88, 0.52, 0.88), matOuro); modulo.add(corpo);
  const topo = new THREE.Mesh(new THREE.CylinderGeometry(0.30, 0.34, 0.26, 14), MAT_CINZA); topo.position.y = 0.39; modulo.add(topo);
  const janela = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.16, 0.04), new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(0.25, 0.9, 1.6) }));
  janela.position.set(0, 0.08, 0.46); modulo.add(janela);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const grupoPerna = new THREE.Group();
    grupoPerna.position.set(0.40 * sx, -0.24, 0.40 * sz);
    grupoPerna.rotation.z = -0.38 * sx; grupoPerna.rotation.x = 0.38 * sz;
    const perna = new THREE.Mesh(new THREE.CylinderGeometry(0.038, 0.038, 0.78, 8), MAT_CINZA);
    perna.position.y = -0.39; grupoPerna.add(perna);
    const pe = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.14, 0.05, 10), MAT_CINZA);
    pe.position.y = -0.79; pe.rotation.z = 0.38 * sx; pe.rotation.x = -0.38 * sz; grupoPerna.add(pe);
    modulo.add(grupoPerna);
  }
  chamaModulo = new THREE.Mesh(new THREE.ConeGeometry(0.17, 0.62, 14),
    new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(2.8, 1.15, 0.18), transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false }));
  chamaModulo.position.y = -0.62; chamaModulo.rotation.x = Math.PI; modulo.add(chamaModulo);
}
modulo.traverse((o) => { if (o.isMesh && o !== chamaModulo) o.castShadow = true; });
// Passo 6: pedras da superfície em InstancedMesh (uma draw call para dezenas de rochas)
const pedras = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.16, 0), MAT_CINZA, 36);
{
  const r = rng(55); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (let i = 0; i < 36; i++) {
    const ang = r() * Math.PI * 2, rad = 2.4 + r() * 4.2;
    const x = Math.cos(ang) * rad, z = Math.sin(ang) * rad - 1;
    const surfY = -4.3 + 2.6 * Math.sqrt(Math.max(0, 1 - (x / 7) ** 2 - ((z + 1) / 7) ** 2));
    e.set(r() * 3, r() * 3, r() * 3); q.setFromEuler(e);
    const s = 0.5 + r() * 1.1;
    m4.compose(new THREE.Vector3(x, surfY + 0.04, z), q, new THREE.Vector3(s, s * (0.6 + r() * 0.5), s));
    pedras.setMatrixAt(i, m4);
  }
  pedras.castShadow = true; pedras.receiveShadow = true;
}
scene.add(pedras);
bandeira.traverse((o) => { if (o.isMesh) o.castShadow = true; });
scene.add(modulo);

const POEIRA_N = 160;
const poeiraGeo = new THREE.BufferGeometry();
poeiraGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(POEIRA_N * 3), 3));
const poeira = new THREE.Points(poeiraGeo, new THREE.PointsMaterial({ color: 0xcfd4e6, size: 0.07, transparent: true, opacity: 0, depthWrite: false }));
const poeiraDirs = [];
{
  const r = rng(7);
  for (let i = 0; i < POEIRA_N; i++) {
    const a = r() * Math.PI * 2, v = 0.5 + r() * 1.6;
    poeiraDirs.push([Math.cos(a) * v, 0.12 + r() * 0.5, Math.sin(a) * v]);
  }
}
scene.add(poeira);

// poeira estelar ambiente via módulo particulas.js (fluxos deriva/chuva/dados, função de t)
const fluxoAmb = criarFluxoParticulas({ n: 260, cor: 0xcfe2ff, tamanho: 0.045, seed: 1234 });
const particulasAmb = fluxoAmb.points;
scene.add(particulasAmb);
function atualizarParticulas(t, velocidade, partCfg = {}) {
  fluxoAmb.atualizar(t, { velocidade, direcao: partCfg.direcao || [1, 0, 0], fluxo: partCfg.fluxo || 'deriva' });
}
const Y = new THREE.Vector3(0, 1, 0);
function posicionarSeta(grp, origem, dir, comp, esp = 1) {
  grp.position.copy(origem);
  grp.quaternion.setFromUnitVectors(Y, dir);
  grp.scale.set(esp, comp, esp);
}

// ---------- pós-processamento: bloom antes do OutputPass; vinheta + granulado depois ----------
const renderTarget = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, renderTarget);
composer.setPixelRatio(1); composer.setSize(W, H);
composer.addPass(new RenderPass(scene, camera));
// bloom seletivo por threshold (0.9): só emissivos/HDR > limiar brilham; ACES no OutputPass
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.46, 0.55, 0.9);
composer.addPass(bloom);
// Passo 6 (opcionais, desligados por padrão): DOF (BokehPass) e desfoque de movimento (AfterimagePass)
const bokehPass = new BokehPass(scene, camera, { focus: 10.0, aperture: 0.0008, maxblur: 0.008 });
bokehPass.enabled = false;
composer.addPass(bokehPass);
composer.addPass(new OutputPass());
const afterimagePass = new AfterimagePass(0.82);
afterimagePass.enabled = false;
composer.addPass(afterimagePass);
const FinalShader = {
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uVinheta: { value: 0.46 }, uGrao: { value: 0.042 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform float uTime, uVinheta, uGrao; varying vec2 vUv;
    float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
    void main(){
      vec4 c = texture2D(tDiffuse, vUv);
      vec2 d = (vUv - 0.5) * vec2(1.15, 1.0);
      float vig = smoothstep(0.86, 0.28, length(d));
      c.rgb *= mix(1.0, vig, uVinheta);
      float g = hash(vUv * vec2(1920.0, 1080.0) + floor(uTime * 30.0) * 7.13) - 0.5;
      c.rgb += g * uGrao;
      gl_FragColor = vec4(clamp(c.rgb, 0.0, 1.0), 1.0);
    }`
};
const finalPass = new ShaderPass(FinalShader);
composer.addPass(finalPass);

// ---------- utilidades de órbita ----------
const tmpV = new THREE.Vector3();
function orbitPos(shot, theta, out = new THREE.Vector3()) {
  const o = CFG[shot].universo.orbita;
  out.copy(CFG[shot]._centro).addScaledVector(E1, o.R * Math.cos(theta)).addScaledVector(CFG[shot]._e2, o.R * Math.sin(theta));
  return out;
}
function orbitDir(shot, theta, out = new THREE.Vector3()) {
  const o = CFG[shot].universo.orbita;
  out.copy(E1).multiplyScalar(-Math.sin(theta)).addScaledVector(CFG[shot]._e2, Math.cos(theta)).normalize();
  return out;
}
function thetaDe(shot, t) {
  const o = CFG[shot].universo.orbita;
  return o.theta_inicio + o.theta_vel * t;
}

// ---------- overlay DOM ----------
const el = (id) => document.getElementById(id);
const overlay = {
  tarja: el('tarja'), titulo: el('titulo'), cards: el('cards'), legenda: el('legenda'), banner: el('banner'),
  anotacoes: el('anotacoes'), rodape: el('rodape'), barra: el('barraFill'),
};
const cardsByShot = {};
const anotsByShot = {};
for (const shot of SHOTS) {
  const c = CENAS[shot];
  cardsByShot[shot] = (c.numeros_animados || []).map((num, i) => {
    const div = document.createElement('div');
    const classe = num.classe != null ? num.classe : (i === 1 ? 'ciano' : '');
    div.className = 'card' + (classe ? ' ' + classe : '');
    div.innerHTML = `<div class="rotulo">${num.rotulo}</div><div class="valor"></div>`;
    if (num.cor) div.style.borderColor = num.cor;
    return { num, div, valor: div.querySelector('.valor') };
  });
  anotsByShot[shot] = (CFG[shot].anotacoes || []).map((a) => {
    const div = document.createElement('div');
    div.className = 'anotacao ' + (a.classe || '');
    div.textContent = a.texto || '';
    div.style.display = 'none';
    if (a.cor) div.style.color = a.cor;
    return { cfg: a, div };
  });
}

function prepararOverlayBase(shot) {
  overlay.cards.innerHTML = '';
  for (const item of cardsByShot[shot]) overlay.cards.appendChild(item.div);
  overlay.anotacoes.innerHTML = '';
  for (const item of anotsByShot[shot]) overlay.anotacoes.appendChild(item.div);
}

function corDe(valor) {
  return Array.isArray(valor) ? new THREE.Color().setRGB(...valor) : new THREE.Color(valor);
}

function aplicarEstiloCena(shot) {
  const cfg = CFG[shot];
  const u = cfg.universo;
  const comMaterial = (corpo) => ({ ...corpo, material: corpo.material || cfg.material || undefined,
                                    deslocamento: corpo.deslocamento || cfg.deslocamento || undefined });
  terra.userData.malha.material = materialAstro(comMaterial(u.corpo_central));
  lua.userData.malha.material = materialAstro(comMaterial(u.satelite));
  terra.userData.contorno.material.color.set(u.corpo_central.contorno_cor ?? 0x05060f);
  lua.userData.contorno.material.color.set(u.satelite.contorno_cor ?? 0x05060f);
  orbitaLinha.material.color.set(u.orbita.cor);
  orbitaLinha.material.opacity = u.orbita.opacidade;
  cauda.material.color.copy(corDe(u.rastro.cor));
  cauda.material.opacity = u.rastro.opacidade;
  trailGeo.setDrawRange(0, (Number(u.rastro.n) || 1) + 1);
  setaVel.userData.mat.color.copy(corDe(u.setas.velocidade.cor));
  setaGrav.userData.mat.color.copy(corDe(u.setas.gravidade.cor));
  setaVel.visible = u.setas.velocidade.visivel !== false;
  setaGrav.visible = u.setas.gravidade.visivel !== false;
  // visibilidade por tipo de cena (Passo 4): "orbita" mantem exatamente o comportamento anterior
  const tipo = cfg.tipo || 'orbita';
  const ehOrbita = tipo === 'orbita';
  orbitaLinha.visible = ehOrbita;
  cauda.visible = ehOrbita;
  if (!ehOrbita) { setaVel.visible = false; setaGrav.visible = false; }
  chao.visible = !ehOrbita;
  bandeira.visible = tipo === 'superficie';
  poeira.visible = tipo === 'descida';
  modulo.visible = !ehOrbita;
  chamaModulo.visible = tipo === 'descida';
  for (const a of astronautas) a.visible = tipo === 'superficie';
  terra.visible = tipo !== 'descida' || (cfg.descida && cfg.descida.ceu_visivel === true);
  lua.visible = ehOrbita;
  // halo Fresnel/atmosfera: Terra usa atmosfera (corpo com ar); Lua só o rim do Fresnel
  const fr = cfg.fresnel || {}, atm = cfg.atmosfera || {};
  const haloTerra = terra.userData.halo, haloLua = lua.userData.halo;
  if (haloTerra) {
    const u = haloTerra.material.uniforms;
    const on = atm.visivel !== false || fr.visivel !== false;
    u.uIntensidade.value = on ? (atm.visivel !== false ? (atm.intensidade ?? 1.5) : (fr.intensidade ?? 1.0)) : 0;
    u.uCor.value.copy(corDe(atm.visivel !== false ? (atm.cor || [0.25, 0.6, 1.9]) : (fr.cor || [0.35, 0.75, 1.6])));
    haloTerra.scale.setScalar(atm.visivel !== false ? (atm.escala ?? 1.22) : 1.08);
    haloTerra.visible = on;
  }
  if (haloLua) {
    const u = haloLua.material.uniforms;
    u.uIntensidade.value = fr.visivel !== false ? (fr.intensidade ?? 1.0) * 0.55 : 0;
    u.uCor.value.copy(corDe(fr.cor || [0.35, 0.75, 1.6]));
    haloLua.scale.setScalar(1.08);
    haloLua.visible = fr.visivel !== false;
  }
  particulasAmb.visible = !!(cfg.particulas && cfg.particulas.visivel);
  if (cfg.particulas) {
    if (cfg.particulas.cor) fluxoAmb.material.color.copy(corDe(cfg.particulas.cor));
    if (cfg.particulas.tamanho) fluxoAmb.material.size = cfg.particulas.tamanho;
  }
  pedras.visible = tipo === 'superficie';
  // preset de luz do tema + ambiente de reflexões (PBR/orgânico); cosmico restaura o comportamento original
  const presetNome = cfg.preset_luz || 'cosmico';
  aplicarPresetLuz(presetNome, { scene, ...LUZES });
  if (presetNome === 'cosmico') { scene.environment = null; }
  else { scene.environment = ambienteSala(); scene.environmentIntensity = 0.55; }
  // pós opcionais por cena (DOF / desfoque de movimento), desligados por padrão
  const posCfg = cfg.pos || {};
  bokehPass.enabled = !!(posCfg.dof && posCfg.dof.visivel);
  if (bokehPass.enabled) {
    bokehPass.uniforms['aperture'].value = posCfg.dof.abertura ?? 0.0008;
    bokehPass.uniforms['maxblur'].value = posCfg.dof.maxblur ?? 0.008;
  }
  afterimagePass.enabled = !!(posCfg.desfoque_movimento && posCfg.desfoque_movimento.visivel);
  if (afterimagePass.enabled) afterimagePass.uniforms['damp'].value = posCfg.desfoque_movimento.damp ?? 0.82;
}

function atualizarOverlay(shot, t, g) {
  const c = CENAS[shot];
  const cfg = CFG[shot];
  const dur = c.duracao_s;
  if (c.textos && c.textos.tarja && overlay.tarja.textContent !== c.textos.tarja) overlay.tarja.textContent = c.textos.tarja;
  else if (!c.textos || !c.textos.tarja) overlay.tarja.textContent = '';

  // título: entra deslizando (texto/HTML vem do roteiro do episódio)
  const kTit = easeOutCubic((t - 0.08) / 0.55);
  overlay.titulo.innerHTML = c.titulo_html || c.titulo || '';
  overlay.titulo.style.opacity = kTit.toFixed(3);
  overlay.titulo.style.transform = `translateY(${(1 - kTit) * -26}px)`;

  // cards numéricos animados
  for (const item of cardsByShot[shot]) {
    const n = item.num;
    const kIn = easeOutCubic((t - (n.t_inicio - 0.22)) / 0.30);
    let opCard = kIn;
    if (cfg.cards_desaparecer) {  // Passo 5: o card sai de cena (fade+scale) logo após t_fim — tela limpa
      const kOut = clamp((t - (n.t_fim + 0.25)) / 0.4, 0, 1);
      opCard *= 1 - easeOutCubic(kOut);
    }
    item.div.style.opacity = opCard.toFixed(3);
    item.div.style.transform = `translateX(${(1 - kIn) * 28}px) scale(${0.92 + 0.08 * kIn})`;
    const k = easeOutCubic((t - n.t_inicio) / (n.t_fim - n.t_inicio));
    const val = n.valor * k;
    const txt = fmtBR(val, n.casas) + n.sufixo;
    item.valor.textContent = txt;
    item.valor.style.fontSize = txt.length > 12 ? '31px' : '';  // valores longos (ex.: "-2,8 a -0,1 ‰") cabem no card
  }

  // legenda / banner final conforme overlay.modo
  const modo = cfg.overlay.modo;
  if (modo === 'legenda') {
    const [tIn, tOutCfg, fade] = cfg.overlay.legenda_janela;
    const tOut = tOutCfg == null ? dur - 0.45 : tOutCfg;
    const a = suave(t, tIn, tOut, fade);
    overlay.legenda.textContent = c.chamada || '';
    overlay.legenda.style.opacity = a.toFixed(3);
    overlay.legenda.style.transform = `translateX(-50%) translateY(${(1 - a) * 14}px)`;
    overlay.banner.style.opacity = '0';
  } else if (modo === 'banner') {
    overlay.legenda.style.opacity = '0';
    const t0 = cfg.overlay.banner_t_inicio;
    const kb = clamp((t - t0) / 0.45, 0, 1);
    const pop = easeOutBack(kb);
    overlay.banner.innerHTML = (c.textos && (c.textos.final_html || c.textos.final)) || '';
    overlay.banner.style.opacity = clamp(kb * 2.2, 0, 1).toFixed(3);
    overlay.banner.style.transform = `translateX(-50%) scale(${(0.62 + 0.38 * pop).toFixed(3)}) translateY(${(1 - kb) * 22}px)`;
  } else {
    overlay.legenda.style.opacity = '0';
    overlay.banner.style.opacity = '0';
  }

  overlay.rodape.textContent = (c.textos && c.textos.rodape) || '';
  overlay.barra.style.width = (clamp(g / roteiro.duracao_final_s, 0, 1) * 100).toFixed(2) + '%';
}

function projetarTela(v3) {
  const v = v3.clone().project(camera);
  return { x: (v.x * 0.5 + 0.5) * W, y: (-v.y * 0.5 + 0.5) * H, vis: v.z < 1 && v.z > -1 };
}

// ---------- atualização das cenas ----------
const tmpA = new THREE.Vector3(), tmpB = new THREE.Vector3(), tmpC = new THREE.Vector3();
const P = { lua: new THREE.Vector3(), dirVel: new THREE.Vector3(), dirGrav: new THREE.Vector3() };

const _camPos = new THREE.Vector3(), _camLook = new THREE.Vector3();
function aplicarCamera(cam, us, organica = true, movimento = null) {
  movimentarCamera(camera, cam, us, { organica, movimento }, _camPos, _camLook, THREE.Vector3);
}

function atualizarSuperficie(shot, t, cfg) {
  const s = cfg.superficie;
  chao.position.set(...s.chao_pos); chao.scale.set(...s.chao_escala);
  chao.rotation.y = t * 0.01;
  terra.position.set(...s.ceu.pos); terra.scale.setScalar(s.ceu.escala);
  terra.userData.malha.rotation.y = t * 0.05;
  const lista = s.astronautas || [];
  astronautas.forEach((g, i) => {
    const a = lista[i];
    g.visible = !!a;
    if (!a) return;
    const bob = Math.sin(t * 1.4 + i * 1.7) * 0.025;
    g.position.set(a.pos[0], a.pos[1] + bob, a.pos[2]);
    g.scale.setScalar(a.escala || 1);
    g.rotation.y = a.rot_y ?? 0;
    if (a.aceno) g.userData.bracoDir.rotation.z = -2.35 + Math.sin(t * 3.0 + i) * 0.35;
    else g.userData.bracoDir.rotation.z = 0.45;
  });
  bandeira.position.set(...s.bandeira.pos);
  bandeira.rotation.y = Math.sin(t * 1.8) * 0.10;
  modulo.visible = s.modulo && s.modulo.visivel !== false;
  if (modulo.visible && s.modulo) {
    modulo.position.set(...s.modulo.pos);
    modulo.scale.setScalar(s.modulo.escala || 1);
    modulo.rotation.y = s.modulo.rot_y ?? 0.4;
  }
  chamaModulo.visible = false;
  const a0 = lista[0] || { pos: [0, -1.6, 0], escala: 1 };
  P.lua.set(a0.pos[0], a0.pos[1] + 0.95 * (a0.escala || 1), a0.pos[2]);
  P.dirVel.set(1, 0.18, 0).normalize();
  P.dirGrav.set(0, -1, 0);
}

function atualizarDescida(shot, t, cfg, dur) {
  const d = cfg.descida;
  chao.position.set(...d.chao_pos); chao.scale.set(...d.chao_escala);
  chao.rotation.y = 0;
  terra.visible = d.ceu_visivel === true;
  if (terra.visible) { terra.position.set(...d.ceu.pos); terra.scale.setScalar(d.ceu.escala); }
  const tp = d.t_pouso != null ? d.t_pouso : dur * 0.55;
  const k = easeInOut(clamp(t / Math.max(tp, 0.001), 0, 1));
  const ini = d.modulo_ini, fim = d.modulo_fim;
  modulo.position.set(lerp(ini[0], fim[0], k), lerp(ini[1], fim[1], k), lerp(ini[2], fim[2], k));
  modulo.scale.setScalar(d.escala || 1);
  modulo.rotation.y = 0.4 + Math.sin(t * 0.9) * 0.05 * (1 - k);
  modulo.rotation.z = Math.sin(t * 1.3) * 0.04 * (1 - k);
  const noAr = t < tp;
  chamaModulo.visible = noAr;
  if (noAr) {
    const flick = 1 + 0.16 * Math.sin(t * 37.0) + 0.09 * Math.sin(t * 13.0);
    chamaModulo.scale.set(flick, flick * (1.15 - k * 0.35), flick);
  }
  // poeira: irradia a partir da base quando pousa
  const dt = Math.max(0, t - tp);
  const arr = poeiraGeo.attributes.position.array;
  for (let i = 0; i < POEIRA_N; i++) {
    const dir = poeiraDirs[i], raio = Math.min(dt * 1.4, 2.6);
    arr[i * 3] = modulo.position.x + dir[0] * raio;
    arr[i * 3 + 1] = modulo.position.y - 0.85 + dir[1] * Math.min(dt, 1.2) * 0.4;
    arr[i * 3 + 2] = modulo.position.z + dir[2] * raio + 0.8;
  }
  poeiraGeo.attributes.position.needsUpdate = true;
  poeira.material.opacity = dt > 0 ? clamp(0.85 - dt * 0.16, 0, 0.85) : 0;
  P.lua.copy(modulo.position); P.lua.y += 0.55;
  P.dirVel.set(fim[0] - ini[0], 0.18, fim[2] - ini[2]).normalize();
  P.dirGrav.set(0, -1, 0);
}

function atualizarAnotacoes(shot, t, compVel, compGrav) {
  for (const item of anotsByShot[shot]) {
    const a = item.cfg;
    const fadeIn = a.fade_in ?? 0.4, fadeOut = a.fade_out ?? 0.35;
    const aVal = clamp((t - a.t_in) / fadeIn, 0, 1) * (1 - clamp((t - a.t_out) / fadeOut, 0, 1));
    tmpC.copy(P.lua);
    if (a.direcao === 'gravidade') {
      tmpC.addScaledVector(P.dirGrav, a.extra ?? 0);
      if (a.extra_vel) tmpC.addScaledVector(P.dirVel, a.extra_vel);
      if (a.extra_grav) tmpC.addScaledVector(P.dirGrav, a.extra_grav);
    } else {
      tmpC.addScaledVector(P.dirVel, compVel + (a.extra ?? 0));
      if (a.extra_vel) tmpC.addScaledVector(P.dirVel, a.extra_vel);
      if (a.extra_grav) tmpC.addScaledVector(P.dirGrav, a.extra_grav);
    }
    const p = projetarTela(tmpC);
    item.div.style.display = aVal > 0.01 ? 'block' : 'none';
    item.div.style.opacity = aVal.toFixed(3);
    item.div.style.left = p.x.toFixed(1) + 'px';
    item.div.style.top = (p.y + (a.dy ?? -24)).toFixed(1) + 'px';
  }
}

function atualizarCena(shot, t) {
  atualizarDeslocamentos(t);
  const cfg = CFG[shot];
  const u = cfg.universo;
  const o = u.orbita;
  const cena = CENAS[shot];
  const dur = cena.duracao_s;
  const uu = clamp(t / dur, 0, 1);
  const us = easeInOut(uu);

  // tipos nao-orbitais (Passo 4): mesma camera/anotacoes/estrelas, objetos proprios
  const tipo = cfg.tipo || 'orbita';
  if (tipo === 'superficie' || tipo === 'descida') {
    if (tipo === 'superficie') atualizarSuperficie(shot, t, cfg);
    else atualizarDescida(shot, t, cfg, dur);
    aplicarCamera((tipo === 'superficie' ? cfg.superficie.camera : cfg.descida.camera) || u.camera, us, cfg.camera_organica !== false, cfg.movimento_camera || null);
    atualizarAnotacoes(shot, t, 1.2, 1.0);
    if (particulasAmb.visible) atualizarParticulas(t, cfg.particulas.velocidade ?? 0.35, cfg.particulas);
    estrelas.rotation.y = t * 0.012;
    estrelas.rotation.x = 0.1 + t * 0.004;
    return;
  }

  // corpo central
  terra.position.copy(cfg._centro);
  terra.scale.setScalar(u.corpo_central.escala);
  terra.userData.malha.rotation.y = u.corpo_central.rot_base + t * u.corpo_central.rot_vel;
  terra.userData.malha.rotation.z = u.corpo_central.inclinacao;
  // satélite
  lua.scale.setScalar(u.satelite.escala);
  lua.userData.malha.rotation.y = u.satelite.rot_base + t * u.satelite.rot_vel;

  // satélite na órbita
  const th = thetaDe(shot, t);
  orbitPos(shot, th, P.lua);
  lua.position.copy(P.lua);
  orbitDir(shot, th, P.dirVel);
  P.dirGrav.copy(cfg._centro).sub(P.lua).normalize();

  // linha da órbita e rastro
  orbitaLinha.position.copy(cfg._centro);
  orbitaLinha.scale.set(o.R, 1, 1);
  {
    const arr = trailGeo.attributes.position.array;
    const nTrail = Number(u.rastro.n) || 1, dtTrail = u.rastro.dt;
    for (let k = 0; k <= nTrail; k++) {
      const tt = Math.max(0, t - (nTrail - k) * dtTrail);
      orbitPos(shot, thetaDe(shot, tt), tmpC);
      arr[k * 3] = tmpC.x; arr[k * 3 + 1] = tmpC.y; arr[k * 3 + 2] = tmpC.z;
    }
    trailGeo.attributes.position.needsUpdate = true;
  }

  // setas
  const s = u.setas;
  const pulso = (1 - s.pulso_amp) + s.pulso_amp * Math.sin(t * s.pulso_freq);
  const compVel = s.velocidade.comp, compGrav = s.gravidade.comp * pulso;
  posicionarSeta(setaVel, P.lua, P.dirVel, compVel, s.velocidade.esp);
  posicionarSeta(setaGrav, P.lua, P.dirGrav, compGrav, s.gravidade.esp);

  // câmera: primeira_pessoa cola no satélite olhando o corpo central; senão, dolly pos_ini→pos_fim
  if (cfg.angulo === 'primeira_pessoa') {
    camera.position.copy(P.lua).addScaledVector(P.dirVel, -2.0);
    camera.position.y += 0.8; camera.position.z += 3.0;
    camera.lookAt(cfg._centro);
    camera.updateMatrixWorld();
  } else {
    aplicarCamera(u.camera, us, cfg.camera_organica !== false, cfg.movimento_camera || null);
  }

  // anotações (opcionais, definidas em motor.anotacoes)
  atualizarAnotacoes(shot, t, compVel, compGrav);
  if (particulasAmb.visible) atualizarParticulas(t, cfg.particulas.velocidade ?? 0.35, cfg.particulas);

  // estrelas com leve paralaxe
  estrelas.rotation.y = t * 0.012;
  estrelas.rotation.x = 0.1 + t * 0.004;
}

let shotAtual = null;
function preparaQuadro(shot, t, g) {
  if (shot !== shotAtual) { shotAtual = shot; prepararOverlayBase(shot); aplicarEstiloCena(shot); }
  atualizarCena(shot, t);
  if (bokehPass.enabled) bokehPass.uniforms['focus'].value = camera.position.distanceTo(P.lua);
  atualizarOverlay(shot, t, g);
  finalPass.uniforms.uTime.value = g;
  composer.render();
  return true;
}
function preparaQuadroSync(shot, t, g) {
  preparaQuadro(shot, t, g);
  renderer.getContext().finish();
  return true;
}

await document.fonts.ready;
preparaQuadro(SHOTS[0], 0, 0);
window.preparaQuadro = preparaQuadro;
window.__preparaQuadroSync = preparaQuadroSync;
window.__pronto = true;
