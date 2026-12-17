// Floating 3D models + 3D cursor for leonardocastaneda.com
// Usage: <script type="module" src="js/floaters.js" data-model="models/drone.glb" data-count="6"></script>
// data-model: .glb/.gltf or .fbx. If missing or it fails to load, a hand-patterned stand-in shape is used.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { FBXLoader } from 'three/examples/jsm/loaders/FBXLoader.js';

const me = document.currentScript || document.querySelector('script[src*="floaters"]');
const MODEL = me?.dataset.model || '';
const COUNT = parseInt(me?.dataset.count || '6', 10);
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const finePointer = matchMedia('(pointer: fine)').matches;

// ---------- renderer / scene ----------
const canvas = document.createElement('canvas');
canvas.className = 'three-layer';
canvas.setAttribute('aria-hidden', 'true');
Object.assign(canvas.style, { position: 'fixed', inset: '0', width: '100vw', height: '100vh', pointerEvents: 'none', zIndex: '1000' });
document.body.appendChild(canvas);

const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 100);
camera.position.set(0, 0, 20);
scene.add(new THREE.HemisphereLight(0xffffff, 0x334433, 2.2));
const key = new THREE.DirectionalLight(0xffffff, 2.5); key.position.set(4, 6, 8); scene.add(key);

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
}
addEventListener('resize', resize); resize();

// world-space size of the view at z=0
function viewSize() {
  const h = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.position.z;
  return { w: h * camera.aspect, h };
}

// ---------- stand-in model: organic blob with ink-stripe texture ----------
function stripeTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d'); g.fillStyle = '#f4f2e8'; g.fillRect(0, 0, 512, 512);
  g.fillStyle = '#0d0d0d';
  for (let i = 0; i < 14; i++) {
    g.beginPath();
    const y0 = i * 38;
    g.moveTo(0, y0);
    for (let x = 0; x <= 512; x += 16) g.lineTo(x, y0 + Math.sin(x * 0.03 + i) * 14 + Math.sin(x * 0.011 + i * 2) * 10);
    for (let x = 512; x >= 0; x -= 16) g.lineTo(x, y0 + 16 + Math.sin(x * 0.03 + i + 0.6) * 12 + Math.sin(x * 0.011 + i * 2) * 10);
    g.fill();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function standIn() {
  const geo = new THREE.IcosahedronGeometry(1, 5);
  const p = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const n = 1 + 0.22 * Math.sin(v.x * 3.1 + v.y * 1.7) * Math.cos(v.z * 2.3) + 0.12 * Math.sin(v.y * 6.0);
    v.multiplyScalar(n); v.y *= 0.72; p.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals();
  const body = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: stripeTexture(), roughness: 0.45, metalness: 0.1 }));
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.25, 0.06, 12, 64),
    new THREE.MeshStandardMaterial({ color: 0x54ff5b, emissive: 0x1a7a20, roughness: 0.3 }));
  ring.rotation.x = Math.PI / 2;
  const g = new THREE.Group(); g.add(body, ring); return g;
}

// normalize any loaded model to ~2 units across, centred
function normalize(obj) {
  const box = new THREE.Box3().setFromObject(obj), size = box.getSize(new THREE.Vector3()), ctr = box.getCenter(new THREE.Vector3());
  const s = 2 / Math.max(size.x, size.y, size.z || 1);
  const wrap = new THREE.Group(); obj.position.sub(ctr); wrap.add(obj); wrap.scale.setScalar(s); return wrap;
}

async function loadModel() {
  if (!MODEL) return standIn();
  try {
    if (/\.js$/i.test(MODEL)) {             // model packed as base64 in a JS module (for hosts that can't serve .fbx/.glb)
      const b64 = (await import(new URL(MODEL, location.href).href)).default;
      const buf = Uint8Array.from(atob(b64), ch => ch.charCodeAt(0)).buffer;
      const magic = new TextDecoder().decode(new Uint8Array(buf, 0, 4));
      if (magic === 'glTF') return normalize((await new GLTFLoader().parseAsync(buf, '')).scene);
      return normalize(new FBXLoader().parse(buf, ''));
    }
    if (/\.fbx$/i.test(MODEL)) return normalize(await new FBXLoader().loadAsync(MODEL));
    const gltf = await new GLTFLoader().loadAsync(MODEL); return normalize(gltf.scene);
  } catch (e) { console.warn('floaters: model failed to load, using stand-in', e); return standIn(); }
}

// ---------- behaviour ----------
const mouse = { x: 0, y: 0, active: false, overLink: false };
const cursorPos = new THREE.Vector3(), lastPos = new THREE.Vector3();

addEventListener('pointermove', e => {
  if (e.pointerType !== 'mouse') return;
  // point on the z=2 plane under the pointer, so the drone sits exactly under the mouse
  const ndc = new THREE.Vector3((e.clientX / innerWidth) * 2 - 1, -(e.clientY / innerHeight) * 2 + 1, 0.5).unproject(camera);
  const dir = ndc.sub(camera.position).normalize(), k = (2 - camera.position.z) / dir.z;
  mouse.x = camera.position.x + dir.x * k; mouse.y = camera.position.y + dir.y * k; mouse.active = true;
  mouse.overLink = !!(e.target.closest && e.target.closest('a,button'));
});
document.addEventListener('pointerleave', () => { mouse.active = false; });

loadModel().then(base => {
  const useCursor = finePointer && !reduced;
  let cursor = null;
  if (useCursor) {
    cursor = base.clone(true); cursor.scale.multiplyScalar(0.42); scene.add(cursor);
    document.documentElement.classList.add('three-cursor');
    const st = document.createElement('style');
    st.textContent = 'html.three-cursor, html.three-cursor *{cursor:none!important}';
    document.head.appendChild(st);
  }
  const floaters = [];
  if (!reduced) {
    const { w, h } = viewSize();
    for (let i = 0; i < COUNT; i++) {
      const m = base.clone(true);
      const s = 0.5 + Math.random() * 0.9; m.scale.multiplyScalar(s);
      m.position.set((Math.random() - 0.5) * w, (Math.random() - 0.5) * h, -2 - Math.random() * 8);
      m.userData = { v: new THREE.Vector3((Math.random() - 0.5) * 0.6, (Math.random() - 0.5) * 0.4, 0),
                     spin: new THREE.Vector3(Math.random() * 0.3, Math.random() * 0.5, Math.random() * 0.2), phase: Math.random() * 6 };
      scene.add(m); floaters.push(m);
    }
  }

  const timer = new THREE.Timer();
  renderer.setAnimationLoop(() => {
    timer.update(); const dt = Math.min(timer.getDelta(), 0.05), t = timer.getElapsed();
    const { w, h } = viewSize();
    if (cursor) {
      cursor.visible = mouse.active;
      lastPos.copy(cursorPos);
      cursorPos.x += (mouse.x - cursorPos.x) * Math.min(1, dt * 14);
      cursorPos.y += (mouse.y - cursorPos.y) * Math.min(1, dt * 14);
      cursor.position.set(cursorPos.x, cursorPos.y + Math.sin(t * 3) * 0.04, 2);
      const vx = (cursorPos.x - lastPos.x) / (dt || 1);
      cursor.rotation.z += ((-vx * 0.05) - cursor.rotation.z) * 0.15;   // bank into motion
      cursor.rotation.y += dt * (mouse.overLink ? 4 : 0.8);              // spins faster over links
      const target = mouse.overLink ? 1.35 : 1; const k = cursor.userData.k ?? 1;
      cursor.userData.k = k + (target - k) * 0.15;
      cursor.scale.setScalar(0.42 * cursor.userData.k * (base.scale.x || 1));
    }
    for (const m of floaters) {
      const u = m.userData;
      m.position.addScaledVector(u.v, dt);
      m.position.y += Math.sin(t * 0.7 + u.phase) * 0.004;
      m.rotation.x += u.spin.x * dt; m.rotation.y += u.spin.y * dt; m.rotation.z += u.spin.z * dt;
      if (cursor && mouse.active) {                   // drift away from the cursor
        const dx = m.position.x - cursorPos.x, dy = m.position.y - cursorPos.y, d2 = dx * dx + dy * dy;
        if (d2 < 9) { m.position.x += dx / (d2 + 0.5) * dt * 2; m.position.y += dy / (d2 + 0.5) * dt * 2; }
      }
      const mx = w / 2 + 3, my = h / 2 + 3;            // wrap around the edges
      if (m.position.x > mx) m.position.x = -mx; if (m.position.x < -mx) m.position.x = mx;
      if (m.position.y > my) m.position.y = -my; if (m.position.y < -my) m.position.y = my;
    }
    renderer.render(scene, camera);
  });
});
