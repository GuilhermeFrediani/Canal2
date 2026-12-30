// Canal 2 · sistema de partículas paramétrico (Passo 6): fluxos direcionais determinísticos.
// Uso no roteiro: motor.particulas {visivel, velocidade, direcao:[x,y,z], cor:[r,g,b], tamanho, fluxo}
// fluxo: "deriva" (default, ao longo de direcao), "chuva" (caindo), "dados" (correndo p/ a câmera).
import * as THREE from 'three';

function rng(seed) {
  let s = seed >>> 0;
  return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 14, 2 | x); return ((x ^ x >>> 14) >>> 0) / 4294967296; };
}

const CX = 18, CY = 8, CZ = 7; // caixa do volume (wrap por eixo)

export function criarFluxoParticulas({ n = 260, cor = 0xcfe2ff, tamanho = 0.045, opacidade = 0.75, seed = 1234 } = {}) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  const mat = new THREE.PointsMaterial({
    color: cor, size: tamanho, transparent: true, opacity: opacidade,
    depthWrite: false, blending: THREE.AdditiveBlending,
  });
  const points = new THREE.Points(geo, mat);
  const base = [];
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    base.push([(r() - 0.5) * CX, (r() - 0.5) * CY, -6 + r() * CZ, 0.25 + r() * 0.75]);
  }
  const wrap = (v, L) => {
    let x = (v + L / 2) % L; if (x < 0) x += L;
    return x - L / 2;
  };
  function atualizar(t, { velocidade = 0.35, direcao = [1, 0, 0], fluxo = 'deriva' } = {}) {
    const dir = fluxo === 'chuva' ? [0.15, -1, 0] : fluxo === 'dados' ? [0, 0, 1] : direcao;
    const vel = fluxo === 'dados' ? velocidade * 3 : velocidade;
    const arr = geo.attributes.position.array;
    for (let i = 0; i < n; i++) {
      const b = base[i], d = t * vel * b[3];
      arr[i * 3] = wrap(b[0] + dir[0] * d, CX);
      arr[i * 3 + 1] = wrap(b[1] + dir[1] * d, CY);
      arr[i * 3 + 2] = wrap(b[2] + dir[2] * d, CZ) - CZ / 2 + 1.5;
      if (fluxo !== 'deriva' && fluxo !== 'chuva' && fluxo !== 'dados') arr[i * 3 + 2] = b[2];
    }
    geo.attributes.position.needsUpdate = true;
  }
  return { points, material: mat, geo, atualizar };
}
