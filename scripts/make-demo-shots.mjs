import sharp from "sharp";
import path from "node:path";

const out = path.join(process.cwd(), "src", "assets", "uploads");

const bubble = (x, y, w, h, fill) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="18" fill="${fill}" />`;

const make = (n) => {
  const green = "#d9fdd3";
  const white = "#ffffff";
  const bubbles = [
    bubble(48, 300, 430, 74, white),
    bubble(48, 394, 500, 104, white),
    bubble(250, 518, 420, 74, green),
    bubble(48, 612, 470, 104, white),
    bubble(300, 736, 370, 74, green),
  ].join("");

  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="720" height="1280">
    <rect width="720" height="1280" fill="#efeae2" />
    <rect width="720" height="120" fill="#008069" />
    <circle cx="72" cy="60" r="30" fill="#cbd5e1" />
    <rect x="122" y="40" width="230" height="18" rx="9" fill="#e2f5f1" />
    <rect x="122" y="70" width="140" height="14" rx="7" fill="#9ed9cc" />
    <text x="640" y="74" font-family="Segoe UI, Arial" font-size="46" font-weight="700" fill="#ffffff" text-anchor="middle">${n}</text>
    <rect x="286" y="150" width="148" height="34" rx="17" fill="#ffffff" opacity="0.9" />
    ${bubbles}
    <rect y="1190" width="720" height="90" fill="#0c4a6e" />
    <text x="360" y="1234" font-family="Segoe UI, Arial" font-size="26" font-weight="700" fill="#ffffff" text-anchor="middle">DEMO SCREENSHOT ${n} / 3</text>
    <text x="360" y="1262" font-family="Segoe UI, Arial" font-size="19" font-weight="500" fill="#bae6fd" text-anchor="middle">REPLACE IN /ADMIN</text>
  </svg>`;

  return sharp(Buffer.from(svg))
    .jpeg({ quality: 82, progressive: true, mozjpeg: true })
    .toFile(path.join(out, `demo-screenshot-${n}.jpg`));
};

for (const n of [1, 2, 3]) {
  const info = await make(n);
  console.log(`demo-screenshot-${n}.jpg`, info.width, info.height, info.size);
}
