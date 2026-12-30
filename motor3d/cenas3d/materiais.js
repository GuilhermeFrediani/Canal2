// Canal 2 · materiais universais (Passo 6): PBR, Fresnel/Rim, SSS aproximado e deslocamento procedural.
// Uso no roteiro (motor): "material": "toon" (padrao) | "pbr" | "organico_fresnel"; "deslocamento": {amplitude, frequencia, velocidade}
import * as THREE from 'three';

const DESLOCAVEIS = [];

// Casca Fresnel aditiva (rim light): brilha nas bordas, perpendicular à câmera some no centro.
export function criarMaterialFresnel(cor = [0.35, 0.75, 1.6], intensidade = 1.0) {
  return new THREE.ShaderMaterial({
    vertexShader: `
      varying vec3 vNormal; varying vec3 vView;
      void main(){
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        vNormal = normalize(normalMatrix * normal);
        vView = normalize(-mv.xyz);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: `
      uniform vec3 uCor; uniform float uIntensidade;
      varying vec3 vNormal; varying vec3 vView;
      void main(){
        float fres = pow(1.0 - abs(dot(normalize(vNormal), normalize(vView))), 3.0);
        gl_FragColor = vec4(uCor * fres * uIntensidade, fres * uIntensidade);
      }`,
    uniforms: { uCor: { value: new THREE.Color(...cor) }, uIntensidade: { value: intensidade } },
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.BackSide,
  });
}

// PBR completo (albedo/normal/roughness/metalness/AO quando houver mapas); pede scene.environment para brilhar.
export function materialPBR({ map = null, normalMap = null, roughnessMap = null, metalnessMap = null, aoMap = null,
                              roughness = 0.85, metalness = 0.05, envMapIntensity = 0.65 } = {}) {
  return new THREE.MeshStandardMaterial({
    map, normalMap, roughnessMap, metalnessMap, aoMap, roughness, metalness, envMapIntensity,
  });
}

// SSS aproximado: MeshPhysicalMaterial com transmission+thickness (atenuação avermelhada) + sheen quente.
// O Three.js WebGL não tem SSS verdadeiro; isto reproduz o brilho translúcido de pele/líquidos/células
// principalmente sob contraluz (presets microscopio/estudio funcionam bem).
export function materialOrganico({ cor = '#d98a7a', map = null, normalMap = null, roughness = 0.45,
                                   transmissao = 0.32, espessura = 0.9 } = {}) {
  return new THREE.MeshPhysicalMaterial({
    color: cor, map, normalMap, roughness,
    transmission: transmissao, thickness: espessura, ior: 1.35,
    attenuationColor: new THREE.Color(0xe0726b), attenuationDistance: 0.7,
    sheen: 0.4, sheenColor: new THREE.Color(0xff9a7a), sheenRoughness: 0.5,
    specularIntensity: 0.55, envMapIntensity: 0.7,
  });
}

// Deslocamento de vértice por ruído procedural (senos) — pulso biológico, membranas, ondas.
// Determinístico: depende só de position e de uTempo (tempo da cena), sem estado entre quadros.
export function aplicarDeslocamento(mat, { amplitude = 0.04, frequencia = 2.2, velocidade = 1.0 } = {}) {
  const uniforms = { uTempo: { value: 0 }, uAmp: { value: amplitude }, uFreq: { value: frequencia }, uVel: { value: velocidade } };
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uniforms);
    sh.vertexShader = 'uniform float uTempo; uniform float uAmp; uniform float uFreq; uniform float uVel;\n' +
      sh.vertexShader.replace('#include <begin_vertex>', `
        #include <begin_vertex>
        float _n = sin(position.x * uFreq + uTempo * uVel)
                 + sin(position.y * uFreq * 1.3 - uTempo * uVel * 0.8)
                 + sin(position.z * uFreq * 0.7 + uTempo * uVel * 1.2);
        transformed += normal * (_n * 0.3333 * uAmp);
      `);
  };
  DESLOCAVEIS.push(uniforms);
  return mat;
}

export function atualizarDeslocamentos(t) {
  for (const u of DESLOCAVEIS) u.uTempo.value = t;
}
