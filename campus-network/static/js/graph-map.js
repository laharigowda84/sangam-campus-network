// graph-map.js
// ------------------------------------------------------------
// Draws the campus network map on the Communities page.
// The nodes, edges and community numbers come from Python
// (the real adjacency lists and the DFS result). JavaScript only
// decides WHERE to draw each circle and then draws it as SVG.
// ------------------------------------------------------------

const data = JSON.parse(document.getElementById("map-data").textContent);
const svg = document.getElementById("graph-map");
const SVG_NS = "http://www.w3.org/2000/svg";
const WIDTH = 800, HEIGHT = 440;

// ---- 1. Put the nodes of each community together ----
const groups = {};                       // group number -> list of nodes
for (let i = 0; i < data.nodes.length; i++) {
  const node = data.nodes[i];
  if (!(node.group in groups)) {
    groups[node.group] = [];
  }
  groups[node.group].push(node);
}

// ---- 2. Decide a position for every node ----
// Each community gets its own centre, spread across the width.
// Its members sit on a small circle around that centre.
const position = {};                     // username -> {x, y}
const groupKeys = Object.keys(groups);
for (let g = 0; g < groupKeys.length; g++) {
  const members = groups[groupKeys[g]];
  const centreX = (WIDTH / (groupKeys.length + 1)) * (g + 1);
  const centreY = HEIGHT / 2;
  const radius = members.length === 1 ? 0 : Math.min(150, 40 + members.length * 18);
  for (let m = 0; m < members.length; m++) {
    const angle = (2 * Math.PI * m) / members.length - Math.PI / 2;
    position[members[m].id] = {
      x: centreX + radius * Math.cos(angle),
      y: centreY + radius * Math.sin(angle)
    };
  }
}

// ---- 3. Draw the edges first, so circles sit on top ----
for (let i = 0; i < data.edges.length; i++) {
  const a = position[data.edges[i][0]];
  const b = position[data.edges[i][1]];
  const line = document.createElementNS(SVG_NS, "line");
  line.setAttribute("x1", a.x); line.setAttribute("y1", a.y);
  line.setAttribute("x2", b.x); line.setAttribute("y2", b.y);
  line.setAttribute("class", "map-edge");
  svg.appendChild(line);
}

// ---- 4. Draw each node: a circle, initials and the first name ----
for (let i = 0; i < data.nodes.length; i++) {
  const node = data.nodes[i];
  const p = position[node.id];
  const link = document.createElementNS(SVG_NS, "a");
  link.setAttribute("href", "/profile/" + node.id);

  const circle = document.createElementNS(SVG_NS, "circle");
  circle.setAttribute("cx", p.x); circle.setAttribute("cy", p.y);
  circle.setAttribute("r", 20);
  let cls = node.group >= 0 ? "map-node group-" + (node.group % 6) : "map-node map-alone";
  if (node.id === data.me) {
    cls = cls + " map-me";                // highlight my own node
  }
  circle.setAttribute("class", cls);

  const label = document.createElementNS(SVG_NS, "text");
  label.setAttribute("x", p.x); label.setAttribute("y", p.y + 36);
  label.setAttribute("class", "map-label");
  label.textContent = node.name.split(" ")[0];

  const initials = document.createElementNS(SVG_NS, "text");
  initials.setAttribute("x", p.x); initials.setAttribute("y", p.y + 5);
  initials.setAttribute("class", "map-initial");
  initials.textContent = node.name.charAt(0).toUpperCase();

  link.appendChild(circle);
  link.appendChild(initials);
  link.appendChild(label);
  svg.appendChild(link);
}
