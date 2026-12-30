// Canal 2 · presets de iluminação por tema (Passo 6). Uso no roteiro: motor.preset_luz.
// "cosmico" reproduz EXATAMENTE a luz original do piloto (regressão pixel-idêntica do ep001).
import * as THREE from 'three';
export const PRESETS_LUZ = {
  cosmico: {
    fundo: 0x050814, ambiente: [0x8fa8ff, 0.55],
    sol: [0xfff0d8, 3.1, [6.5, 4.5, 7.5]], contra: [0x4f6fff, 1.1, [-7, 2, -6]], pratica: [0x000000, 0, [0, 3, 4]],
  },
  microscopio: {  // fundo escuro, luz de corte dura, rim forte (o contra vira rim ciano)
    fundo: 0x040610, ambiente: [0x33507a, 0.5],
    sol: [0xeaf4ff, 2.4, [3, 1.5, 6]], contra: [0x36e2ff, 2.6, [-4, 2, -7]], pratica: [0xff5fa2, 14, [0, -2, 3]],
  },
  estudio_tech: {  // três pontos (chave/preenchimento/prática quente atrás), sombras suaves, contraste alto
    fundo: 0x0a0f1c, ambiente: [0xbfd0ff, 0.5],
    sol: [0xfff1dd, 2.7, [5, 6, 6]], contra: [0x9db8ff, 0.8, [-6, 2, 5]], pratica: [0xffd9a0, 20, [0, 4, -5]],
  },
  laboratorio: {  // difusa e clara, reflexos de PBR aparecem
    fundo: 0x111a2a, ambiente: [0xdfe9ff, 0.95],
    sol: [0xffffff, 1.9, [2, 7, 5]], contra: [0xbcd4ff, 0.6, [-5, 3, -4]], pratica: [0xffffff, 10, [0, 3, 4]],
  },
};

export function aplicarPresetLuz(nome, { scene, ambiente, sol, contra, pratica }) {
  const p = PRESETS_LUZ[nome] || PRESETS_LUZ.cosmico;
  scene.background = new THREE.Color(p.fundo);
  ambiente.color.set(p.ambiente[0]); ambiente.intensity = p.ambiente[1];
  const set = (luz, cfg) => { luz.color.set(cfg[0]); luz.intensity = cfg[1]; luz.position.set(...cfg[2]); };
  set(sol, p.sol); set(contra, p.contra); set(pratica, p.pratica);
  sol.target.position.set(0, 0, 0); contra.target.position.set(0, 0, 0);
  return p;
}
