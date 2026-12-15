// Spectrum. The floor turns the coloured fills white, leaving the ink visible.
module.exports = (stickers, kit, t) => {
  const { C, line, dot, circle, hatch } = kit;
  const { box, rule, rot, arc, ticks, rr, inkRect, bigEye, star, toWhite, toColor, check } = t;
  const W = C.white;

  // A desk calculator printing the two curves being compared.
  stickers['adding-machine'] = { box: [0, 0, 250, 320], draw() {
    let o = rr(40, 100, 226, 287, 19, C.blue, 6);
    o += rr(24, 94, 213, 276, 19, C.yellow, 6);
    o += hatch([[43, 278], [192, 278]], [[49, 285], [198, 285]], 21, 2.4);
    o += inkRect(42, 110, 195, 123, 6);
    const edge = Array.from({ length: 15 }, (_, i) => [51 + 9.5 * i, 19 + (i % 2) * 9]);
    o += box([...edge, [184, 116], [51, 116]], W, 4.5);
    o += rule([66, 42], [66, 101], 3) + rule([66, 101], [169, 101], 3);
    o += line([[72, 92], [94, 81], [120, 55], [144, 48], [166, 46]], 5);
    o += line([[72, 67], [98, 62], [116, 65], [143, 78], [166, 80]], 4);
    for (const [x, y] of [[94, 81], [120, 55], [143, 78]]) o += dot(x, y, 4);
    o += rr(42, 135, 195, 173, 6, W, 4);
    for (let x = 81; x < 190; x += 22) {
      o += rr(x, 143, x + 13, 165, 2, W, 3.2);
      if (x !== 103) o += rule([x, 154], [x + 13, 154], 3);
    }
    for (const y of [187, 214, 241]) {
      for (const x of [44, 82, 120]) o += rr(x, y, x + 26, y + 18, 5, W, 3.6);
    }
    o += rr(158, 187, 193, 205, 5, C.pink, 3.6) + rule([166, 196], [185, 196], 3.5);
    o += rr(158, 214, 193, 259, 5, C.orange, 3.6) + rule([165, 236], [186, 236], 4) + rule([175, 226], [175, 246], 4);
    return rot(-9, 125, 160, o);
  } };

  // The two counters of the percent sign look back at the title.
  stickers.percent = { box: [0, 0, 212, 232], draw() {
    let o = rot(32, 106, 116, rr(93, 1, 119, 231, 12, C.yellow, 6)
      + hatch([[97, 30], [97, 210]], [[104, 24], [104, 204]], 18, 2.5));
    for (const [x, y] of [[53, 65], [159, 167]]) {
      o += bigEye(x, y, 44, -0.24, 0, C.mint, 6);
      o += arc(x, y, 54, 3.92, 5.52, 5);
      o += line([[x - 30, y + 41], [x - 10, y + 51], [x + 16, y + 49]], 3);
    }
    return o;
  } };

  // Opening value, three signed contributions and closing value.
  function waterfall(x, y, w, h, stroke, colour) {
    const bars = [[0, 0.46, C.blue], [0.46, 1, C.mint], [1, 0.58, C.red], [0.58, 0.8, C.mint], [0.8, 0, C.blue]];
    const step = w / 4.68;
    let o = rule([x - 4, y], [x + w + 4, y], stroke);
    bars.forEach(([start, end, tint], i) => {
      const left = x + step * i;
      const right = left + step * 0.68;
      const y0 = y - h * start;
      const y1 = y - h * end;
      if (i) o += rule([left - step * 0.32, y0], [left, y0], stroke * 0.75);
      o += box([[left, y0], [right, y0], [right, y1], [left, y1]], colour ? tint : W, stroke);
      if (end < start && end > 0) o += hatch([[left + 2, y0 + 5], [left + 2, y1 - 2]], [[right - 2, y0 + 2], [right - 2, y1 - 5]], colour ? 9 : 4, 2);
    });
    return o;
  }

  // A desktop terminal and a market snapshot under a magnifier.
  stickers['spectrum-case'] = { box: [0, 0, 680, 544], draw() {
    let o = '';
    for (const [x, y, r] of [[54, 48, 28], [477, 58, 23], [642, 236, 24], [48, 363, 17], [390, 510, 22]]) o += star(x, y, r, C.yellow);
    let pc = box([[201, 358], [297, 358], [314, 431], [185, 431]], C.blue, 6);
    pc += hatch([[206, 377], [293, 377]], [[198, 408], [300, 408]], 16, 2.8);
    pc += rr(134, 420, 362, 443, 10, C.mint, 6);
    pc += rr(71, 76, 473, 380, 28, C.blue, 6) + rr(52, 63, 455, 364, 28, C.yellow, 6);
    pc += rr(75, 86, 432, 316, 14, W, 5);
    pc += rule([76, 122], [430, 122], 4);
    for (const [x, c] of [[98, C.red], [118, C.yellow], [138, C.mint]]) pc += circle(x, 104, 6, c, 2.5);
    pc += inkRect(347, 100, 411, 108, 4);
    for (const y of [157, 199, 241]) pc += rule([96, y], [403, y], 1.4);
    pc += waterfall(105, 290, 292, 143, 4.5, true);
    for (let x = 83; x < 162; x += 10) pc += rule([x, 334], [x + 5, 347], 4.5);
    pc += circle(406, 340, 9, C.mint, 3.5);
    o += rot(-6, 250, 251, pc);

    let sheet = rr(382, 172, 625, 462, 10, W, 5.5);
    sheet += inkRect(404, 197, 490, 208, 3) + inkRect(550, 197, 602, 208, 3);
    for (const y of [363, 386, 409, 432]) {
      sheet += rule([407, y], [470, y], 4) + rule([490, y], [524, y], 4) + rule([547, y], [597, y], 4);
    }
    o += rot(10, 500, 300, sheet);
    let lens = rr(493, 335, 525, 504, 12, C.blue, 6);
    lens += rr(485, 389, 533, 525, 14, C.orange, 6);
    lens += hatch([[494, 402], [494, 510]], [[506, 396], [506, 504]], 13, 2.8);
    o += rot(34, 509, 261, lens);
    o += circle(509, 261, 120, C.mint, 7) + circle(509, 261, 101, W, 5);
    o += arc(509, 261, 110, 3.4, 4.56, 4) + arc(509, 261, 110, 0.22, 1.01, 4);
    for (const [points, c] of [
      [[[424, 284], [458, 266], [500, 221], [541, 205], [578, 202]], C.blue],
      [[[442, 316], [480, 293], [513, 281], [550, 279], [594, 264]], C.red],
    ]) {
      o += toColor(line(points, 10, { min: 0.7 }), c);
      for (const [x, y] of points.slice(1, -1)) o += circle(x, y, 7, c, 3);
    }
    return o;
  } };

  // Four small black-and-white stamps for the feature tiles.
  const icon = (name, draw) => { stickers[`i-${name}`] = { box: [0, 0, 120, 120], draw }; };
  icon('curves', () => {
    let o = rule([15, 13], [15, 99], 5) + rule([13, 99], [109, 99], 5);
    for (const points of [[[24, 79], [42, 55], [66, 37], [103, 26]], [[24, 45], [42, 36], [66, 57], [103, 66]]]) {
      o += line(points, 5, { min: 0.9 });
      for (const [x, y] of points.slice(1)) o += circle(x, y, 5, W, 3.6);
    }
    return o;
  });
  icon('shock', () => circle(60, 60, 46, W, 5) + ticks(60, 60, 32, 41, 13, 3.6, 2.5, 6.92)
    + box([[56, 56], [88, 34], [64, 64]], C.orange, 4) + dot(60, 60, 8)
    + toWhite(dot(60, 60, 3)) + rule([45, 85], [75, 85], 5));
  icon('waterfall', () => waterfall(14, 98, 92, 77, 4, false));
  icon('validation', () => {
    let o = rule([50, 26], [27, 62], 4) + rule([50, 26], [76, 62], 4) + rule([27, 62], [16, 94], 4) + rule([27, 62], [42, 94], 4);
    for (const [x, y] of [[50, 26], [27, 62], [76, 62], [16, 94], [42, 94]]) o += circle(x, y, 9, W, 4.4);
    return o + circle(84, 84, 24, W, 5) + check(84, 84, 13, 5.5);
  });
};
