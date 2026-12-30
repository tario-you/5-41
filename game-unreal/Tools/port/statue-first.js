// you are the statue, so he is left out; the glass roof below is marked, because you go through it
(() => { const d = SON.d; d.arm.visible = false; let n = 0; d.scene.traverse(o => { if (o.isMesh && o.geometry?.type === 'PlaneGeometry' && Math.abs(o.geometry.parameters.width - 4.4) < 1e-6) { o.userData.ue = 'roofglass'; n++ } }); return n + ' roof marked' })()
