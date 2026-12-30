// the glass overhead breaks, and the eight lamps light up, so those are Unreal's
(() => { const d = SON.d; d.gl.userData.ue = 'roofglass'; for (const j of d.J) j.l.visible = false; return 'glass marked, ' + d.J.length + ' lamps left out at ' + JSON.stringify(d.J.slice(0, 3).map(j => [j.x, j.y])) })()
