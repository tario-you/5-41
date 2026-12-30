// before the night road is frozen: show it, take the trees and the stakes out and write down where they stand, and leave out what Unreal does itself (the beams, the car's own lamps)
(async () => {
  const d = SON.d, firs = [], stakes = [], r = v => +v.toFixed(3); let road, out = 0; d.scene.children.forEach(o => { if (o.isGroup && Math.abs(o.position.x + 600) < 1) road = o }); if (!road) return 'no road'; road.visible = true; d.scene.updateMatrixWorld(true);
  d.scene.traverse(o => {
    if (o.isInstancedMesh && o.geometry.attributes.cell) { const m = o.instanceMatrix.array, c = o.geometry.attributes.cell; for (let i = 0; i < o.count; i++) firs.push([m[i * 16 + 12] + road.position.x, m[i * 16 + 13], m[i * 16 + 14], m[i * 16], c.getX(i), c.getY(i) < 0 ? 1 : 0].map(r)); o.visible = false; out++ }
    else if (o.isInstancedMesh && o.parent === road) { const m = o.instanceMatrix.array; if (!stakes.length) for (let i = 0; i < o.count; i++) stakes.push([m[i * 16 + 12] + road.position.x, m[i * 16 + 13], m[i * 16 + 14], m[i * 16 + 4], m[i * 16 + 5], m[i * 16 + 6]].map(r)); o.visible = false; out++ }
    else if (o.isMesh && [].concat(o.material)[0].blending === 2) { o.visible = false; out++ }
    else if (o.isLight) for (let p = o.parent; p; p = p.parent) if (p.userData.ue === 'car') { o.visible = false; out++; break }
  });
  await fetch('http://127.0.0.1:4190/firs.json', { method: 'POST', body: JSON.stringify({ firs, stakes }) }); return `${firs.length} firs, ${stakes.length} stakes, ${out} left out`
})()
