/* The boardroom table in 3D (2026-12-26): six stakeholders around a walnut table who lean in as they come to support a
   decision and lean back as they turn against it. Used by Components/BoardTable (landing example, Home, #boardroom).
     var b = CSBoard.mount(el, seats, onPick)   seats: [{id, name, title, lean}] (lean -3..3); onPick(id) on a click
     b.set(seats)  b.select(id)  b.dispose()
   The element gets a still first (a plan of the table seen from above, drawn from the same numbers), which stays for good
   without WebGL. The scene never moves with scrolling. Every seat is also a real button beside the scene. */
(function () {
  if (window.CSBoard) return;
  var A = 1.86, B = 1.16, TOP = 0.75;                      // the table: half length, half depth, height
  var ANGLES = [166, 137, 106, 74, 43, 14];                // where the six seats are, degrees (0 = right, 90 = far side)
  var SUITS = ['#2E3440', '#5A4A3F', '#3A2226', '#454A45', '#26303A', '#6B5A4C'];
  var SHIRT = ['#EFE9DE', '#E9DFD0', '#F3EEE6', '#DCE1E4', '#EFE3D8', '#F0EBE2'];
  /* how each invented person looks: [skin, hair colour, hair (0 short, 1 to the jaw), tie or null] */
  var LOOKS = {
    'Ingrid Solheim': ['#E3CDB6', '#CFC6B8', 1, null], 'Marcus Bell': ['#8F6A4F', '#3B332E', 0, '#7A2431'], 'Teodor Halden': ['#D9C2AA', '#8A6A48', 0, null],
    'Priya Raman': ['#A67F60', '#241C1A', 1, null], 'Helen Osei': ['#7C5A43', '#5D544D', 0, null], 'Victor Lang': ['#D9C2AA', '#A79F96', 0, '#4B5A66'],
    'Amara Nwosu': ['#7C5A43', '#241C1A', 0, null], 'Jonas Weber': ['#E3CDB6', '#6A4B36', 0, null], 'Dr Lena Fischer': ['#E3CDB6', '#B49468', 1, null],
    'Rafael Ortiz': ['#CFAE90', '#2E2521', 0, '#7A2431'], 'Mei Tan': ['#DDBf9F', '#1F1918', 1, null], 'George Whitlock': ['#D9C2AA', '#C9C2B8', 0, '#B08D57'],
    'Daniela Cruz': ['#CFAE90', '#3A2A22', 1, null], 'Oliver Kent': ['#E3CDB6', '#7D6A56', 0, '#4B5A66'], 'Sven Aalto': ['#E3CDB6', '#C2A878', 0, null],
    'Nadia Haddad': ['#C79F7E', '#2A211E', 1, null], 'Patrick Doyle': ['#E3CDB6', '#8C4F2E', 0, null], 'Ruth Abrams': ['#D9C2AA', '#BDB5AB', 1, null],
    'Andrew Cole': ['#D9C2AA', '#54483F', 0, '#7A2431'], 'Yuki Mori': ['#DDBF9F', '#1F1918', 0, null], 'Simone Adler': ['#D9C2AA', '#7A4A30', 1, null],
    'Carlos Mendes': ['#B98F6C', '#2A211E', 0, '#4B5A66'], 'Farah Aziz': ['#B98F6C', '#2A1F1B', 1, null], 'Judith Okoro': ['#6E4F3B', '#8C8781', 0, null]
  };
  var PLAIN = ['#CFAE90', '#54483F', 0, null];

  function lerp(a, b, k) { return a + (b - a) * k; }
  function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function tone(lean) { return lean >= 1 ? '#D9B77C' : lean < 0 ? '#C4606C' : '#A99B8C'; }

  function still(seats) {
    var out = '<svg viewBox="0 0 800 460" preserveAspectRatio="xMidYMid meet" width="100%" height="100%" aria-hidden="true">' +
      '<ellipse cx="400" cy="262" rx="258" ry="112" fill="#4A2E22" stroke="#B08D57" stroke-width="2"/>' +
      '<ellipse cx="400" cy="262" rx="214" ry="84" fill="none" stroke="#B08D57" stroke-opacity=".5"/>';
    seats.forEach(function (s, i) {
      var a = ANGLES[i % 6] * Math.PI / 180, k = 1.34 - 0.05 * (s.lean || 0);
      var x = 400 + Math.cos(a) * 258 * k, y = 262 - Math.sin(a) * 126 * k;
      out += '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="19" fill="' + tone(s.lean || 0) + '"/>' +
        '<text x="' + x.toFixed(1) + '" y="' + (y - 30).toFixed(1) + '" text-anchor="middle" font-family="Jost, sans-serif" font-size="17" fill="#EFE6D8">' + esc((s.name || '').split(' ')[0]) + '</text>';
    });
    return out + '</svg>';
  }

  function build(ctx, st) {
    var T = ctx.THREE, scene = ctx.scene, R = ctx.renderer, cam = ctx.camera, V = T.Vector3;
    R.outputColorSpace = T.SRGBColorSpace; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.12;
    R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;

    /* the light of a panelled room: three warm windows and a cool one, only for reflections */
    var room = new T.Scene(), rb = new T.Mesh(new T.BoxGeometry(12, 7, 12), new T.MeshBasicMaterial({ color: '#2A1E1A', side: T.BackSide }));
    room.add(rb);
    [[0, 3.4, 0, 5, 2.4, '#FFE9C8', 5, 1], [-5.8, 1, -1, 5, 3, '#FFDDB0', 3, 0], [5.8, 1, 2, 5, 3, '#C9D8E6', 2.2, 2], [0, 1, 5.8, 6, 2, '#FFE6C6', 1.6, 3]].forEach(function (w) {
      var m = new T.Mesh(new T.PlaneGeometry(w[3], w[4]), new T.MeshBasicMaterial({ color: new T.Color(w[5]).multiplyScalar(w[6]), side: T.DoubleSide }));
      m.position.set(w[0], w[1], w[2]);
      if (w[7] === 1) m.rotation.x = Math.PI / 2; else if (w[7] !== 3) m.rotation.y = Math.PI / 2;
      room.add(m);
    });
    var pm = new T.PMREMGenerator(R), env = pm.fromScene(room, 0.03); scene.environment = env.texture; pm.dispose();
    room.traverse(function (o) { if (o.geometry) { o.geometry.dispose(); o.material.dispose(); } });

    var key = new T.SpotLight('#FFE7C4', 95, 16, 0.62, 0.55, 2); key.position.set(-2.6, 5.6, 2.6); key.target.position.set(0, 0.6, -0.5);
    key.castShadow = true; key.shadow.mapSize.set(ctx.small ? 1024 : 2048, ctx.small ? 1024 : 2048); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 5;
    scene.add(key, key.target);
    var rim = new T.DirectionalLight('#BFD0E0', 1.1); rim.position.set(3.5, 3, -4.5); scene.add(rim);

    function mat(c, rough, extra) { return new T.MeshStandardMaterial(Object.assign({ color: c, roughness: rough, metalness: 0, envMapIntensity: 0.75 }, extra || {})); }
    var brass = mat('#B98F4F', 0.28, { metalness: 1, envMapIntensity: 1.5 }), leather = mat('#33211C', 0.5), steel = mat('#8C7A62', 0.35, { metalness: 0.9 });
    function add(p, g, m, x, y, z, cast) { var o = new T.Mesh(g, m); o.position.set(x || 0, y || 0, z || 0); o.castShadow = cast !== false; o.receiveShadow = true; p.add(o); return o; }
    function canvasTex(w, h, paint) { var c = document.createElement('canvas'); c.width = w; c.height = h; paint(c.getContext('2d'), w, h); var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; }
    function merge(list) {        // several geometries -> one draw call (position + normal only)
      var pos = [], nor = [];
      list.forEach(function (g) { var n = g.index ? g.toNonIndexed() : g; pos.push.apply(pos, n.attributes.position.array); nor.push.apply(nor, n.attributes.normal.array); if (n !== g) n.dispose(); g.dispose(); });
      var out = new T.BufferGeometry(); out.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); out.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); return out;
    }
    function rounded(w, h, r) { var s = new T.Shape(), x = -w / 2, y = 0; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s; }
    function slab(w, h, r, d) { return new T.ExtrudeGeometry(rounded(w, h, r), { depth: d, bevelEnabled: true, bevelSize: 0.012, bevelThickness: 0.012, bevelSegments: 3, curveSegments: 10 }); }
    function oval(a, b) { var s = new T.Shape(); s.absellipse(0, 0, a, b, 0, Math.PI * 2, false, 0); return s; }

    /* rug: a clean dark oval with one brass thread */
    var rug = add(scene, new T.CircleGeometry(1, 96), mat('#3A2823', 0.95, { envMapIntensity: 0.35 }), 0, 0, -0.1, false); rug.rotation.x = -Math.PI / 2; rug.scale.set(3.05, 2.05, 1);
    var thread = add(scene, new T.RingGeometry(0.955, 0.962, 128), mat('#8E6E40', 0.7), 0, 0.004, -0.1, false); thread.rotation.x = -Math.PI / 2; thread.scale.set(3.05, 2.05, 1);

    /* table: bevelled walnut with a brass inlay */
    var wood = canvasTex(1024, 512, function (g, w, h) {
      g.fillStyle = '#46291B'; g.fillRect(0, 0, w, h);
      for (var i = 0; i < 760; i++) {
        var y = (i / 760) * h, k = Math.sin(i * 12.9898) * 43758.5453; k -= Math.floor(k);
        g.strokeStyle = k > 0.5 ? 'rgba(28,13,8,' + (0.08 + k * 0.2) + ')' : 'rgba(142,92,58,' + (0.05 + k * 0.2) + ')'; g.lineWidth = 0.4 + k * 1.1; g.beginPath();
        for (var x = 0; x <= w; x += 32) { var yy = y + Math.sin(x * 0.006 + k * 5) * 5 + Math.sin(x * 0.0021 + i * 0.02) * 15; if (x) g.lineTo(x, yy); else g.moveTo(x, yy); } g.stroke();
      }
    });
    wood.wrapS = wood.wrapT = T.RepeatWrapping; wood.repeat.set(0.25, 0.4); wood.offset.set(0.5, 0.5);
    var walnut = new T.MeshPhysicalMaterial({ map: wood, roughness: 0.42, clearcoat: 0.55, clearcoatRoughness: 0.18, envMapIntensity: 0.9 });
    var top = add(scene, new T.ExtrudeGeometry(oval(A, B), { depth: 0.05, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.022, bevelSegments: 5, curveSegments: 90 }), walnut, 0, TOP - 0.072, 0);
    top.rotation.x = -Math.PI / 2;
    var inlay = add(scene, new T.RingGeometry(0.985, 1, 160), brass, 0, TOP + 0.0015, 0, false); inlay.rotation.x = -Math.PI / 2; inlay.scale.set(A * 0.83, B * 0.74, 1);
    [-0.8, 0.8].forEach(function (x) {
      var col = add(scene, new T.CylinderGeometry(0.2, 0.3, 0.62, 40), walnut, x, 0.36, 0); col.scale.z = 0.8;
      var ft = add(scene, new T.CylinderGeometry(0.46, 0.5, 0.05, 48), brass, x, 0.026, 0); ft.scale.z = 0.8;
    });

    /* your own place: the paper, a pen and a glass, nearest to the camera */
    var sheet = canvasTex(256, 340, function (g, w, h) { g.fillStyle = '#F6F0E6'; g.fillRect(0, 0, w, h); g.fillStyle = '#7A2431'; g.fillRect(28, 34, 96, 9); g.fillStyle = '#A89A8A'; for (var i = 0; i < 12; i++) g.fillRect(28, 74 + i * 20, i % 4 === 3 ? 110 : 198, 4); });
    var paper = new T.MeshStandardMaterial({ map: sheet, roughness: 0.85 });
    var mine = add(scene, new T.BoxGeometry(0.3, 0.006, 0.4), paper, 0, TOP + 0.004, 0.86); mine.rotation.y = 0.05;
    var pen = add(scene, new T.CapsuleGeometry(0.008, 0.17, 4, 12), brass, 0.24, TOP + 0.01, 0.86); pen.rotation.set(Math.PI / 2, 0, 0.35);
    var glassM = new T.MeshPhysicalMaterial({ color: '#DCE6EA', roughness: 0.05, transparent: true, opacity: 0.32, envMapIntensity: 1.6 });
    var glassG = new T.CylinderGeometry(0.036, 0.03, 0.11, 24);

    /* the six people */
    var LX = 0.62, chairG = (function () {
      var back = slab(0.5, 0.78, 0.1, 0.05); back.translate(0, 0.42, -0.03); back.rotateX(-0.12); back.translate(0, 0, -0.24);
      var seat = slab(0.5, 0.48, 0.08, 0.05); seat.rotateX(-Math.PI / 2); seat.translate(0, 0.41, 0.24);
      var al = slab(0.05, 0.36, 0.02, 0.03); al.rotateX(-Math.PI / 2); al.translate(-0.28, 0.62, 0.14);
      var ar = slab(0.05, 0.36, 0.02, 0.03); ar.rotateX(-Math.PI / 2); ar.translate(0.28, 0.62, 0.14);
      return merge([back, seat, al, ar]);
    })();
    var footG = (function () { var l = [new T.CylinderGeometry(0.03, 0.03, 0.36, 16)]; l[0].translate(0, 0.22, 0);
      for (var i = 0; i < 5; i++) { var b = new T.BoxGeometry(0.035, 0.03, 0.3); b.translate(0, 0.035, 0.15); b.rotateY(i * Math.PI * 2 / 5); l.push(b); }
      [-0.28, 0.28].forEach(function (x) { var p = new T.BoxGeometry(0.03, 0.2, 0.03); p.translate(x, 0.53, 0.0); l.push(p); }); return merge(l); })();
    var profile = [[0.001, -0.02], [0.135, -0.02], [0.142, 0.06], [0.138, 0.14], [0.152, 0.26], [0.168, 0.36], [0.166, 0.42], [0.142, 0.47], [0.098, 0.505], [0.055, 0.525], [0.048, 0.56]].map(function (p) { return new T.Vector2(p[0], p[1]); });
    var torsoG = new T.LatheGeometry(new T.SplineCurve(profile).getPoints(44), 40, Math.PI); torsoG.scale(1.22, 1, 0.78);
    function suit(c, shirt, tie) {
      return canvasTex(1024, 512, function (g, w, h) {   // u 0.5 = the chest, v up = canvas y down
        g.fillStyle = c; g.fillRect(0, 0, w, h);
        var x = w / 2, y0 = h * 0.02, y1 = h * 0.62;
        g.fillStyle = shirt; g.beginPath(); g.moveTo(x - 120, y0); g.lineTo(x + 120, y0); g.lineTo(x + 8, y1); g.lineTo(x - 8, y1); g.fill(); g.fillRect(0, 0, w, h * 0.055);
        if (tie) { g.fillStyle = tie; g.beginPath(); g.moveTo(x - 26, h * 0.1); g.lineTo(x + 26, h * 0.1); g.lineTo(x + 15, h * 0.17); g.lineTo(x + 24, y1 - 30); g.lineTo(x, y1); g.lineTo(x - 24, y1 - 30); g.lineTo(x - 15, h * 0.17); g.fill(); }
        [-1, 1].forEach(function (s) {     // lapels, a shade lighter with a dark edge
          g.fillStyle = 'rgba(255,255,255,.07)'; g.strokeStyle = 'rgba(0,0,0,.45)'; g.lineWidth = 3; g.beginPath();
          g.moveTo(x + s * 120, y0 + 12); g.lineTo(x + s * 178, h * 0.26); g.lineTo(x + s * 122, h * 0.29); g.lineTo(x + s * 136, h * 0.34); g.lineTo(x + s * 6, y1 + 6); g.closePath(); g.fill(); g.stroke();
        });
        g.strokeStyle = 'rgba(0,0,0,.4)'; g.beginPath(); g.moveTo(x, y1); g.lineTo(x + 5, h); g.stroke();
        g.fillStyle = 'rgba(0,0,0,.6)'; g.beginPath(); g.arc(x + 1, y1 + 40, 7, 0, 7); g.fill();
      });
    }
    function card(s) {
      return canvasTex(512, 200, function (g, w, h) {
        g.fillStyle = '#F6F0E6'; g.fillRect(0, 0, w, h); g.fillStyle = '#B08D57'; g.fillRect(0, h - 10, w, 10); g.textAlign = 'center'; g.fillStyle = '#261B1B';
        var last = String(s.name || ''), f = 74; do { g.font = '500 ' + f + 'px Fraunces, Georgia, serif'; f -= 4; } while (g.measureText(last).width > w - 40 && f > 24); g.fillText(last, w / 2, 92);
        g.fillStyle = '#4C3F37'; f = 50; do { g.font = '500 ' + f + 'px Jost, sans-serif'; f -= 2; } while (g.measureText(s.title || '').width > w - 36 && f > 18); g.fillText(s.title || '', w / 2, 152);
      });
    }
    var limbU = new T.CapsuleGeometry(0.048, 0.2, 6, 16), limbF = new T.CapsuleGeometry(0.038, 0.2, 6, 16), handG = new T.SphereGeometry(0.042, 18, 14); handG.scale(0.85, 0.55, 1.25);
    var headG = new T.SphereGeometry(0.1, 36, 28), hp = headG.attributes.position;
    for (var hi = 0; hi < hp.count; hi++) {   // a skull rather than a ball: narrower jaw, fuller back
      var hx = hp.getX(hi), hy = hp.getY(hi), hz = hp.getZ(hi), low = Math.max(0, -hy / 0.1);
      hp.setXYZ(hi, hx * (0.86 - 0.26 * low), hy * 1.2, hz * (1 - 0.12 * low) + (hy < 0 ? 0.012 * low : 0));
    }
    headG.computeVertexNormals();
    var noseG = new T.SphereGeometry(0.014, 14, 12); noseG.scale(0.8, 1.9, 1); noseG.rotateX(-0.32); noseG.translate(0, -0.012, 0.094);
    var earL = new T.SphereGeometry(0.02, 12, 10), earR; earL.scale(0.45, 1.25, 0.8); earR = earL.clone(); earL.translate(-0.086, -0.008, -0.004); earR.translate(0.086, -0.008, -0.004); noseG = merge([noseG, earL, earR]);
    var legsG = (function () { var l = []; [-0.095, 0.095].forEach(function (x) {
      var t = new T.CapsuleGeometry(0.072, 0.32, 6, 14); t.rotateX(Math.PI / 2); t.translate(x, 0.5, 0.18); l.push(t);
      var s = new T.CapsuleGeometry(0.052, 0.34, 6, 14); s.translate(x, 0.25, 0.38); l.push(s);
      var f = new T.CapsuleGeometry(0.043, 0.13, 6, 12); f.rotateX(Math.PI / 2); f.translate(x, 0.045, 0.43); l.push(f); }); return merge(l); })();
    function hair(kind) {
      var cap = new T.SphereGeometry(0.1045, 36, 20, 0, Math.PI * 2, 0, Math.PI * 0.5); cap.scale(0.9, 1.2, 1.06); cap.rotateX(-0.42); cap.translate(0, 0.012, -0.006);
      if (kind === 0) return cap;
      var bob = new T.SphereGeometry(0.11, 36, 22, -Math.PI * 0.12, Math.PI * 1.24, 0, Math.PI * 0.8); bob.rotateY(Math.PI); bob.scale(0.98, 1.36, 1.02); bob.translate(0, -0.03, -0.012);
      return merge([cap, bob]);
    }

    var UP = new V(0, 1, 0), v1 = new V(), v2 = new V(), v3 = new V(), q = new T.Quaternion();
    function limb(m, a, b) { v3.copy(b).sub(a); m.position.copy(a).addScaledVector(v3, 0.5); m.quaternion.copy(q.setFromUnitVectors(UP, v3.normalize())); }

    var people = st.seats.map(function (s, i) {
      var look = LOOKS[s.name] || PLAIN, a = ANGLES[i % 6] * Math.PI / 180, x = Math.cos(a) * A, z = -Math.sin(a) * B;
      var nx = Math.cos(a) / A, nz = -Math.sin(a) / B, nl = Math.hypot(nx, nz); nx /= nl; nz /= nl;
      var g = new T.Group(); scene.add(g); g.rotation.y = Math.atan2(-nx, -nz);
      var p = { id: s.id, g: g, base: [x + nx * LX * 0.62, z + nz * LX * 0.62], out: [nx, nz], lean: s.lean || 0, want: s.lean || 0, arms: [], phase: i * 1.7, lift: 0 };
      var cloth = mat(SUITS[i % 6], 0.82, { envMapIntensity: 0.55 }), skin = mat(look[0], 0.62), hairM = mat(look[1], 0.78, { side: T.DoubleSide });
      add(g, chairG, leather); add(g, footG, steel); add(g, legsG, cloth);
      var up = p.up = new T.Group(); up.position.set(0, 0.5, -0.02); g.add(up);
      add(up, torsoG, new T.MeshStandardMaterial({ map: suit(SUITS[i % 6], SHIRT[i % 6], look[3]), roughness: 0.8, envMapIntensity: 0.55 }));
      var nk = p.neck = new T.Group(); nk.position.set(0, 0.55, 0); up.add(nk);
      add(nk, new T.CylinderGeometry(0.043, 0.05, 0.12, 20), skin, 0, 0.01, 0);
      var hd = add(nk, headG, skin, 0, 0.155, 0.018); add(hd, noseG, skin); add(hd, hair(look[2]), hairM);
      [-1, 1].forEach(function (sd) { p.arms.push({ sd: sd, u: add(g, limbU, cloth), f: add(g, limbF, cloth), h: add(g, handG, skin), t: new V() }); });
      /* the place at the table: card, glass, and a bar of light that says where this seat stands */
      var pl = new T.Group(), k = 0.79; pl.position.set(x * k, TOP, z * (k - 0.05)); scene.add(pl);
      var cg = new T.BoxGeometry(0.42, 0.164, 0.006), cm = new T.MeshBasicMaterial({ map: card(s), toneMapped: false, color: '#D9D2C8' });
      var cd = p.card = add(pl, cg, [paper, paper, paper, paper, cm, paper], 0, 0.083, 0); cd.rotation.x = -0.2; pl.rotation.y = Math.atan2(cam.position.x - pl.position.x, cam.position.z - pl.position.z) * 0.85;
      p.barM = new T.MeshBasicMaterial({ color: tone(p.lean), toneMapped: false });
      p.bar = add(pl, new T.BoxGeometry(0.42, 0.009, 0.03), p.barM, 0, 0.0055, 0.075, false);
      add(scene, glassG, glassM, x * 0.86 + 0.16 * Math.sign(-nz * 0.4 + 0.2), TOP + 0.055, z * 0.92, false);
      g.traverse(function (o) { if (o.isMesh) { o.userData.seat = s.id; ctx.pickables.push(o); } }); cd.userData.seat = s.id; ctx.pickables.push(cd);
      return p;
    });

    function pose(p, t, dt) {
      p.lean = ctx.still || dt === 0 ? p.want : lerp(p.lean, p.want, 1 - Math.exp(-dt * 3.2));
      var L = p.lean, breath = ctx.still ? 0 : Math.sin(t * 1.1 + p.phase), away = Math.max(0, -L) * 0.07 - Math.max(0, L) * 0.02;
      p.g.position.set(p.base[0] + p.out[0] * away, 0, p.base[1] + p.out[1] * away);
      var rx = L >= 0 ? 0.02 + L * 0.1 : L * 0.085; p.up.rotation.x = rx + breath * 0.004;
      /* heads: supporters look at you, opponents look down at their papers */
      var toYou = Math.atan2(cam.position.x * 0.6 - p.g.position.x, 2.6 - p.g.position.z) - p.g.rotation.y; toYou = Math.atan2(Math.sin(toYou), Math.cos(toYou));
      var turn = Math.max(-1.05, Math.min(1.05, toYou)) * Math.max(0.12, Math.min(1, 0.45 + L * 0.2));
      p.neck.rotation.set(-rx * 0.8 + (L < 0 ? -L * 0.085 : 0), turn + (ctx.still ? 0 : Math.sin(t * 0.37 + p.phase) * 0.035), 0);
      p.arms.forEach(function (m) {
        var c = Math.cos(p.up.rotation.x), s = Math.sin(p.up.rotation.x), sy = 0.425, sz = 0;
        v1.set(m.sd * 0.192, 0.5 + sy * c - sz * s, -0.02 + sy * s + sz * c);                    // shoulder
        var on = Math.max(0, Math.min(1, L + 0.6)), reach = 0.40 + Math.max(0, L) * 0.035 + away;
        m.t.set(m.sd * lerp(0.06, 0.13, on), lerp(0.61, TOP + 0.03, on), lerp(0.2, reach, on));   // lap or table
        var la = 0.27, lb = 0.27, d = Math.min(v2.copy(m.t).sub(v1).length(), la + lb - 0.002); v2.normalize();
        var h = (la * la - lb * lb + d * d) / (2 * d), r = Math.sqrt(Math.max(0, la * la - h * h));
        var pole = v3.set(m.sd * 0.75, -0.55, -0.35); pole.addScaledVector(v2, -pole.dot(v2)).normalize();
        var elbow = m.e || (m.e = new V()); elbow.copy(v1).addScaledVector(v2, h).addScaledVector(pole, r);
        var hand = m.w || (m.w = new V()); hand.copy(v1).addScaledVector(v2, d);
        var sh = m.s || (m.s = new V()); sh.copy(v1);
        limb(m.u, sh, elbow); limb(m.f, elbow, hand); m.h.position.copy(hand).addScaledVector(v3.copy(hand).sub(elbow).normalize(), 0.05); m.h.rotation.set(0, 0, 0);
        m.h.lookAt(p.g.localToWorld(v2.copy(m.h.position).add(v3)));
      });
      p.lift = lerp(p.lift, st.sel === p.id ? 1 : 0, ctx.still || dt === 0 ? 1 : 1 - Math.exp(-dt * 8));
      p.card.position.y = 0.083 + p.lift * 0.035; p.card.scale.setScalar(1 + p.lift * 0.16); p.card.material[4].color.setScalar(0.72 + p.lift * 0.28);
      p.barM.color.set(tone(p.want)); p.bar.scale.x = 0.25 + 0.25 * Math.abs(p.lean);
    }
    st.apply = function () { people.forEach(function (p, i) { var s = st.seats[i]; if (s) p.want = s.lean || 0; }); };
    return {
      frame: function (t, dt) { people.forEach(function (p) { p.g.updateMatrixWorld(); pose(p, t, ctx.still ? 0 : dt); }); },
      pick: function (o) { while (o && !o.userData.seat) o = o.parent; if (o && st.onPick) st.onPick(o.userData.seat); },
      resize: function (w, h) {     // keep the whole table in view in any shape of box
        var asp = w / h, dist = Math.max(4.75, 2.5 / (0.268 * asp) + 0.35);
        cam.position.set(0, 0.8 + dist * 0.4, dist * 0.9 - 0.1); cam.lookAt(0, 0.7, -0.15);
      },
      dispose: function () { env.dispose(); }
    };
  }

  window.CSBoard = {
    still: still,
    mount: function (el, seats, onPick) {
      var st = { seats: seats || [], onPick: onPick, sel: null, apply: null }, img = el.querySelector('.nd-still'), h = null;
      function plan() { if (img) img.innerHTML = still(st.seats); }
      plan();
      if (window.ND) h = window.ND.stage(el, { fov: 30, camera: [0, 3.2, 5], look: [0, 0.72, -0.18], build: function (ctx) { return build(ctx, st); } });
      return {
        set: function (s) { st.seats = s || []; plan(); if (st.apply) { st.apply(); if (h) h.redraw(); } },
        select: function (id) { st.sel = id || null; if (h) h.redraw(); },
        dispose: function () { if (h) h.dispose(); }
      };
    }
  };
})();
