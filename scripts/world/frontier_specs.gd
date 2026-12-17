extends RefCounted
# Written by tools/blender/FrontierMotors/build_frontier_motors.py. Same columns as fleet_specs.gd:
# length, half track, radius, axles, top m/s, roof, paint. MODES picks the handling in cinema.gd.
const DATA={
 "Skylark": [
  4.5,
  0.88,
  0.3,
  [
   1.4,
   -1.4
  ],
  60,
  1.3,
  "248ee1"
 ],
 "Minnow": [
  4.4,
  0.82,
  0,
  [],
  9,
  2.0999999999999996,
  "f6901f"
 ],
 "Longstride": [
  5.2,
  2.4,
  0,
  [],
  6,
  4.85,
  "eeaf37"
 ],
 "Pelican": [
  7.2,
  1.1,
  0.46,
  [
   2.15,
   -1.9
  ],
  28,
  3.55,
  "689b79"
 ],
 "Zephyr": [
  0.6,
  0.35,
  0,
  [],
  18,
  0.95,
  "dc2733"
 ],
 "Tranquil": [
  3.1,
  1.0,
  0.41,
  [
   1.15,
   -1.15
  ],
  8,
  2.37,
  "3c64ad"
 ],
 "Marigold": [
  11.2,
  5.6,
  0,
  [],
  6,
  17.35,
  "e65320"
 ],
 "Glide": [
  6.1,
  1.5,
  0,
  [],
  24,
  2.55,
  "57cdd4"
 ],
 "Arc": [
  2.3,
  0,
  0.34,
  [
   0.78,
   -0.78
  ],
  70,
  1.18,
  "862bc4"
 ],
 "Homestead": [
  8.4,
  1.17,
  0.42,
  [
   2.75,
   -2.1
  ],
  26,
  3.5,
  "b35733"
 ]
}
const TYPES={
 "Skylark": "Flying car",
 "Minnow": "Personal submarine",
 "Longstride": "Walking vehicle",
 "Pelican": "Amphibious RV",
 "Zephyr": "Jetpack",
 "Tranquil": "Lunar rover",
 "Marigold": "Hot-air balloon",
 "Glide": "Hovercraft",
 "Arc": "Maglev motorcycle",
 "Homestead": "Motorhome"
}
const MODES={
 "Skylark": "fly",
 "Minnow": "dive",
 "Longstride": "walk",
 "Pelican": "amphibious",
 "Zephyr": "jet",
 "Tranquil": "road",
 "Marigold": "balloon",
 "Glide": "hover",
 "Arc": "road",
 "Homestead": "road"
}
const WHEELS={
 "Skylark": "Frontier",
 "Minnow": "Frontier",
 "Longstride": "Frontier",
 "Pelican": "Frontier",
 "Zephyr": "Frontier",
 "Tranquil": "Frontier",
 "Marigold": "Frontier",
 "Glide": "Frontier",
 "Arc": "Frontier",
 "Homestead": "Frontier"
}
