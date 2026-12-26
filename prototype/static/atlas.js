// Each contour uses its own illustration's native pixel coordinates.
// The first three region indices also correspond to the legacy WebGL pick IDs.
export const anatomy = [
  { id: "other", name: "Other regions" },
  {
    id: "pectoralis_major",
    name: "Chest",
    front:
      "M261 418 Q295 340 338 317 C431 315 434 338 435 398 L434 443 C432 490 303 530 261 418Z",
  },
  {
    id: "deltoid.anterior",
    name: "Front delt",
    front:
      "M205 476 C210 375 248 288 335 317 Q283 356 260 418 Q220 434 205 476Z",
    axis: 441,
  },
  {
    id: "triceps_brachii",
    name: "Triceps",
    back: "M157 553 Q143 433 252 395 C282 496 242 546 218 607 L197 602 Q190 536 207 490 Q175 513 157 553Z",
  },
  {
    id: "neck",
    name: "Neck",
    front: "M381 186 Q407 214 438 319 L423 309 Q384 281 381 186Z",
    axis: 440,
  },
  {
    id: "deltoid.lateral",
    name: "Side delt",
    front: "M203 474 C139 399 197 305 291 306 Q214 330 203 474Z",
    back: "M178 437 Q160 319 267 306 Q201 331 207 414Z",
    axis: 441,
  },
  {
    id: "deltoid.posterior",
    name: "Rear delt",
    back: "M209 413 Q209 269 357 343 Q322 369 252 393Z",
  },
  {
    id: "biceps_brachii",
    name: "Biceps",
    front: "M259 422 C298 477 237 600 193 616 Q166 459 259 422Z",
    axis: 441,
  },
  {
    id: "forearm.flexors",
    name: "Inner forearms",
    front:
      "M149 582 Q183 574 193 634 L221 613 C216 741 172 744 157 844 L101 847 Q112 809 108 731 Q109 654 149 582Z",
    axis: 441,
  },
  {
    id: "forearm.extensors",
    name: "Outer forearms",
    back: "M152 576 Q168 648 202 610 L218 614 C220 728 166 762 155 846 L100 845 Q109 790 105 724 Q113 636 152 576Z",
  },
  {
    id: "serratus",
    name: "Serratus",
    front: "M283 467 Q304 488 344 492 L354 599 Q286 529 283 467Z",
  },
  {
    id: "rectus_abdominis",
    name: "Abs",
    front:
      "M360 544 C346 495 385 478 427 473 Q437 474 438 509 L439 808 L409 806 Q382 726 381 683 L369 614 L360 585Z",
  },
  {
    id: "obliques",
    name: "Obliques",
    front:
      "M289 523 L355 608 Q357 734 388 802 L307 715 Q289 691 306 620 Q302 563 289 523Z",
    back: "M302 595 Q359 632 381 743 L312 748 Q284 709 302 649Z",
  },
  {
    id: "trapezius",
    name: "Traps",
    back: "M432 177 L442 178 L442 556 Q424 469 368 354 Q339 306 290 298 Q305 284 368 248 Q397 228 432 177Z",
  },
  {
    id: "upper_back",
    name: "Upper back",
    back: "M253 395 Q315 374 357 344 Q387 377 377 449 Q274 476 253 395Z",
  },
  {
    id: "latissimus_dorsi",
    name: "Lats",
    back: "M264 435 C291 477 345 441 378 451 Q439 515 379 641 Q328 606 287 551 Q259 511 264 435Z",
  },
  {
    id: "erectors",
    name: "Lower back",
    back: "M412 500 Q431 520 441 566 L434 748 L391 743 Q384 662 412 500Z",
  },
  {
    id: "gluteus_maximus",
    name: "Glutes",
    back: "M279 808 C298 753 431 737 440 852 Q443 930 375 920 Q269 916 279 808Z",
  },
  {
    id: "abductors",
    name: "Outer hips",
    front: "M281 800 L325 814 Q273 871 249 984 Q252 910 281 800Z",
    back: "M271 860 L302 909 Q248 971 262 1090 Q229 980 271 860Z",
  },
  {
    id: "adductors",
    name: "Adductors",
    front: "M352 831 Q410 860 437 921 Q443 981 404 1070 Q402 975 352 831Z",
  },
  {
    id: "quadriceps",
    name: "Quads",
    front:
      "M327 815 L349 831 C358 910 398 967 400 1081 Q393 1153 354 1185 Q327 1168 315 1080 L301 1143 C226 1063 236 932 327 815Z",
  },
  {
    id: "hamstrings",
    name: "Hamstrings",
    back: "M304 911 Q355 937 433 922 Q435 993 398 1093 Q382 1196 358 1240 L337 1095 Q316 1171 271 1216 Q268 1131 262 1086 Q249 968 304 911Z",
  },
  {
    id: "tibialis",
    name: "Shins",
    front:
      "M269 1230 Q223 1321 247 1411 Q269 1509 261 1586 L286 1578 Q276 1458 305 1288Z",
  },
  {
    id: "calves",
    name: "Calves",
    back: "M270 1223 Q297 1182 321 1212 Q355 1209 361 1264 C374 1322 392 1394 329 1442 L304 1360 L284 1428 Q194 1394 270 1223Z",
  },
];

const width = 887,
  height = 1774;
export function atlas(svg, select) {
  const paths = [];
  for (const [index, group] of anatomy.entries()) {
    for (const face of ["front", "back"]) {
      if (!group[face]) continue;
      for (const mirrored of [false, true]) {
        const path = document.createElementNS(svg.namespaceURI, "path");
        path.setAttribute("d", group[face]);
        if (mirrored)
          path.setAttribute(
            "transform",
            `translate(${2 * (group.axis ?? 443)} 0) scale(-1 1)`,
          );
        path.dataset.region = group.id;
        path.dataset.face = face;
        path.dataset.side = (face === "front") === mirrored ? "L" : "R";
        path.onclick = () => select(index, face);
        svg.querySelector("#" + face + "Art").append(path);
        paths.push({ path, index, face });
      }
    }
  }
  return (active, roles, side, zoom, focus) => {
    const view = zoom && side === "both" ? focus : side;
    const offset = view === "back" ? width : 0;
    const target = paths
      .find((p) => p.index === active && p.face === view)
      ?.path.getBBox();
    const y = target
      ? Math.max(
          0,
          Math.min(height - width, target.y + target.height / 2 - width / 2),
        )
      : 0;
    const box = [
      offset,
      zoom ? y : 0,
      view === "both" ? 2 * width : width,
      zoom ? width : height,
    ];
    const clip = svg.querySelector("#crop rect");
    clip.setAttribute("x", box[0]);
    clip.setAttribute("width", box[2]);
    svg.setAttribute("viewBox", box.join(" "));
    for (const { index, path } of paths) {
      const role = roles[anatomy[index].id] || "none";
      path.dataset.role = role;
      path.classList.toggle("logged", role !== "none");
      path.classList.toggle("selected", index === active);
    }
  };
}
