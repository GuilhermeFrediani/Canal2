// Canal 2 · diretor de câmera (Passo 6): spring determinístico + presets de movimento.
// Uso no roteiro: motor.angulo (enquadramento) e motor.movimento_camera:
//   null (dol ly suave) | "flythrough" | "orbital_focus" | "cut_zoom".
// Tudo é função pura de (t, us) — sem estado entre quadros, então --teste e o render completo concordam.
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const lerp = (a, b, k) => a + (b - a) * k;
const easeOutCubic = (k) => 1 - Math.pow(1 - clamp(k, 0, 1), 3);

export function usOrganico(us, on) {
  // micro-oscilação amortecida (spring) sobre o caminho já suavizado pelo chamador
  return on ? clamp(us + Math.sin(us * Math.PI * 2.0) * 0.018 * us * (1 - us) * 4, 0, 1) : us;
}

// presets de ângulo (mesclados ANTES do motor da cena; câmera explícita sempre vence)
export const PRESETS_ANGULO = {
  aberto: {
    universo: { camera: { pos_ini: [0.05, 0.55, 10.7], pos_fim: [0.45, 0.25, 9.8], look_ini: [-0.35, -0.15, 0], look_fim: [-0.2, -0.15, 0] } },
    superficie: { camera: { pos_ini: [-0.3, 0.5, 9.6], pos_fim: [0.6, 0.15, 8.7], look_ini: [-0.2, -0.8, 0], look_fim: [0.1, -0.85, 0] } },
  },
  close: {
    universo: { camera: { pos_ini: [0.4, 0.7, 5.4], pos_fim: [0.7, 0.5, 5.0], look_ini: [-0.4, -0.1, 0], look_fim: [-0.2, -0.15, 0] } },
    superficie: { camera: { pos_ini: [-1.6, 0.1, 4.6], pos_fim: [-1.2, -0.1, 4.2], look_ini: [-1.2, -1.0, 0], look_fim: [-1.0, -1.05, 0] } },
    descida: { camera: { pos_ini: [0.2, 0.4, 6.4], pos_fim: [0.5, 0.1, 5.8], look_ini: [0.8, -0.2, 0], look_fim: [0.4, -0.7, 0] } },
  },
  rasante: {
    universo: { camera: { pos_ini: [-2.5, -1.3, 7.6], pos_fim: [-1.9, -1.0, 7.0], look_ini: [0.2, 0.3, 0], look_fim: [0.3, 0.25, 0] } },
    superficie: { camera: { pos_ini: [0.2, -1.35, 6.8], pos_fim: [0.7, -1.2, 6.2], look_ini: [-0.4, -1.3, 0], look_fim: [-0.2, -1.35, 0] } },
    descida: { camera: { pos_ini: [-0.8, -1.2, 7.6], pos_fim: [-0.4, -1.0, 7.0], look_ini: [0.8, -0.4, 0], look_fim: [0.4, -0.8, 0] } },
  },
};

function lerp3(a, b, k, out) {
  out.set(lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k));
  return out;
}

// movimenta `camera` ao longo de cam{pos_ini,pos_fim,look_ini,look_fim} com o preset pedido.
// Sem preset (null): comportamento idêntico ao dolly suavizado anterior (inclusive no legado).
export function movimentarCamera(camera, cam, us, { organica = true, movimento = null } = {}, tmpPos, tmpLook, THREE_V3) {
  const u = usOrganico(us, organica);
  lerp3(cam.pos_ini, cam.pos_fim, u, tmpPos);
  lerp3(cam.look_ini, cam.look_fim, u, tmpLook);
  if (movimento === 'orbital_focus') {
    // push-in lento + giro suave ao redor do alvo
    tmpPos.sub(tmpLook).multiplyScalar(1 - 0.22 * us);
    const ang = us * 0.7, cs = Math.cos(ang), sn = Math.sin(ang);
    const x = tmpPos.x * cs - tmpPos.z * sn, z = tmpPos.x * sn + tmpPos.z * cs;
    tmpPos.x = x; tmpPos.z = z; tmpPos.add(tmpLook);
  } else if (movimento === 'flythrough') {
    // avança olhando um pouco à frente no caminho + balanço lateral discreto
    const ahead = new THREE_V3();
    lerp3(cam.pos_ini, cam.pos_fim, clamp(u + 0.12, 0, 1), ahead);
    tmpLook.lerp(ahead, 0.35);
    tmpPos.y += Math.sin(us * Math.PI * 3) * 0.12;
  } else if (movimento === 'cut_zoom') {
    // punch-in rápido nos primeiros 18% (zoom de lente), depois segue o dolly
    const escala = 1.3 - 0.3 * easeOutCubic(us / 0.18);
    tmpPos.sub(tmpLook).multiplyScalar(escala).add(tmpLook);
  }
  camera.position.copy(tmpPos);
  camera.lookAt(tmpLook);
  camera.updateMatrixWorld();
}
