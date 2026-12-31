/* The engine of the documentary film.
 *
 * The film is a pure function of time: one linear tween sets `time`, and `draw(time)`
 * writes the full picture. Nothing keeps a state between two frames, so a frame is the
 * same when the renderer seeks to it from any other frame.
 *
 * `documentary.py` writes window.FILM. Its parts:
 *   length    seconds
 *   center    the point of the frame where the camera looks, in frame pixels
 *   mapZoom   the mini map fades out when the zoom is more than this
 *   hideMap   [start, end] pairs with no mini map
 *   moves     camera moves {start, end, from, to, ease, dip}; from and to are [x, y, zoom]
 *   paths     lists of map points, one point at each step of the same length
 *   actors    elements with keys, see `drawActor`
 *   labels    {id, x, y, start, end} or {id, on, dx, dy, start, end}
 */
(() => {
  "use strict";
  const film = window.FILM;
  const WIDTH = 1920;
  const HEIGHT = 1080;
  const [CENTER_X, CENTER_Y] = film.center;
  const byId = id => {
    const node = document.getElementById(id);
    if (!node) throw Error("documentary film: no element " + id);
    return node;
  };
  const clamp = (v, low = 0, high = 1) => Math.min(high, Math.max(low, v));

  const EASE = {
    linear: u => u,
    inout: u => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2),
    sine: u => 0.5 - Math.cos(Math.PI * u) / 2,
    out: u => 1 - Math.pow(1 - u, 3),
    in: u => u * u * u,
    back: u => 1 + 2.4 * Math.pow(u - 1, 3) + 1.4 * Math.pow(u - 1, 2),
    hold: u => (u < 1 ? 0 : 1),
  };

  /* The value of a list of keys [time, value, ease] at a time. */
  function valueAt(keys, time) {
    if (time <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      const a = keys[i - 1];
      const b = keys[i];
      if (time < b[0]) return a[1] + (b[1] - a[1]) * EASE[b[2]]((time - a[0]) / (b[0] - a[0]));
    }
    return keys[keys.length - 1][1];
  }

  /* The last item that started. Before the first start, the first item. */
  function current(items, time) {
    let found = items[0];
    for (const item of items) {
      if (item.start > time) break;
      found = item;
    }
    return found;
  }

  function cameraAt(time) {
    const move = current(film.moves, time);
    if (time >= move.end) return move.to;
    const u = EASE[move.ease]((time - move.start) / (move.end - move.start));
    const [ax, ay, az] = move.from;
    const [bx, by, bz] = move.to;
    let zoom = Math.exp(Math.log(az) + (Math.log(bz) - Math.log(az)) * u);
    // With a zoom change, the frame moves in proportion to its width, so the target stays on a straight line.
    const zooms = Math.abs(bz - az) / az > 0.08 && !move.dip;
    const v = zooms ? (1 / az - 1 / zoom) / (1 / az - 1 / bz) : u;
    // A dip goes up in the middle of a long move, and comes down again.
    zoom *= 1 - move.dip * Math.pow(Math.sin(Math.PI * u), 2);
    return [ax + (bx - ax) * v, ay + (by - ay) * v, zoom];
  }

  function pointOn(path, part) {
    const last = path.length - 1;
    const at = clamp(part) * last;
    const i = Math.min(last - 1, Math.floor(at));
    const rest = at - i;
    return [path[i][0] + (path[i + 1][0] - path[i][0]) * rest, path[i][1] + (path[i + 1][1] - path[i][1]) * rest];
  }

  /* The map point of an actor that rides on roads. */
  function ridePoint(actor, time) {
    const ride = current(actor.rides, time);
    const u = EASE[ride.ease](clamp((time - ride.start) / (ride.end - ride.start)));
    return pointOn(film.paths[ride.path], ride.a + (ride.b - ride.a) * u);
  }

  /* Write only what changed. The values come from the time only, so this keeps no state of the film. */
  const written = new Map();
  function write(node, name, value) {
    let old = written.get(node);
    if (!old) written.set(node, (old = {}));
    if (old[name] === value) return;
    old[name] = value;
    if (name === "transform-attribute") node.setAttribute("transform", value);
    else if (name === "text") node.textContent = value;
    else node.style[name] = value;
  }

  function fade(node, opacity) {
    write(node, "opacity", opacity.toFixed(3));
    write(node, "visibility", opacity < 0.004 ? "hidden" : "visible");
    return opacity >= 0.004;
  }

  const actors = film.actors.map(a => {
    const node = byId(a.id);
    return { ...a, node, svg: node instanceof SVGElement };
  });
  const actorById = new Map(actors.map(a => [a.id, a]));
  const labels = film.labels.map(l => ({ ...l, node: byId(l.id) }));
  const world = byId("world");
  const view = byId("view");
  const mini = byId("mini");
  const clouds = byId("clouds");
  const ripples = [byId("ripple1"), byId("ripple2")];

  /* Keys of an actor: opacity, x, y, scale, turn (degrees), draw (0 to 1 of a line), count (a number). */
  function drawActor(actor, time, toFrame) {
    const { node, keys, pivot } = actor;
    const get = (name, start) => (keys[name] ? valueAt(keys[name], time) : start);
    if (!fade(node, get("opacity", 1))) return;
    let x = get("x", 0);
    let y = get("y", 0);
    let scale = get("scale", 1);
    const turn = get("turn", 0);
    if (actor.rides.length) {
      const p = ridePoint(actor, time);
      x += p[0];
      y += p[1];
    }
    if (keys.grow) {
      // A paper that grows from a mover: 0 is at the mover and small, 1 is at its own place.
      const part = valueAt(keys.grow, time);
      const from = toFrame(actor.from.on ? ridePoint(actorById.get(actor.from.on), time) : actor.from.at);
      x = x * part + (from[0] - actor.middle[0]) * (1 - part);
      y = y * part + (from[1] - actor.middle[1]) * (1 - part);
      scale *= 0.12 + 0.88 * part;
    }
    if (actor.moves) {
      const [px, py] = pivot;
      if (actor.svg) {
        write(node, "transform-attribute",
          `translate(${(x + px).toFixed(2)} ${(y + py).toFixed(2)}) rotate(${turn.toFixed(2)}) ` +
          `scale(${scale.toFixed(4)}) translate(${-px} ${-py})`);
      } else {
        write(node, "transform",
          `translate(${x.toFixed(2)}px,${y.toFixed(2)}px) rotate(${turn.toFixed(2)}deg) scale(${scale.toFixed(4)})`);
      }
    }
    if (keys.draw) write(node, "strokeDashoffset", (1 - valueAt(keys.draw, time)).toFixed(4));
    if (keys.count) write(node, "text", Math.round(valueAt(keys.count, time)).toLocaleString("en-US") + actor.unit);
  }

  /* A label keeps its size when the camera moves. It arrives from 22 px below. */
  function drawLabel(label, time, toFrame) {
    const opacity = clamp((time - label.start) / 0.35) * clamp((label.end - time) / 0.25);
    if (!fade(label.node, opacity)) return;
    const point = label.on ? ridePoint(actorById.get(label.on), time) : [label.x, label.y];
    const [x, y] = toFrame([point[0] + label.dx, point[1] + label.dy]);
    const up = (1 - EASE.out(clamp((time - label.start) / 0.45))) * 22;
    write(label.node, "transform", `translate(${x.toFixed(2)}px,${(y + up).toFixed(2)}px)`);
  }

  function drawMiniMap(time, x, y, zoom) {
    view.setAttribute("x", (x - CENTER_X / zoom).toFixed(0));
    view.setAttribute("y", (y - CENTER_Y / zoom).toFixed(0));
    view.setAttribute("width", (WIDTH / zoom).toFixed(0));
    view.setAttribute("height", (HEIGHT / zoom).toFixed(0));
    let opacity = clamp((film.mapZoom - zoom) / 0.05);
    for (const [start, end] of film.hideMap) {
      opacity = Math.min(opacity, clamp(Math.max((start - time) / 0.3 + 1, (time - end) / 0.3)));
    }
    fade(mini, opacity);
  }

  function draw(time) {
    const [x, y, zoom] = cameraAt(time);
    const left = CENTER_X - x * zoom;
    const top = CENTER_Y - y * zoom;
    const toFrame = p => [left + p[0] * zoom, top + p[1] * zoom];
    world.setAttribute("transform", `translate(${left.toFixed(2)} ${top.toFixed(2)}) scale(${zoom.toFixed(5)})`);
    // Water and clouds always move. The clouds repeat after 2400 px, see CLOUD_PERIOD in world.py.
    const drift = [(time * 70) % 2400, Math.sin(time * 0.11) * 40];
    clouds.setAttribute("transform", `translate(${drift[0].toFixed(1)} ${drift[1].toFixed(1)})`);
    ripples[0].setAttribute("transform", `translate(${(16 * Math.sin(time * 0.7)).toFixed(2)} 0)`);
    ripples[1].setAttribute("transform", `translate(${(-14 * Math.sin(time * 0.55 + 1)).toFixed(2)} 0)`);
    drawMiniMap(time, x, y, zoom);
    for (const actor of actors) drawActor(actor, time, toFrame);
    for (const label of labels) drawLabel(label, time, toFrame);
  }

  let now = 0;
  const clock = {
    get time() { return now; },
    set time(value) { now = value; draw(value); },
  };
  const timeline = gsap.timeline({ paused: true });
  timeline.fromTo(clock, { time: 0 }, { time: film.length, duration: film.length, ease: "none" }, 0);
  draw(0);
  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = timeline;
})();
