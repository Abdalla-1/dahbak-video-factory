import * as THREE from 'three';
import '@fontsource/cairo/500.css';
import '@fontsource/cairo/600.css';
import '@fontsource/cairo/700.css';
import '@fontsource/cairo/800.css';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import './style.css';

const host = document.querySelector('#stage');
const loading = document.querySelector('#loading');
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x090a0e, 0.045);

const camera = new THREE.PerspectiveCamera(34, host.clientWidth / host.clientHeight, 0.1, 100);
camera.position.set(0, 2.15, 8.8);
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.7));
renderer.setSize(host.clientWidth, host.clientHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.25;
host.prepend(renderer.domElement);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
pmrem.dispose();

scene.add(new THREE.HemisphereLight(0xffe9bd, 0x171b27, 1.2));
const key = new THREE.DirectionalLight(0xffd77b, 5.0); key.position.set(-3, 5, 5); scene.add(key);
const rim = new THREE.PointLight(0xffa928, 38, 14); rim.position.set(4, 1.8, -2); scene.add(rim);
const strip = new THREE.PointLight(0xfff0c2, 22, 12); strip.position.set(-4, 0.8, 1); scene.add(strip);

const gold = new THREE.MeshPhysicalMaterial({ color: 0xd9a62e, metalness: 0.94, roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.13 });
const shape = new THREE.Shape();
shape.moveTo(-2.15, -0.88); shape.lineTo(1.82, -0.88); shape.lineTo(2.15, 0.72); shape.lineTo(-1.82, 0.72); shape.closePath();
const geometry = new THREE.ExtrudeGeometry(shape, { depth: 0.38, bevelEnabled: true, bevelSegments: 5, steps: 1, bevelSize: 0.12, bevelThickness: 0.12, curveSegments: 12 });
geometry.center();
const ingot = new THREE.Mesh(geometry, gold);
ingot.rotation.x = -0.16;
ingot.castShadow = true;
scene.add(ingot);

function makeStamp() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 512;
  const ctx = c.getContext('2d');
  ctx.clearRect(0,0,c.width,c.height);
  ctx.textAlign = 'center'; ctx.fillStyle = '#6b4915';
  ctx.font = 'bold 126px Arial'; ctx.fillText('24K',512,220);
  ctx.font = 'bold 46px Arial'; ctx.fillText('DAHBAK',512,300);
  ctx.strokeStyle = 'rgba(93,60,13,.8)'; ctx.lineWidth = 5; ctx.strokeRect(280,85,464,270);
  const texture = new THREE.CanvasTexture(c); texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}
const stamp = new THREE.Mesh(new THREE.PlaneGeometry(2.05,1.02), new THREE.MeshBasicMaterial({ map: makeStamp(), transparent:true, opacity:.72, depthWrite:false }));
stamp.position.set(0,0.39,0.31); stamp.rotation.x = -0.16; scene.add(stamp);

const floor = new THREE.Mesh(new THREE.PlaneGeometry(200,200), new THREE.MeshStandardMaterial({ color:0x111319, metalness:.62, roughness:.28 }));
floor.rotation.x = -Math.PI/2; floor.position.y = -1.55; scene.add(floor);

const dust = new THREE.Group();
const particleGeo = new THREE.BufferGeometry();
const positions = [];
for(let i=0;i<95;i++){ positions.push((Math.random()-.5)*11,Math.random()*5-1.2,(Math.random()-.5)*7-1.5); }
particleGeo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
const particles = new THREE.Points(particleGeo,new THREE.PointsMaterial({color:0xe7bd62,size:.025,transparent:true,opacity:.55}));
dust.add(particles); scene.add(dust);

const clock = new THREE.Clock();
function animate(){
  const t = clock.getElapsedTime();
  ingot.rotation.y = Math.sin(t*.42)*.32;
  ingot.rotation.z = Math.sin(t*.55)*.025;
  ingot.position.y = Math.sin(t*.9)*.10;
  stamp.rotation.y = ingot.rotation.y;
  stamp.position.y = .39 + ingot.position.y;
  rim.intensity = 32 + Math.sin(t*1.4)*8;
  dust.rotation.y = t*.018;
  camera.position.x = Math.sin(t*.22)*.16;
  camera.lookAt(0,-.05,0);
  renderer.render(scene,camera);
  requestAnimationFrame(animate);
}
animate();
loading?.remove();

const resize = new ResizeObserver(() => {
  const w=host.clientWidth,h=host.clientHeight;
  camera.aspect=w/h; camera.updateProjectionMatrix(); renderer.setSize(w,h);
});
resize.observe(host);
